--!strict
-- Panggung 3D Shop (pola 3D Stage Preview): podium lokal di langit, model asli dari ShipPreviews, kamera orbit.
-- Drag = putar, scroll/pinch/trigger = zoom, stik kanan = putar; berputar pelan sendiri saat dibiarkan.
-- Panggung hanya ada di klien ini. Karakter dibekukan lokal selama panggung aktif agar tidak berjalan sendiri.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)

local StageConfig = Config.Shop.Stage
local CameraConfig = Config.Shop.Camera

local RENDER_STEP = "ShopStageCamera"

local Stage = {}

local stage: Model? = nil
local floor: CFrame = CFrame.new(StageConfig.Position)
local shown: Model? = nil
local active = false

-- Sudut & zoom: nilai target (input) dan nilai yang sedang tampil (dihaluskan).
local yaw, pitch, zoom = CameraConfig.StartYaw, CameraConfig.StartPitch, 1
local viewYaw, viewPitch, viewZoom = yaw, pitch, zoom
local focus = floor.Position
local fitDistance = 20
local lastTouched = 0

local dragging: InputObject? = nil
local lastDragPosition: Vector3? = nil
local pinchZoom: number? = nil

local savedCamera: { CameraType: Enum.CameraType, FieldOfView: number }? = nil
local frozenRoot: BasePart? = nil
local connections: { RBXScriptConnection } = {}

local function touched()
	lastTouched = os.clock()
end

local function ensureStage()
	if stage and stage.Parent then
		return
	end
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local template = assets and assets:FindFirstChild(StageConfig.TemplatePath)
	local model: Model
	if template and template:IsA("Model") then
		model = template:Clone()
	else
		-- Cadangan bila aset panggung belum ada: tetap jalan tanpa podium.
		warn("[Shop] ReplicatedStorage.Assets." .. StageConfig.TemplatePath .. " tidak ditemukan")
		model = Instance.new("Model")
	end
	model.Name = "ShopStage"
	model:PivotTo(CFrame.new(StageConfig.Position))
	local podium = model:FindFirstChild("Podium", true)
	if podium and podium:IsA("BasePart") then
		-- Tinggi setengah dunia dari CFrame (ExtentsSize tidak ikut rotasi, mis. silinder yang ditidurkan).
		local cf, half = podium.CFrame, podium.Size / 2
		local halfHeight = math.abs(cf.RightVector.Y) * half.X
			+ math.abs(cf.UpVector.Y) * half.Y
			+ math.abs(cf.LookVector.Y) * half.Z
		floor = CFrame.new(podium.Position + Vector3.new(0, halfHeight, 0))
	else
		floor = CFrame.new(StageConfig.Position)
	end
	model.Parent = Workspace
	stage = model
end

local function clampZoom(value: number): number
	return math.clamp(value, CameraConfig.MinZoom, CameraConfig.MaxZoom)
end

local function cameraCFrame(): CFrame
	local yawRad, pitchRad = math.rad(viewYaw), math.rad(viewPitch)
	local direction =
		Vector3.new(math.sin(yawRad) * math.cos(pitchRad), math.sin(pitchRad), math.cos(yawRad) * math.cos(pitchRad))
	return CFrame.lookAt(focus + direction * fitDistance * viewZoom, focus)
end

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end

	-- Gamepad: stik kanan memutar, trigger zoom.
	for _, state in UserInputService:GetGamepadState(Enum.UserInputType.Gamepad1) do
		local amount = 0
		if state.KeyCode == Enum.KeyCode.Thumbstick2 then
			local stick = state.Position
			if math.abs(stick.X) > CameraConfig.GamepadDeadzone then
				yaw -= stick.X * CameraConfig.GamepadSpin * dt
				touched()
			end
			if math.abs(stick.Y) > CameraConfig.GamepadDeadzone then
				pitch = math.clamp(
					pitch - stick.Y * CameraConfig.GamepadSpin * dt,
					CameraConfig.MinPitch,
					CameraConfig.MaxPitch
				)
				touched()
			end
		elseif state.KeyCode == Enum.KeyCode.ButtonR2 then
			amount = -state.Position.Z
		elseif state.KeyCode == Enum.KeyCode.ButtonL2 then
			amount = state.Position.Z
		end
		if math.abs(amount) > CameraConfig.GamepadDeadzone then
			zoom = clampZoom(zoom + amount * CameraConfig.GamepadZoom * dt)
			touched()
		end
	end

	if not dragging and not pinchZoom and os.clock() - lastTouched > CameraConfig.IdleDelay then
		yaw += CameraConfig.IdleSpin * dt
	end

	local alpha = 1 - math.exp(-CameraConfig.Smoothing * dt)
	viewYaw += (yaw - viewYaw) * alpha
	viewPitch += (pitch - viewPitch) * alpha
	viewZoom += (zoom - viewZoom) * alpha
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = CameraConfig.FieldOfView
	camera.CFrame = cameraCFrame()
	camera.Focus = CFrame.new(focus)
end

local function freezeCharacter(frozen: boolean)
	if frozen then
		local character = Players.LocalPlayer.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") and not root.Anchored then
			root.Anchored = true
			frozenRoot = root
		end
	elseif frozenRoot then
		frozenRoot.Anchored = false
		frozenRoot = nil
	end
end

-- Tampilkan model di podium (model lama dihapus). Model diskalakan ke DisplaySize lalu kamera dipaskan.
-- `keepView` = pertahankan sudut putar pemain (mis. ganti mode part <-> kapal).
function Stage.show(model: Model?, keepView: boolean?)
	ensureStage()
	if shown then
		shown:Destroy()
		shown = nil
	end
	if not model then
		return
	end

	local _, size = model:GetBoundingBox()
	local longest = math.max(size.X, size.Y, size.Z)
	if longest > 0 then
		model:ScaleTo(model:GetScale() * StageConfig.DisplaySize / longest)
	end
	local box, boxSize = model:GetBoundingBox()
	local bottom = box.Position - Vector3.new(0, boxSize.Y / 2, 0)
	local target = floor.Position + Vector3.new(0, StageConfig.Lift, 0)
	model:PivotTo(model:GetPivot() + (target - bottom))
	model.Parent = stage

	local center, extent = model:GetBoundingBox()
	focus = center.Position
	local radius = extent.Magnitude / 2
	fitDistance = radius / math.sin(math.rad(CameraConfig.FieldOfView / 2)) * CameraConfig.FitPadding
	shown = model

	if not keepView then
		yaw, pitch, zoom = CameraConfig.StartYaw, CameraConfig.StartPitch, 1
		viewYaw, viewPitch, viewZoom = yaw, pitch, zoom
		touched()
	end
end

-- Hubungkan input putar/zoom ke area kosong di tengah layar (bukan panel).
function Stage.bindInput(dragArea: GuiObject)
	dragArea.InputBegan:Connect(function(input)
		if not active then
			return
		end
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch then
			if not dragging then
				dragging = input
				lastDragPosition = input.Position
				touched()
			end
		end
	end)
	dragArea.InputChanged:Connect(function(input)
		if active and input.UserInputType == Enum.UserInputType.MouseWheel then
			zoom = clampZoom(zoom - input.Position.Z * CameraConfig.WheelStep)
			touched()
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not dragging or pinchZoom or not lastDragPosition then
			return
		end
		local kind = input.UserInputType
		local sameTouch = kind == Enum.UserInputType.Touch and input == dragging
		if kind == Enum.UserInputType.MouseMovement or sameTouch then
			local delta = input.Position - lastDragPosition
			lastDragPosition = input.Position
			yaw -= delta.X * CameraConfig.DragDegreesPerPixel
			pitch = math.clamp(
				pitch + delta.Y * CameraConfig.DragDegreesPerPixel,
				CameraConfig.MinPitch,
				CameraConfig.MaxPitch
			)
			touched()
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if dragging and (input == dragging or input.UserInputType == Enum.UserInputType.MouseButton1) then
			dragging = nil
			lastDragPosition = nil
			touched()
		end
	end)
	UserInputService.TouchPinch:Connect(function(_, scale, _, state)
		if not active then
			return
		end
		if state == Enum.UserInputState.Begin then
			pinchZoom = zoom
		elseif state == Enum.UserInputState.Change and pinchZoom and scale > 0 then
			zoom = clampZoom(pinchZoom / scale ^ CameraConfig.PinchPower)
		else
			pinchZoom = nil
			dragging = nil
			lastDragPosition = nil
		end
		touched()
	end)
end

function Stage.isActive(): boolean
	return active
end

-- Masuk panggung: kamera pindah ke podium. Panggil saat layar tertutup transisi.
function Stage.enter()
	if active then
		return
	end
	ensureStage()
	local camera = Workspace.CurrentCamera
	savedCamera = { CameraType = camera.CameraType, FieldOfView = camera.FieldOfView }
	freezeCharacter(true)
	active = true
	RunService:BindToRenderStep(RENDER_STEP, Enum.RenderPriority.Camera.Value + 2, step)
	-- Karakter baru (respawn) saat panggung aktif ikut dibekukan.
	table.insert(
		connections,
		Players.LocalPlayer.CharacterAdded:Connect(function()
			task.defer(freezeCharacter, true)
		end)
	)
end

-- Keluar panggung: kamera kembali ke pemain.
function Stage.leave()
	if not active then
		return
	end
	active = false
	dragging = nil
	lastDragPosition = nil
	pinchZoom = nil
	RunService:UnbindFromRenderStep(RENDER_STEP)
	for _, connection in connections do
		connection:Disconnect()
	end
	table.clear(connections)
	freezeCharacter(false)
	local camera = Workspace.CurrentCamera
	if savedCamera then
		camera.CameraType = savedCamera.CameraType
		camera.FieldOfView = savedCamera.FieldOfView
		savedCamera = nil
	end
	local humanoid = Players.LocalPlayer.Character and Players.LocalPlayer.Character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		camera.CameraSubject = humanoid
	end
	Stage.show(nil)
end

return Stage
