--!strict
-- Minimap (kiri atas) & map penuh (tombol M / ketuk minimap). Ketuk map penuh = pasang tanda kru; ketuk tandanya lagi =
-- hapus (ShipOrderService). GREYBOX (Design Backlog GM-11).
-- Kontrak UI final: ScreenGui "MapHud" > ImageButton/TextButton "Minimap" > CanvasGroup "Canvas";
--   Frame "FullMap" > TextLabel "Title", "Legend", TextButton "CloseButton", Frame "Chart" > TextButton "MarkArea".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local ActionClient = require(script.Parent.Parent.ActionClient)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local Text = require(script.Parent.Parent.Text)
local MapView = require(script.Parent.Parent.Ui.MapView)
local Cursor = require(script.Parent.Parent.Ui.Cursor)

local HudConfig = Config.GameHud
local MinimapConfig = HudConfig.Minimap
local FullMapConfig = HudConfig.FullMap

local SEA = Color3.fromRGB(44, 110, 135)
local LOCKED_SEA = Color3.fromRGB(125, 140, 150)
local GRID = Color3.fromRGB(210, 225, 230)
local HEADER = 40 -- piksel: baris judul dan legenda map penuh

local MARK_TAP_RADIUS = 18 -- piksel: ketukan sedekat ini dari tanda = menghapusnya

local MapController = {}

local request = ActionClient.new("ShipOrder")

local minimap: TextButton
local minimapView: MapView.MapView
local fullMap: Frame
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

local function viewport(): Vector2
	local camera = Workspace.CurrentCamera
	return if camera then camera.ViewportSize else Vector2.new(1280, 720)
end

-- Garis tepi sel hex; sel layer terkunci digambar lebih pudar dengan tanda "?".
local function drawGrid()
	gridFolder:ClearAllChildren()
	local radius = hexRadius()
	local scale = chartScale()
	local unlocked = WorldProgress.unlockedLayer()
	for ring = 0, layerCount() - 1 do
		local locked = ring + 1 > unlocked
		for _, cell in HexGrid.ring(ring) do
			local center = HexGrid.toWorld(cell.Q, cell.R, radius) * scale
			for side = 1, 6 do
				-- Pointy-top: titik tengah sisi berada di sudut 0, 60, 120, ... derajat.
				local angle = math.rad(60 * (side - 1))
				local reach = HexGrid.innerRadius(radius) * scale
				Greybox.frame("Edge", {
					AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.new(
						0.5,
						center.X + math.cos(angle) * reach,
						0.5,
						center.Z + math.sin(angle) * reach
					),
					Size = UDim2.fromOffset(1, radius * scale),
					Rotation = math.deg(angle),
					BackgroundColor3 = if locked then LOCKED_SEA else GRID,
					BackgroundTransparency = if locked then 0.5 else 0.35,
				}, gridFolder)
			end
			if locked then
				Greybox.label("Locked", "?", {
					AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.new(0.5, center.X, 0.5, center.Z),
					Size = UDim2.fromOffset(24, 24),
					TextTransparency = 0.5,
				}, gridFolder)
			end
		end
	end
end

local function layout()
	local view = viewport()
	local shortest = math.min(view.X, view.Y)
	local size = if shortest < HudConfig.CompactShortestSide then MinimapConfig.CompactSize else MinimapConfig.Size
	minimap.Size = UDim2.fromOffset(size, size)
	local side = math.floor(math.min(shortest * FullMapConfig.ScreenRatio, FullMapConfig.MaxSize)) - HEADER * 2
	chart.Size = UDim2.fromOffset(side, side)
	fullMap.Size = UDim2.fromOffset(side + 24, side + HEADER * 2)
	if fullMap.Visible then
		drawGrid()
	end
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
	local scale = chartScale()
	local orders = ReplicatedStorage:FindFirstChild("ShipOrders")
	local current = orders and orders:GetAttribute("MarkPosition")
	if typeof(current) == "Vector3" then
		local shown = Vector2.new(current.X, current.Z) * scale
		if (shown - offset).Magnitude <= MARK_TAP_RADIUS then
			request("ClearMark")
			return
		end
	end
	request("SetMark", Vector3.new(offset.X / scale, 0, offset.Y / scale))
end

local function build()
	local gui = Greybox.screen("MapHud", { DisplayOrder = 5 })

	minimap = Greybox.button("Minimap", "", function()
		setOpen(true)
	end, {
		Position = UDim2.fromOffset(8, 8),
		BackgroundTransparency = 1,
		AutoButtonColor = false,
	}, gui)
	local padding = minimap:FindFirstChildOfClass("UIPadding")
	if padding then
		padding:Destroy()
	end
	-- CanvasGroup: memotong isi menjadi lingkaran, termasuk objek yang diputar.
	local canvas = Instance.new("CanvasGroup")
	canvas.Name = "Canvas"
	canvas.Size = UDim2.fromScale(1, 1)
	canvas.BackgroundColor3 = SEA
	canvas.BackgroundTransparency = 0.15
	canvas.Interactable = false
	local round = Instance.new("UICorner")
	round.CornerRadius = UDim.new(0.5, 0)
	round.Parent = canvas
	local ring = Instance.new("UIStroke")
	ring.Color = Greybox.Colors.Panel
	ring.Thickness = 3
	ring.Parent = canvas
	canvas.Parent = minimap
	minimapView = MapView.new(canvas)

	fullMap = Greybox.frame("FullMap", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Visible = false,
		Active = true,
		ZIndex = 10,
	}, gui)
	Greybox.label("Title", Text.Map.Title, {
		Position = UDim2.fromOffset(12, 6),
		Size = UDim2.new(1, -130, 0, HEADER - 12),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, fullMap)
	Greybox.button("CloseButton", Text.Map.Close, function()
		setOpen(false)
	end, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -4, 0, -4),
		Size = UDim2.fromOffset(100, 44),
		ZIndex = 20,
	}, fullMap)
	Greybox.label("Legend", Text.Map.Legend, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 12, 1, -10),
		Size = UDim2.new(1, -24, 0, HEADER - 20),
	}, fullMap)
	chart = Greybox.frame("Chart", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, HEADER),
		BackgroundColor3 = SEA,
		ClipsDescendants = true,
	}, fullMap)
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

	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

local function onRender(dt: number)
	elapsed += dt
	if elapsed < MinimapConfig.UpdateInterval then
		return
	end
	elapsed = 0
	if fullMap.Visible then
		chartView:render(Vector3.zero, chartScale(), { MinIslandSize = FullMapConfig.MinIslandSize })
	end
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		local half = minimap.Size.X.Offset / 2
		minimapView:render(root.Position, half / MinimapConfig.RadiusStuds, {
			PinRadius = half - MinimapConfig.EdgePadding,
		})
	end
end

function MapController:Start()
	build()
	layout()
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
	end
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
