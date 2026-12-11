--!strict
-- Klien kapal: menjalankan simulasi bersama (prediksi), kamera Drone View juru mudi, HUD kapal GREYBOX
-- (Design Backlog GM-03), dan tombol kemudi layar sentuh.
-- Kontrak UI final: ScreenGui "ShipHud"
--   > Frame "Status" (TextLabel "SpeedLabel", "SailLabel", Frame "HealthBar" > Frame "Fill", TextLabel "Warning")
--   > Frame "HelmControls" (TextButton "SailUpButton", "SailDownButton", "SteerLeftButton", "SteerRightButton",
--     "LeaveHelmButton"; TextLabel "Hint"). Tombol diikat ke InputAction lewat InputBinding.UIButton (bukan klik manual).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)

local ShipsConfig = Config.Ships
local localPlayer = Players.LocalPlayer

local ShipController = {}

local status: Frame
local speedLabel: TextLabel
local sailLabel: TextLabel
local healthFill: Frame
local warning: TextLabel
local helmControls: Frame
local hint: TextLabel
local helmButtons: { [string]: TextButton } = {}

type ExitCameraState = {
	Start: CFrame,
	Elapsed: number,
	LookDir: Vector3,
}

local isHelmsman = false
local cameraCFrame: CFrame? = nil
local exitCamera: ExitCameraState? = nil

-- State orbit kamera Drone View (jarak zoom selalu tetap sesuai Config.Ships.Camera).
local orbitDistance = math.sqrt(ShipsConfig.Camera.Distance ^ 2 + ShipsConfig.Camera.Height ^ 2)
local defaultPitch = math.atan2(ShipsConfig.Camera.Height, ShipsConfig.Camera.Distance)
local minPitch = math.rad(ShipsConfig.Camera.MinPitchDegrees)
local maxPitch = math.rad(ShipsConfig.Camera.MaxPitchDegrees)
local orbitYaw = 0
local orbitPitch = defaultPitch
local smoothHullPos: Vector3? = nil
local enterStart: CFrame? = nil
local enterElapsed = 0
local draggingMouse = false
local activeTouch: InputObject? = nil
local lastTouchPos: Vector3? = nil
local gamepadStick = Vector2.zero

-- ===== Helper =====

local function localHumanoid(): Humanoid?
	local character = localPlayer.Character
	return character and character:FindFirstChildOfClass("Humanoid")
end

-- Kapal tempat pemain lokal berdiri/duduk (cek posisi di ruang lokal Hull).
local function shipAboard(): (Model?, BasePart?)
	local character = localPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return nil, nil
	end
	local found: Model?, foundHull: BasePart? = nil, nil
	ShipSimulation.forEachShip(function(model, hull)
		local localPos = hull.CFrame:PointToObjectSpace(root.Position)
		local half = model:GetExtentsSize() / 2
		if math.abs(localPos.X) <= half.X + 2 and math.abs(localPos.Z) <= half.Z + 2 and localPos.Y > -6 then
			if localPos.Y < half.Y * 2 + 6 then
				found, foundHull = model, hull
			end
		end
	end)
	return found, foundHull
end

local function helmSeatOf(model: Model): Seat?
	local seat = model:FindFirstChild("HelmSeat")
	return if seat and seat:IsA("Seat") then seat else nil
end

-- ===== Tombol sentuh -> InputAction =====

local function bindTouchButtons()
	local context = localPlayer:WaitForChild(ShipSimulation.InputContextName, 30)
	if not context then
		return
	end
	for _, name in ShipSimulation.Actions do
		local action = context:WaitForChild(name, 10)
		local button = helmButtons[name]
		if action and button and not action:FindFirstChild("TouchBinding") then
			local binding = Instance.new("InputBinding")
			binding.Name = "TouchBinding"
			binding.UIButton = button
			binding.Parent = action
		end
	end
end

-- ===== UI =====

local function buildHud()
	local gui = Instance.new("ScreenGui")
	gui.Name = "ShipHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

	status = Greybox.frame("Status", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -12),
		Size = UDim2.fromOffset(300, 92),
		BackgroundTransparency = 0.15,
		Visible = false,
	}, gui)
	speedLabel = Greybox.label("SpeedLabel", "", {
		Position = UDim2.fromOffset(10, 4),
		Size = UDim2.new(0.5, -10, 0, 28),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, status)
	sailLabel = Greybox.label("SailLabel", "", {
		Position = UDim2.new(0.5, 0, 0, 4),
		Size = UDim2.new(0.5, -10, 0, 28),
		TextXAlignment = Enum.TextXAlignment.Right,
	}, status)
	local bar = Greybox.frame("HealthBar", {
		Position = UDim2.fromOffset(10, 38),
		Size = UDim2.new(1, -20, 0, 14),
		BackgroundColor3 = Color3.fromRGB(40, 30, 24),
	}, status)
	healthFill = Greybox.frame("Fill", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(196, 72, 56),
	}, bar)
	warning = Greybox.label("Warning", "", {
		Position = UDim2.fromOffset(10, 58),
		Size = UDim2.new(1, -20, 0, 28),
		TextColor3 = Color3.fromRGB(255, 196, 110),
	}, status)

	helmControls = Greybox.frame("HelmControls", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -112),
		Size = UDim2.new(1, -24, 0, 90),
		BackgroundTransparency = 1,
		Visible = false,
	}, gui)
	-- Kiri: belok. Kanan: kecepatan (+/-). Tengah atas: lepas kemudi. Ukuran besar & terpisah agar nyaman di HP.
	local layout = {
		SteerLeft = { "SteerLeftButton", "<", UDim2.fromOffset(0, 0), UDim2.fromOffset(86, 86), Vector2.zero },
		SteerRight = { "SteerRightButton", ">", UDim2.fromOffset(96, 0), UDim2.fromOffset(86, 86), Vector2.zero },
		SailDown = { "SailDownButton", "Speed -", UDim2.new(1, -186, 0, 0), UDim2.fromOffset(86, 86), Vector2.zero },
		SailUp = { "SailUpButton", "Speed +", UDim2.new(1, -90, 0, 0), UDim2.fromOffset(86, 86), Vector2.zero },
		LeaveHelm = {
			"LeaveHelmButton",
			"Leave Helm",
			UDim2.new(0.5, 0, 0, -6),
			UDim2.fromOffset(132, 48),
			Vector2.new(0.5, 1),
		},
	}
	for action, spec in layout do
		helmButtons[action] = Greybox.button(spec[1], spec[2], function() end, {
			AnchorPoint = spec[5],
			Position = spec[3],
			Size = spec[4],
		}, helmControls)
	end
	hint = Greybox.label("Hint", "W/S: speed +/-   A/D: steer   Right-drag: look   E / Space: leave helm", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 0, -4),
		Size = UDim2.fromOffset(560, 26),
		BackgroundTransparency = 1,
	}, helmControls)

	gui.Parent = localPlayer:WaitForChild("PlayerGui")
end

local function updateHelmControlsVisibility()
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	helmControls.Visible = isHelmsman
	for _, button in helmButtons do
		button.Visible = touch
	end
	hint.Visible = not touch
end

local function renderHud(hull: BasePart?, model: Model?)
	status.Visible = hull ~= nil
	if not hull or not model then
		return
	end
	local stats = ShipsConfig.Stats[model:GetAttribute("ShipId") :: string] or ShipsConfig.Stats.StarterShip
	local speed = (hull:GetAttribute("Speed") or 0) :: number
	local targetSpeed = (hull:GetAttribute("TargetSpeed") or 0) :: number
	local anchored = targetSpeed <= 0
	local health = (hull:GetAttribute("Health") or stats.MaxHealth) :: number
	local shownSpeed = math.round(speed)
	local shownTarget = math.round(targetSpeed)
	speedLabel.Text = if shownSpeed == shownTarget
		then `Speed: {shownTarget} kn`
		else `Speed: {shownSpeed} -> {shownTarget} kn`
	sailLabel.Text = if anchored then ShipsConfig.ModeNames.Anchored else ShipsConfig.ModeNames.Sailing
	healthFill.Size = UDim2.fromScale(math.clamp(health / stats.MaxHealth, 0, 1), 1)
	if hull:GetAttribute("Grounded") == true then
		warning.Text = if not anchored
			then "Run aground! Slow to 0 (Anchor) or push free"
			else "Run aground! Push the ship free"
	elseif (hull:GetAttribute("PushTime") or 0) :: number > 0 then
		warning.Text = "Pushing free..."
	else
		warning.Text = ""
	end
end

-- ===== Kamera Drone View (orbit 360° dengan jarak zoom tetap) =====

local function stopCameraDrag()
	if draggingMouse then
		draggingMouse = false
		if UserInputService.MouseBehavior == Enum.MouseBehavior.LockCurrentPosition then
			UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		end
	end
	activeTouch = nil
	lastTouchPos = nil
	gamepadStick = Vector2.zero
end

local function bindCameraOrbitInput()
	local cam = ShipsConfig.Camera
	UserInputService.InputBegan:Connect(function(input, gameProcessed)
		if not isHelmsman or gameProcessed then
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseButton2 then
			draggingMouse = true
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCurrentPosition
		elseif input.UserInputType == Enum.UserInputType.Touch and not activeTouch then
			activeTouch = input
			lastTouchPos = input.Position
		end
	end)

	UserInputService.InputChanged:Connect(function(input)
		if not isHelmsman then
			return
		end
		if input == activeTouch then
			local delta = input.Delta
			if delta.X == 0 and delta.Y == 0 and lastTouchPos then
				delta = input.Position - lastTouchPos
			end
			lastTouchPos = input.Position
			orbitYaw -= delta.X * cam.TouchOrbitSensitivity
			orbitPitch = math.clamp(orbitPitch + delta.Y * cam.TouchOrbitSensitivity, minPitch, maxPitch)
		elseif input.KeyCode == Enum.KeyCode.Thumbstick2 then
			local pos = Vector2.new(input.Position.X, input.Position.Y)
			gamepadStick = if pos.Magnitude >= cam.GamepadDeadzone then pos else Vector2.zero
		end
	end)

	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton2 and draggingMouse then
			draggingMouse = false
			if UserInputService.MouseBehavior == Enum.MouseBehavior.LockCurrentPosition then
				UserInputService.MouseBehavior = Enum.MouseBehavior.Default
			end
		elseif input == activeTouch then
			activeTouch = nil
			lastTouchPos = nil
		elseif input.KeyCode == Enum.KeyCode.Thumbstick2 then
			gamepadStick = Vector2.zero
		end
	end)
end

local function updateCamera(hull: BasePart, dt: number)
	local camera = Workspace.CurrentCamera
	local cam = ShipsConfig.Camera
	-- Mouse klik kanan (atau shift-lock): pakai GetMouseDelta agar mengikuti sensitivitas menu Roblox.
	if draggingMouse then
		if UserInputService.MouseBehavior ~= Enum.MouseBehavior.LockCurrentPosition then
			UserInputService.MouseBehavior = Enum.MouseBehavior.LockCurrentPosition
		end
		local delta = UserInputService:GetMouseDelta()
		if delta.X ~= 0 or delta.Y ~= 0 then
			orbitYaw -= delta.X * cam.OrbitSensitivity
			orbitPitch = math.clamp(orbitPitch + delta.Y * cam.OrbitSensitivity, minPitch, maxPitch)
		end
	elseif UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter then
		local delta = UserInputService:GetMouseDelta()
		if delta.X ~= 0 or delta.Y ~= 0 then
			orbitYaw -= delta.X * cam.OrbitSensitivity
			orbitPitch = math.clamp(orbitPitch + delta.Y * cam.OrbitSensitivity, minPitch, maxPitch)
		end
	end
	if gamepadStick.Magnitude > 0 then
		orbitYaw -= gamepadStick.X * cam.GamepadOrbitSpeed * dt
		orbitPitch = math.clamp(orbitPitch - gamepadStick.Y * cam.GamepadOrbitSpeed * dt, minPitch, maxPitch)
	end

	local posAlpha = 1 - math.exp(-cam.Smoothness * dt)
	smoothHullPos = if smoothHullPos then (smoothHullPos :: Vector3):Lerp(hull.Position, posAlpha) else hull.Position
	local anchor = smoothHullPos :: Vector3

	local look = hull.CFrame.LookVector
	local shipYaw = math.atan2(-look.X, -look.Z)
	local totalYaw = shipYaw + orbitYaw
	local camForward = Vector3.new(-math.sin(totalYaw), 0, -math.cos(totalYaw))

	-- Koordinat bola beradius tetap (orbitDistance) sehingga memutar kamera tidak mengubah zoom.
	local horizDist = orbitDistance * math.cos(orbitPitch)
	local height = orbitDistance * math.sin(orbitPitch)
	local target = anchor + camForward * cam.LookAhead
	local goal = CFrame.lookAt(anchor - camForward * horizDist + Vector3.yAxis * height, target)

	if enterStart then
		enterElapsed += dt
		local duration = math.max(cam.EnterDuration, 0.05)
		local t = math.clamp(enterElapsed / duration, 0, 1)
		local alpha = 1 - (1 - t) ^ 3
		cameraCFrame = (enterStart :: CFrame):Lerp(goal, alpha)
		if t >= 1 then
			enterStart = nil
		end
	else
		cameraCFrame = goal
	end

	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = cameraCFrame :: CFrame
end

local function releaseCamera(finalCFrame: CFrame?)
	cameraCFrame = nil
	exitCamera = nil
	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	local humanoid = localHumanoid()
	if humanoid then
		camera.CameraSubject = humanoid
	end
	if finalCFrame then
		camera.CFrame = finalCFrame
	end
end

local function beginExitCamera()
	local startCF = cameraCFrame or Workspace.CurrentCamera.CFrame
	cameraCFrame = nil
	local flatLook = Vector3.new(startCF.LookVector.X, 0, startCF.LookVector.Z)
	local lookDir = if flatLook.Magnitude > 1e-3 then flatLook.Unit else Vector3.new(0, 0, -1)
	exitCamera = {
		Start = startCF,
		Elapsed = 0,
		LookDir = lookDir,
	}
end

local function stepExitCamera(dt: number)
	local state = exitCamera
	if not state then
		return
	end
	local character = localPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = localHumanoid()
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		releaseCamera()
		return
	end
	local cam = ShipsConfig.Camera
	state.Elapsed += dt
	local duration = math.max(cam.ExitDuration, 0.05)
	local t = math.clamp(state.Elapsed / duration, 0, 1)
	-- Ease-out kubik agar kamera meluncur cepat lalu mendarat halus di belakang pemain.
	local alpha = 1 - (1 - t) ^ 3
	local focus = root.Position + Vector3.new(0, 1.5, 0)
	local goalPos = focus - state.LookDir * cam.ExitDistance + Vector3.new(0, cam.ExitHeight, 0)
	local goalCF = CFrame.lookAt(goalPos, focus)
	if t >= 1 then
		releaseCamera(goalCF)
	else
		local camera = Workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = state.Start:Lerp(goalCF, alpha)
	end
end

-- ===== Siklus =====

function ShipController:Init()
	ShipSimulation.initialize()
end

function ShipController:Start()
	buildHud()
	bindCameraOrbitInput()
	task.spawn(bindTouchButtons)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(updateHelmControlsVisibility)
	updateHelmControlsVisibility()

	RunService.RenderStepped:Connect(function(dt)
		local model, hull = shipAboard()
		local humanoid = localHumanoid()
		local seat = model and helmSeatOf(model)
		local helmsman = seat ~= nil and humanoid ~= nil and seat.Occupant == humanoid

		if helmsman ~= isHelmsman then
			isHelmsman = helmsman
			updateHelmControlsVisibility()
			if helmsman then
				exitCamera = nil
				orbitYaw = 0
				orbitPitch = defaultPitch
				smoothHullPos = hull and hull.Position or nil
				enterStart = Workspace.CurrentCamera.CFrame
				enterElapsed = 0
				cameraCFrame = enterStart
				if humanoid then
					humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
				end
			else
				stopCameraDrag()
				smoothHullPos = nil
				enterStart = nil
				beginExitCamera()
				task.delay(0.15, function()
					local currentHumanoid = localHumanoid()
					if not isHelmsman and currentHumanoid then
						currentHumanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
					end
				end)
			end
		end
		if helmsman and hull then
			updateCamera(hull, dt)
		elseif exitCamera then
			stepExitCamera(dt)
		end
		renderHud(hull, model)
	end)
end

return ShipController
