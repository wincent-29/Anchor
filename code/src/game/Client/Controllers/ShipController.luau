--!strict
-- Klien kapal: menjalankan simulasi bersama (prediksi), kamera Drone View juru mudi, HUD kemudi,
-- dan tombol kemudi layar sentuh.
-- Kecepatan & peringatan tampil di Ui/TopBar; HP kapal di ShipHealthController.
-- Kontrak UI final: ScreenGui "ShipHud"
--   > Frame "HelmControls" (ImageButton "SailUpButton", "SailDownButton", "SteerLeftButton", "SteerRightButton",
--     "LeaveHelmButton"; TextLabel "Hint"). Tombol diikat ke InputAction lewat InputBinding.UIButton (bukan klik manual).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local ShipAboard = require(script.Parent.Parent.ShipAboard)
local FogCamera = require(script.Parent.Parent.Fog.FogCamera)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)
local TopBar = require(script.Parent.Parent.Ui.TopBar)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local SailFade = require(script.Parent.Parent.SailFade)

local ShipsConfig = Config.Ships
local localPlayer = Players.LocalPlayer

local ShipController = {}

local helmControls: any
local hint: TextLabel
local helmButtons: { [string]: ImageButton } = {}
local helmBindings: { [string]: InputBinding } = {}
local touchHeld: { [string]: boolean } = {}

-- Tombol keyboard & gamepad per aksi kemudi (dibaca tiap frame agar tidak pernah nyangkut).
local KEY_BINDINGS: { [string]: { Enum.KeyCode } } = {
	SailUp = { Enum.KeyCode.W, Enum.KeyCode.Up, Enum.KeyCode.ButtonR1 },
	SailDown = { Enum.KeyCode.S, Enum.KeyCode.Down, Enum.KeyCode.ButtonL1 },
	SteerLeft = { Enum.KeyCode.A, Enum.KeyCode.Left, Enum.KeyCode.DPadLeft },
	SteerRight = { Enum.KeyCode.D, Enum.KeyCode.Right, Enum.KeyCode.DPadRight },
	LeaveHelm = { Enum.KeyCode.Space, Enum.KeyCode.E, Enum.KeyCode.ButtonB },
}

type ExitCameraState = {
	Start: CFrame,
	Elapsed: number,
	LookDir: Vector3,
}

local isHelmsman = false
local waitLeaveRelease = false
local cameraCFrame: CFrame? = nil
local exitCamera: ExitCameraState? = nil

-- State orbit kamera Drone View. Jarak zoom tetap per kapal: Config.Ships.Camera, atau Stats.<kapal>.HelmCameraDistance.
local baseDistance = math.sqrt(ShipsConfig.Camera.Distance ^ 2 + ShipsConfig.Camera.Height ^ 2)
local orbitDistance = baseDistance
local lookAhead = ShipsConfig.Camera.LookAhead
local sailFade = SailFade.new()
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

local function helmSeatOf(model: Model): Seat?
	local seat = model:FindFirstChild("HelmSeat")
	return if seat and seat:IsA("Seat") then seat else nil
end

-- ===== Input kemudi (Scriptable InputBinding) =====

local function isAnyKeyDown(keys: { Enum.KeyCode }): boolean
	for _, keyCode in keys do
		if UserInputService:IsKeyDown(keyCode) then
			return true
		end
	end
	return false
end

local function clearTouchHeld()
	table.clear(touchHeld)
end

local function pushHelmInputs()
	local active = isHelmsman and UserInputService:GetFocusedTextBox() == nil
	for _, name in ShipSimulation.Actions do
		local binding = helmBindings[name]
		if binding then
			local raw = active and (touchHeld[name] == true or isAnyKeyDown(KEY_BINDINGS[name]))
			local wanted = raw
			if name == "LeaveHelm" and waitLeaveRelease then
				if not raw then
					waitLeaveRelease = false
				end
				wanted = false
			end
			binding:Fire(wanted)
		end
	end
end

local function bindHelmInputs()
	local context = localPlayer:WaitForChild(ShipSimulation.InputContextName, 30)
	if not context then
		return
	end
	for _, name in ShipSimulation.Actions do
		local action = context:WaitForChild(name, 10)
		local binding = action and action:WaitForChild("Client", 10)
		if binding and binding:IsA("InputBinding") then
			helmBindings[name] = binding
		end
	end
end

-- ===== UI =====

local function bindHud()
	helmControls = Hud.find(Hud.screen("ShipHud"), "HelmControls")
	for _, action in ShipSimulation.Actions do
		local button = helmControls:FindFirstChild(`{action}Button`)
		if button then
			helmButtons[action] = button
			Hud.bindPress(button)
			button.InputBegan:Connect(function(input)
				if
					input.UserInputType == Enum.UserInputType.Touch
					or input.UserInputType == Enum.UserInputType.MouseButton1
				then
					touchHeld[action] = true
				end
			end)
			button.InputEnded:Connect(function(input)
				if
					input.UserInputType == Enum.UserInputType.Touch
					or input.UserInputType == Enum.UserInputType.MouseButton1
				then
					touchHeld[action] = nil
				end
			end)
		end
	end
	hint = helmControls.Hint
	hint.Text = Text.Helm.Hint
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
	if not hull or not model then
		TopBar.set("Ship", Text.TopBar.Ashore)
		TopBar.setWarning("")
		return
	end
	local speed = (hull:GetAttribute("Speed") or 0) :: number
	local targetSpeed = (hull:GetAttribute("TargetSpeed") or 0) :: number
	local anchored = targetSpeed <= 0
	local shownSpeed = math.round(speed)
	local shownTarget = math.round(targetSpeed)
	local speedText = if shownSpeed == shownTarget
		then Text.TopBar.Speed:format(shownTarget)
		else Text.TopBar.SpeedChanging:format(shownSpeed, shownTarget)
	TopBar.set("Ship", if anchored and shownSpeed == 0 then ShipsConfig.ModeNames.Anchored else speedText)
	if hull:GetAttribute("Grounded") == true then
		TopBar.setWarning(
			if not anchored then "Run aground! Slow to 0 (Anchor) or push free" else "Run aground! Push the ship free"
		)
	elseif (hull:GetAttribute("PushTime") or 0) :: number > 0 then
		TopBar.setWarning("Pushing free...")
	else
		TopBar.setWarning("")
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
	local target = anchor + camForward * lookAhead
	local position = anchor - camForward * horizDist + Vector3.yAxis * height
	local goal = CFrame.lookAt(FogCamera.limit(anchor, position, dt, true), target)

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

-- Kapal besar dilihat dari lebih jauh; titik pandang di depan haluan ikut menjauh supaya sudutnya sama.
local function fitCamera(model: Model?)
	local id = model and model:GetAttribute("ShipId")
	local stats = if type(id) == "string" then (ShipsConfig.Stats :: any)[id] else nil
	orbitDistance = stats and stats.HelmCameraDistance or baseDistance
	lookAhead = ShipsConfig.Camera.LookAhead * orbitDistance / baseDistance
end

local function releaseCamera(finalCFrame: CFrame?)
	cameraCFrame = nil
	exitCamera = nil
	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	local humanoid = LocalCharacter.humanoid()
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
	local humanoid = LocalCharacter.humanoid()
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
	bindHud()
	bindCameraOrbitInput()
	task.spawn(bindHelmInputs)
	UserInputService.WindowFocusReleased:Connect(clearTouchHeld)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(updateHelmControlsVisibility)
	updateHelmControlsVisibility()

	RunService.RenderStepped:Connect(function(dt)
		local model, hull = ShipAboard.find()
		local humanoid = LocalCharacter.humanoid()
		local seat = model and helmSeatOf(model)
		local helmsman = seat ~= nil and humanoid ~= nil and seat.Occupant == humanoid

		if helmsman ~= isHelmsman then
			isHelmsman = helmsman
			waitLeaveRelease = helmsman
			updateHelmControlsVisibility()
			if helmsman then
				exitCamera = nil
				fitCamera(model)
				sailFade:set(model, ShipsConfig.Camera.SailTransparency)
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
				clearTouchHeld()
				stopCameraDrag()
				sailFade:set(nil, 0)
				smoothHullPos = nil
				enterStart = nil
				beginExitCamera()
				task.delay(0.15, function()
					local currentHumanoid = LocalCharacter.humanoid()
					if not isHelmsman and currentHumanoid then
						currentHumanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
					end
				end)
			end
		end
		pushHelmInputs()
		if helmsman and hull then
			updateCamera(hull, dt)
		elseif exitCamera then
			stepExitCamera(dt)
		end
		renderHud(hull, model)
	end)
end

return ShipController
