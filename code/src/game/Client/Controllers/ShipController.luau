--!strict
-- Klien kapal: menjalankan simulasi bersama (prediksi), kamera Drone View juru mudi, HUD kapal GREYBOX
-- (Design Backlog GM-03), dan tombol kemudi layar sentuh.
-- Kontrak UI final: ScreenGui "ShipHud"
--   > Frame "Status" (TextLabel "SpeedLabel", "SailLabel", Frame "HealthBar" > Frame "Fill", TextLabel "Warning")
--   > Frame "HelmControls" (TextButton "SailUpButton", "SailDownButton", "SteerLeftButton", "SteerRightButton";
--     TextLabel "Hint"). Tombol diikat ke InputAction lewat InputBinding.UIButton (bukan klik manual).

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

local isHelmsman = false
local cameraCFrame: CFrame? = nil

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
	-- Kiri: belok. Kanan: layar. Ukuran besar & terpisah agar nyaman di HP.
	local layout = {
		SteerLeft = { "SteerLeftButton", "<", UDim2.fromOffset(0, 0) },
		SteerRight = { "SteerRightButton", ">", UDim2.fromOffset(96, 0) },
		SailDown = { "SailDownButton", "Sail -", UDim2.new(1, -186, 0, 0) },
		SailUp = { "SailUpButton", "Sail +", UDim2.new(1, -90, 0, 0) },
	}
	for action, spec in layout do
		helmButtons[action] = Greybox.button(spec[1], spec[2], function() end, {
			Position = spec[3],
			Size = UDim2.fromOffset(86, 86),
		}, helmControls)
	end
	hint = Greybox.label("Hint", "W/S: sails   A/D: steer   Space: leave helm", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 0, -4),
		Size = UDim2.fromOffset(420, 26),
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
	local sail = (hull:GetAttribute("Sail") or 1) :: number
	local health = (hull:GetAttribute("Health") or stats.MaxHealth) :: number
	speedLabel.Text = `Speed: {math.round(speed)} kn`
	sailLabel.Text = ShipsConfig.SailNames[sail] or ""
	healthFill.Size = UDim2.fromScale(math.clamp(health / stats.MaxHealth, 0, 1), 1)
	if hull:GetAttribute("Grounded") == true then
		warning.Text = if sail > 1 then "Run aground! Lower sails or push free" else "Run aground! Push the ship free"
	elseif (hull:GetAttribute("PushTime") or 0) :: number > 0 then
		warning.Text = "Pushing free..."
	else
		warning.Text = ""
	end
end

-- ===== Kamera Drone View =====

local function updateCamera(hull: BasePart, dt: number)
	local camera = Workspace.CurrentCamera
	local cam = ShipsConfig.Camera
	local look = hull.CFrame.LookVector
	local forward = Vector3.new(look.X, 0, look.Z).Unit
	local target = hull.Position + forward * cam.LookAhead
	local goal = CFrame.lookAt(hull.Position - forward * cam.Distance + Vector3.yAxis * cam.Height, target)
	local alpha = 1 - math.exp(-cam.Smoothness * dt)
	cameraCFrame = if cameraCFrame then (cameraCFrame :: CFrame):Lerp(goal, alpha) else goal
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = cameraCFrame :: CFrame
end

local function releaseCamera()
	cameraCFrame = nil
	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	local humanoid = localHumanoid()
	if humanoid then
		camera.CameraSubject = humanoid
	end
end

-- ===== Siklus =====

function ShipController:Init()
	ShipSimulation.initialize()
end

function ShipController:Start()
	buildHud()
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
			if not helmsman then
				releaseCamera()
			end
		end
		if helmsman and hull then
			updateCamera(hull, dt)
		end
		renderHud(hull, model)
	end)
end

return ShipController
