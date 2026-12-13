--!strict
-- Ikon kapal bulat di sebelah minimap dengan cincin HP di sekelilingnya. GREYBOX (Design Backlog GM-03).
-- Cincin dibagi garis pembatas tiap Config.GameHud.ShipHealth.SegmentHealth HP, jadi Hull yang lebih tebal terlihat
-- punya lebih banyak sektor. HP dibaca dari ReplicatedStorage.ShipControls, jadi tetap benar saat kapal jauh.
-- Kontrak UI final: ScreenGui "ShipHealthHud" > Frame "Ring" (Frame "Tick" & "Divider", Frame "Center" > "Icon")
--   > TextLabel "Amount".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Text = require(script.Parent.Parent.Text)
local Icons = require(script.Parent.Parent.Ui.Icons)

local HudConfig = Config.GameHud
local RingConfig = HudConfig.ShipHealth

local FULL_COLOR = Color3.fromRGB(112, 196, 104)
local LOW_COLOR = Color3.fromRGB(214, 72, 56)
local EMPTY_COLOR = Color3.fromRGB(58, 44, 40)
local DIVIDER_COLOR = Color3.fromRGB(20, 16, 14)
local LEAK_COLOR = Color3.fromRGB(255, 170, 60)

local ShipHealthController = {}

local ring: Frame
local amount: TextLabel
local statusLabel: TextLabel
local hullStatus: Instance?
local ticks: { Frame } = {}
local shownHealth = -1
local shownMax = -1

-- Batang tegak lurus cincin pada `fraction` putaran (searah jarum jam dari atas).
local function radial(
	name: string,
	fraction: number,
	width: number,
	length: number,
	color: Color3,
	zIndex: number
): Frame
	local angle = fraction * 2 * math.pi
	local radius = RingConfig.Size / 2 - RingConfig.Thickness / 2
	return Greybox.frame(name, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, math.sin(angle) * radius, 0.5, -math.cos(angle) * radius),
		Size = UDim2.fromOffset(width, length),
		Rotation = math.deg(angle),
		BackgroundColor3 = color,
		ZIndex = zIndex,
	}, ring)
end

local function rebuildDividers(maxHealth: number)
	for _, child in ring:GetChildren() do
		if child.Name == "Divider" then
			child:Destroy()
		end
	end
	local boundary = 0
	while boundary < maxHealth do
		radial("Divider", boundary / maxHealth, RingConfig.DividerWidth, RingConfig.Thickness + 4, DIVIDER_COLOR, 3)
		boundary += RingConfig.SegmentHealth
	end
end

local function render(health: number, maxHealth: number)
	if health == shownHealth and maxHealth == shownMax then
		return
	end
	if maxHealth ~= shownMax then
		rebuildDividers(maxHealth)
	elseif health < shownHealth then
		HudMotion.pop(ring)
	end
	shownHealth, shownMax = health, maxHealth
	local ratio = math.clamp(health / maxHealth, 0, 1)
	local color = LOW_COLOR:Lerp(FULL_COLOR, ratio)
	for index, tick in ticks do
		tick.BackgroundColor3 = if (index - 0.5) / #ticks <= ratio then color else EMPTY_COLOR
	end
	amount.Text = tostring(math.ceil(health))
	ring.Visible = true
end

-- Satu baris di bawah HP: lubang aktif (peringatan), sedang pulih (hijau), atau kosong.
local function renderStatus()
	if not hullStatus then
		hullStatus = ReplicatedStorage:FindFirstChild("ShipHull")
	end
	local source = hullStatus
	local holes = source and source:GetAttribute("Holes")
	if type(holes) == "number" and holes > 0 then
		statusLabel.Text = Text.Hull.Leaking:format(holes)
		statusLabel.TextColor3 = LEAK_COLOR
	elseif source and source:GetAttribute("Recovering") == true then
		statusLabel.Text = Text.Hull.Recovering
		statusLabel.TextColor3 = FULL_COLOR
	else
		statusLabel.Text = ""
	end
end

local function layout()
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	local compact = math.min(view.X, view.Y) < HudConfig.CompactShortestSide
	local minimapSize = if compact then HudConfig.Minimap.CompactSize else HudConfig.Minimap.Size
	ring.Position = UDim2.fromOffset(minimapSize + 18, 8)
end

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "ShipHealthHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	ring = Greybox.frame("Ring", {
		Size = UDim2.fromOffset(RingConfig.Size, RingConfig.Size),
		BackgroundTransparency = 1,
		Visible = false,
	}, gui)
	local circumference = math.pi * RingConfig.Size
	for index = 1, RingConfig.Ticks do
		local fraction = (index - 0.5) / RingConfig.Ticks
		local tick = radial("Tick", fraction, circumference / RingConfig.Ticks + 1, RingConfig.Thickness, FULL_COLOR, 2)
		local corner = tick:FindFirstChildOfClass("UICorner")
		if corner then
			corner:Destroy()
		end
		ticks[index] = tick
	end
	local inner = RingConfig.Size - RingConfig.Thickness * 2
	local center = Greybox.frame("Center", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(inner, inner),
		BackgroundTransparency = 0.2,
	}, ring)
	local round = center:FindFirstChildOfClass("UICorner") :: UICorner
	round.CornerRadius = UDim.new(0.5, 0)
	Icons.create("Ship", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.85, 0.85),
		ZIndex = 2,
	}, center)
	amount = Greybox.label("Amount", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 1, 2),
		Size = UDim2.fromOffset(RingConfig.Size, 15),
		TextStrokeTransparency = 0.4,
	}, ring)
	statusLabel = Greybox.label("Status", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 1, 17),
		Size = UDim2.fromOffset(RingConfig.Size + 40, 12),
		TextStrokeTransparency = 0.4,
	}, ring)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

function ShipHealthController:Start()
	build()
	layout()
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
	end
	local controls = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder)
	RunService.Heartbeat:Connect(function()
		local control = controls:FindFirstChildOfClass("Configuration")
		local health = control and control:GetAttribute("Health")
		local maxHealth = control and control:GetAttribute("MaxHealth")
		if health and maxHealth then
			render(health :: number, maxHealth :: number)
		end
		renderStatus()
	end)
end

return ShipHealthController
