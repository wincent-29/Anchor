--!strict
-- Minimap (kanan atas) & map penuh (tombol M / ketuk minimap). Ketuk map penuh = pasang tanda kru; ketuk tandanya lagi =
-- hapus (ShipOrderService). Kartu di kanannya = keterangan tanda + tombol berlayar.
-- Kontrak UI: ScreenGui "MapHud" > ImageButton "Minimap" > CanvasGroup "Canvas"; Frame "FullMap" > ImageButton
--   "CloseButton", "SailButton", "RemoveMark", Frame "MarkCard" (TextLabel "Title", "Detail"), Frame "Chart" (diisi di sini).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local ActionClient = require(script.Parent.Parent.ActionClient)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)
local MapView = require(script.Parent.Parent.Ui.MapView)
local Cursor = require(script.Parent.Parent.Ui.Cursor)

local HudConfig = Config.GameHud
local MinimapConfig = HudConfig.Minimap
local FullMapConfig = HudConfig.FullMap

local SEA = Color3.fromHex("8cc6d2")
local SEA_EDGE = Color3.fromHex("5d9dac")
local FOG = Color3.fromHex("a8977a")
local FOG_EDGE = Color3.fromHex("7d6c52")
local EDGE_WIDTH = 2 -- piksel

local MapController = {}

local request = ActionClient.new("ShipOrder")

local minimap: any
local minimapView: MapView.MapView
local fullMap: any
local chart: Frame
local chartView: MapView.MapView
local gridFolder: Folder
local elapsed = 0

local function hexRadius(): number
	return (Workspace:GetAttribute("HexRadius") or Config.World.Map.HexRadius) :: number
end

local function layerCount(): number
	return (Workspace:GetAttribute("MapLayerCount") or 1) :: number
end

local function chartScale(): number
	return chart.Size.X.Offset / (2 * HexGrid.mapExtent(layerCount(), hexRadius()))
end

local function shipOrders(): Instance?
	return ReplicatedStorage:FindFirstChild("ShipOrders")
end

-- Tiga persegi panjang yang diputar 60 derajat membentuk satu hexagon penuh.
local function hexagon(center: Vector2, inner: number, color: Color3, zIndex: number)
	for turn = 0, 2 do
		local slab = Instance.new("Frame")
		slab.Name = "Cell"
		slab.AnchorPoint = Vector2.new(0.5, 0.5)
		slab.Position = UDim2.new(0.5, center.X, 0.5, center.Y)
		slab.Size = UDim2.fromOffset(inner * 2, inner * 2 / math.sqrt(3))
		slab.Rotation = turn * 60
		slab.BackgroundColor3 = color
		slab.BorderSizePixel = 0
		slab.ZIndex = zIndex
		slab.Parent = gridFolder
	end
end

-- Laut yang sudah terbuka biru; layer yang masih tertutup kabut cokelat pudar.
local function drawGrid()
	gridFolder:ClearAllChildren()
	local radius = hexRadius()
	local scale = chartScale()
	local inner = HexGrid.innerRadius(radius) * scale
	local unlocked = WorldProgress.unlockedLayer()
	for ring = 0, layerCount() - 1 do
		local locked = ring + 1 > unlocked
		for _, cell in HexGrid.ring(ring) do
			local world = HexGrid.toWorld(cell.Q, cell.R, radius) * scale
			local center = Vector2.new(world.X, world.Z)
			hexagon(center, inner, if locked then FOG_EDGE else SEA_EDGE, 0)
			hexagon(center, inner - EDGE_WIDTH / 2, if locked then FOG else SEA, 1)
		end
	end
end

-- Kartu tanda di kanan peta dan tombolnya.
local function renderMark()
	local orders = shipOrders()
	local position = orders and orders:GetAttribute("MarkPosition")
	local marked = typeof(position) == "Vector3"
	local card = fullMap.MarkCard
	fullMap.SailButton.Visible = marked
	fullMap.RemoveMark.Visible = marked
	if not orders or typeof(position) ~= "Vector3" then
		card.Title.Text = Text.Map.NoMarkTitle
		card.Detail.Text = Text.Map.NoMark
		return
	end
	local name = orders:GetAttribute("MarkName")
	card.Title.Text = if type(name) == "string" and name ~= "" then name else Text.Map.OpenSea
	local character = Players.LocalPlayer.Character
	local offset = if character then (character:GetPivot().Position - position) * Vector3.new(1, 0, 1) else Vector3.zero
	card.Detail.Text = Text.Map.MarkDistance:format(math.round(offset.Magnitude / 10) * 10)
	Hud.setText(
		fullMap.SailButton,
		if orders:GetAttribute("Order") == "Sail" then Text.Map.StopSailing else Text.Map.Sail
	)
end

local function setOpen(open: boolean)
	fullMap.Visible = open
	Cursor.hold("Map", open)
	if open then
		drawGrid()
	end
end

local function onChartTap(input: InputObject)
	local area = chart.AbsolutePosition + chart.AbsoluteSize / 2
	local offset = Vector2.new(input.Position.X, input.Position.Y) - area
	-- Ketukan dalam piksel layar; peta digambar sebelum diskalakan Ui/Hud.
	local scale = chartScale() * chart.AbsoluteSize.X / chart.Size.X.Offset
	local orders = shipOrders()
	local current = orders and orders:GetAttribute("MarkPosition")
	if typeof(current) == "Vector3" then
		local shown = Vector2.new(current.X, current.Z) * scale
		if (shown - offset).Magnitude <= FullMapConfig.MarkTapRadius then
			request("ClearMark")
			return
		end
	end
	request("SetMark", Vector3.new(offset.X / scale, 0, offset.Y / scale))
end

local function onSail()
	local orders = shipOrders()
	local sailing = orders ~= nil and orders:GetAttribute("Order") == "Sail"
	if request(if sailing then "TakeOver" else "Sail") then
		setOpen(false)
	end
end

local function bindHud()
	local gui = Hud.screen("MapHud")
	minimap = Hud.find(gui, "Minimap")
	minimapView = MapView.new(Hud.find(minimap, "Canvas"))
	fullMap = Hud.find(gui, "FullMap")
	chart = Hud.find(fullMap, "Chart")
	gridFolder = Instance.new("Folder")
	gridFolder.Name = "Grid"
	gridFolder.Parent = chart
	chartView = MapView.new(chart)
	local markArea = Instance.new("TextButton")
	markArea.Name = "MarkArea"
	markArea.Text = ""
	markArea.BackgroundTransparency = 1
	markArea.Size = UDim2.fromScale(1, 1)
	markArea.ZIndex = 8
	markArea.Activated:Connect(onChartTap)
	markArea.Parent = chart

	Hud.onClick(minimap, function()
		setOpen(true)
	end)
	Hud.onClick(fullMap.CloseButton, function()
		setOpen(false)
	end)
	Hud.onClick(fullMap.SailButton, onSail)
	Hud.onClick(fullMap.RemoveMark, function()
		request("ClearMark")
	end)
end

local function onRender(dt: number)
	elapsed += dt
	if elapsed < MinimapConfig.UpdateInterval then
		return
	end
	elapsed = 0
	if fullMap.Visible then
		chartView:render(Vector3.zero, chartScale(), { MinIslandSize = FullMapConfig.MinIslandSize })
		renderMark()
	end
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		local half = minimap.Canvas.Size.X.Offset / 2
		minimapView:render(root.Position, half / MinimapConfig.RadiusStuds, {
			PinRadius = half - MinimapConfig.EdgePadding,
		})
	end
end

function MapController:Start()
	bindHud()
	Hud.Changed:Connect(function()
		if fullMap.Visible then
			drawGrid()
		end
	end)
	for _, attribute in { "UnlockedLayer", "MapLayerCount" } do
		Workspace:GetAttributeChangedSignal(attribute):Connect(function()
			if fullMap.Visible then
				drawGrid()
			end
		end)
	end
	GameInput.onPressed("ToggleMap", function()
		setOpen(not fullMap.Visible)
	end)
	Activity.Changed:Connect(function()
		if not Activity.allowsInput("ToggleMap") then
			setOpen(false)
		end
	end)
	RunService.RenderStepped:Connect(onRender)
end

return MapController
