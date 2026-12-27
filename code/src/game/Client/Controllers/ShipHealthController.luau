--!strict
-- Ikon kapal bulat di sebelah minimap dengan cincin HP di sekelilingnya. Pindah ke tepi saat minimap disembunyikan.
-- Cincin dibagi garis pembatas tiap Config.GameHud.ShipHealth.SegmentHealth HP, jadi Hull yang lebih tebal terlihat
-- punya lebih banyak sektor. HP dibaca dari ReplicatedStorage.ShipControls, jadi tetap benar saat kapal jauh.
-- Kontrak UI: ScreenGui "ShipHealthHud" > Frame "Ship" > Frame "Ring" (diisi "Tick" & "Divider" di sini), TextLabel
--   "Amount", ImageLabel "Leaks" (TextLabel "Label"), TextLabel "Recovering".

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Activity = require(script.Parent.Parent.Activity)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)

local RingConfig = Config.GameHud.ShipHealth

local FULL_COLOR = Color3.fromHex("6fa544")
local LOW_COLOR = Color3.fromHex("b5342b")
local EMPTY_COLOR = Color3.fromHex("5a4030")
local DIVIDER_COLOR = Color3.fromHex("2b1a0d")
local RING_INSET = 3 -- piksel tepi gelap di luar cincin

local ShipHealthController = {}

local ship: any
local ring: Frame
local hullStatus: Instance?
local ticks: { Frame } = {}
local shownHealth = -1
local shownMax = -1

local function ringRadius(): number
	return ring.Size.X.Offset / 2 - RING_INSET
end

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
	local radius = ringRadius() - RingConfig.Thickness / 2
	local bar = Instance.new("Frame")
	bar.Name = name
	bar.AnchorPoint = Vector2.new(0.5, 0.5)
	bar.Position = UDim2.new(0.5, math.sin(angle) * radius, 0.5, -math.cos(angle) * radius)
	bar.Size = UDim2.fromOffset(width, length)
	bar.Rotation = math.deg(angle)
	bar.BackgroundColor3 = color
	bar.BorderSizePixel = 0
	bar.ZIndex = zIndex
	bar.Parent = ring
	return bar
end

local function rebuildDividers(maxHealth: number)
	for _, child in ring:GetChildren() do
		if child.Name == "Divider" then
			child:Destroy()
		end
	end
	local boundary = 0
	while boundary < maxHealth do
		radial("Divider", boundary / maxHealth, RingConfig.DividerWidth, RingConfig.Thickness, DIVIDER_COLOR, 3)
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
		HudMotion.pop(ship)
	end
	shownHealth, shownMax = health, maxHealth
	local ratio = math.clamp(health / maxHealth, 0, 1)
	local color = LOW_COLOR:Lerp(FULL_COLOR, ratio)
	for index, tick in ticks do
		tick.BackgroundColor3 = if (index - 0.5) / #ticks <= ratio then color else EMPTY_COLOR
	end
	ship.Amount.Text = tostring(math.ceil(health))
	ship.Visible = true
end

-- Satu baris di bawah HP: lubang aktif (peringatan), sedang pulih (hijau), atau kosong.
local function renderStatus()
	if not hullStatus then
		hullStatus = ReplicatedStorage:FindFirstChild("ShipHull")
	end
	local source = hullStatus
	local holes = source and source:GetAttribute("Holes")
	local leaking = type(holes) == "number" and holes > 0
	ship.Leaks.Visible = leaking
	if leaking then
		Hud.setText(ship.Leaks, Text.Hull.Leaking:format(holes :: number))
	end
	local recovering = not leaking and source ~= nil and source:GetAttribute("Recovering") == true
	ship.Recovering.Text = if recovering then Text.Hull.Recovering else ""
end

local function bindHud()
	ship = Hud.find(Hud.screen("ShipHealthHud"), "Ship")
	ring = ship.Ring
	local width = 2 * math.pi * ringRadius() / RingConfig.Ticks + 1
	for index = 1, RingConfig.Ticks do
		ticks[index] = radial("Tick", (index - 0.5) / RingConfig.Ticks, width, RingConfig.Thickness, FULL_COLOR, 2)
	end
end

local function place()
	Hud.variant(ship, if Activity.showsHud("MapHud") then nil else "Alone")
end

function ShipHealthController:Start()
	bindHud()
	place()
	Activity.Changed:Connect(place)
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
