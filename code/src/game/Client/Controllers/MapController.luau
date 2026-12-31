--!strict
-- Minimap (kanan atas): zoom dekat otomatis saat pemain di pulau & tidak di kapal (Config.GameHud.Minimap.Land).
-- Sea Chart layar penuh (tombol M / ketuk minimap): seret = geser, roda / cubit / + - = zoom, dari
-- seluruh peta sampai satu pulau memenuhi layar. Ketuk = pasang tanda kru; ketuk tandanya lagi = hapus (ShipOrderService).
-- Kontrak UI: ScreenGui "MapHud" > ImageButton "Minimap" > CanvasGroup "Canvas"; ScreenGui "SeaChart" (sampai tepi layar)
--   > Frame "Chart" (diisi di sini); ScreenGui "SeaChartHud" > "CloseButton", Frame "Zoom" ("ZoomIn", "ZoomOut",
--   "FindShip"), Frame "Legend" ("Toggle", Frame "Body"), Frame "Mark" (Frame "MarkCard" ("Title", "Detail"), "SailButton",
--   "RemoveMark"), ImageLabel "Crosshair" (gamepad).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local ActionClient = require(script.Parent.Parent.ActionClient)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local ShipAboard = require(script.Parent.Parent.ShipAboard)
local Text = require(script.Parent.Parent.Text)
local ChartCamera = require(script.Parent.Parent.Ui.ChartCamera)
local ChartGrid = require(script.Parent.Parent.Ui.ChartGrid)
local ChartInput = require(script.Parent.Parent.Ui.ChartInput)
local Hud = require(script.Parent.Parent.Ui.Hud)
local MapView = require(script.Parent.Parent.Ui.MapView)
local Cursor = require(script.Parent.Parent.Ui.Cursor)

local HudConfig = Config.GameHud
local MinimapConfig = HudConfig.Minimap
local FullMapConfig = HudConfig.FullMap

local MapController = {}

local request = ActionClient.new("ShipOrder")

local minimap: any
local minimapView: MapView.MapView
local screen: ScreenGui -- laut & pulau, sampai tepi layar
local controls: any -- tombol & kartu, di dalam area aman
local chart: GuiObject
local chartView: MapView.MapView
local grid: ChartGrid.ChartGrid
local input: ChartInput.ChartInput
local camera = ChartCamera.new()
local elapsed = 0
local minimapRadius = MinimapConfig.RadiusStuds -- stud, bergerak halus ke targetRadius
local targetRadius = MinimapConfig.RadiusStuds
local currentLand: Instance? = nil -- penanda pulau tempat pemain berada
local isOpen = false

local function hexRadius(): number
	return (Workspace:GetAttribute("HexRadius") or Config.World.Map.HexRadius) :: number
end

local function layerCount(): number
	return (Workspace:GetAttribute("MapLayerCount") or 1) :: number
end

local function shipOrders(): Instance?
	return ReplicatedStorage:FindFirstChild("ShipOrders")
end

local function drawGrid()
	grid:draw(layerCount(), hexRadius(), WorldProgress.unlockedLayer())
end

local function shortSide(): number
	return math.min(chart.AbsoluteSize.X, chart.AbsoluteSize.Y)
end

-- Zoom terdekat di titik ini: satu pulau memenuhi layar, atau satu grid bila di laut kosong.
local function scaleLimit(point: Vector2): number
	local limit = shortSide() * FullMapConfig.HexFill / (hexRadius() * 2)
	local nearest = math.huge
	local folder = ReplicatedStorage:FindFirstChild("MapMarkers")
	for _, marker in if folder then folder:GetChildren() else {} do
		local span = MapView.landSpan(marker)
		local position = marker:GetAttribute("Position")
		if span and typeof(position) == "Vector3" then
			local distance = (Vector2.new(position.X, position.Z) - point).Magnitude
			if distance < nearest and distance <= span * FullMapConfig.FocusReach then
				nearest = distance
				limit = math.max(limit, shortSide() * FullMapConfig.IslandFill / span)
			end
		end
	end
	return limit
end

local function zoom(factor: number, offset: Vector2)
	camera:zoom(factor, offset, scaleLimit(camera:toWorld(offset)))
end

-- Kartu tanda di pojok kanan bawah dan tombolnya.
local function renderMark()
	local orders = shipOrders()
	local position = orders and orders:GetAttribute("MarkPosition")
	local marked = typeof(position) == "Vector3"
	local holder = controls.Mark
	local card = holder.MarkCard
	holder.SailButton.Visible = marked
	holder.RemoveMark.Visible = marked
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
		holder.SailButton,
		if orders:GetAttribute("Order") == "Sail" then Text.Map.StopSailing else Text.Map.Sail
	)
end

local function fitCamera()
	camera:setBounds(chart.AbsoluteSize, HexGrid.mapExtent(layerCount(), hexRadius()))
end

local function setLegend(open: boolean)
	controls.Legend.Body.Visible = open
	Hud.setText(controls.Legend.Toggle, if open then Text.Map.HideLegend else Text.Map.ShowLegend)
end

local function renderChart()
	fitCamera()
	grid:place(camera.Center, camera.Scale)
	chartView:render(Vector3.new(camera.Center.X, 0, camera.Center.Y), camera.Scale, {
		MinIslandSize = FullMapConfig.MinIslandSize,
		ShowNames = hexRadius() * 2 * camera.Scale >= FullMapConfig.NameHexSize,
	})
end

local function setOpen(open: boolean)
	if open == isOpen then
		return
	end
	isOpen = open
	screen.Enabled = open
	controls.Enabled = open
	input.setEnabled(open)
	Cursor.hold("Map", open)
	if open then
		drawGrid()
		fitCamera()
		camera:reset()
		setLegend(not Hud.isCompact())
		renderChart()
		renderMark()
	end
end

local function onChartTap(offset: Vector2)
	local point = camera:toWorld(offset)
	local orders = shipOrders()
	local current = orders and orders:GetAttribute("MarkPosition")
	if typeof(current) == "Vector3" then
		local away = (Vector2.new(current.X, current.Z) - point).Magnitude * camera.Scale
		if away <= FullMapConfig.MarkTapRadius then
			request("ClearMark")
			return
		end
	end
	request("SetMark", Vector3.new(point.X, 0, point.Y))
end

local function onSail()
	local orders = shipOrders()
	if not orders or orders:GetAttribute("MarkPosition") == nil then
		return
	end
	if request(if orders:GetAttribute("Order") == "Sail" then "TakeOver" else "Sail") then
		setOpen(false)
	end
end

-- Kapal kru; bila sedang tidak ada di klien, pemain sendiri.
local function findShip()
	local position: Vector3? = nil
	ShipSimulation.forEachShip(function(_, hull)
		position = hull.Position
	end)
	local character = Players.LocalPlayer.Character
	local target = position or (character and character:GetPivot().Position)
	if target then
		camera:glideTo(Vector2.new(target.X, target.Z), shortSide() * FullMapConfig.HexFill / (hexRadius() * 2))
	end
end

local function bindHud()
	minimap = Hud.find(Hud.screen("MapHud"), "Minimap")
	minimapView = MapView.new(Hud.find(minimap, "Canvas"))
	screen = Hud.screen("SeaChart")
	controls = Hud.screen("SeaChartHud")
	chart = Hud.find(screen, "Chart")
	grid = ChartGrid.new(chart)
	chartView = MapView.new(chart)

	local area = Instance.new("TextButton")
	area.Name = "TouchArea"
	area.Text = ""
	area.AutoButtonColor = false
	area.BackgroundTransparency = 1
	area.Selectable = false
	area.Size = UDim2.fromScale(1, 1)
	area.ZIndex = 20
	area.Parent = chart
	input = ChartInput.new(area, {
		Zoom = zoom,
		Pan = function(pixels)
			camera:pan(pixels)
		end,
		Tap = onChartTap,
		Close = function()
			setOpen(false)
		end,
		Sail = onSail,
	})

	Hud.onClick(minimap, function()
		setOpen(true)
	end)
	Hud.onClick(Hud.find(controls, "CloseButton"), function()
		setOpen(false)
	end)
	Hud.onClick(Hud.find(controls, "Zoom.ZoomIn"), function()
		zoom(FullMapConfig.ButtonStep, Vector2.zero)
	end)
	Hud.onClick(Hud.find(controls, "Zoom.ZoomOut"), function()
		zoom(1 / FullMapConfig.ButtonStep, Vector2.zero)
	end)
	Hud.onClick(Hud.find(controls, "Zoom.FindShip"), findShip)
	Hud.onClick(Hud.find(controls, "Legend.Toggle"), function()
		setLegend(not controls.Legend.Body.Visible)
	end)
	Hud.onClick(Hud.find(controls, "Mark.SailButton"), onSail)
	Hud.onClick(Hud.find(controls, "Mark.RemoveMark"), function()
		request("ClearMark")
	end)
	Hud.find(controls, "Crosshair")
end

local function isOnLand(marker: Instance, position: Vector3, margin: number): boolean
	local span = MapView.landSpan(marker)
	local center, size = marker:GetAttribute("Position"), marker:GetAttribute("Size")
	if not span or typeof(center) ~= "Vector3" or typeof(size) ~= "Vector3" then
		return false
	end
	-- `Size` = alas saja (Fortress: jauh lebih kecil dari pantainya), jadi diperbesar ke lebar daratan di gambar.
	local half = size / 2 * math.max(1, span / math.max(size.X, size.Z))
	local yaw = (marker:GetAttribute("Yaw") or 0) :: number
	local point = (CFrame.new(center) * CFrame.Angles(0, yaw, 0)):PointToObjectSpace(position)
	return math.abs(point.X) <= half.X + margin and math.abs(point.Z) <= half.Z + margin
end

-- Penanda pulau yang dipijak; nil bila di laut atau di atas kapal.
local function findLand(position: Vector3): Instance?
	local found: Instance? = nil
	if currentLand and currentLand.Parent and isOnLand(currentLand, position, MinimapConfig.Land.LeaveMargin) then
		found = currentLand
	else
		local folder = ReplicatedStorage:FindFirstChild("MapMarkers")
		for _, marker in if folder then folder:GetChildren() else {} do
			if isOnLand(marker, position, MinimapConfig.Land.EnterMargin) then
				found = marker
				break
			end
		end
	end
	return if found and not ShipAboard.find() then found else nil
end

local function minimapRadiusAt(position: Vector3): number
	currentLand = findLand(position)
	local span = currentLand and MapView.landSpan(currentLand)
	local land = MinimapConfig.Land
	return if span then math.clamp(span * land.SpanRatio, land.MinRadius, land.MaxRadius) else MinimapConfig.RadiusStuds
end

local function onRender(dt: number)
	if isOpen then
		input.step(dt)
		camera:step(dt)
		renderChart()
	end
	elapsed += dt
	local isZooming = not isOpen and minimapRadius ~= targetRadius
	if isZooming then
		minimapRadius += (targetRadius - minimapRadius) * (1 - math.exp(-MinimapConfig.Land.Smoothing * dt))
		if math.abs(targetRadius - minimapRadius) < 0.5 then
			minimapRadius = targetRadius
		end
	end
	local isDue = elapsed >= MinimapConfig.UpdateInterval
	if not isDue and not isZooming then
		return
	end
	if isDue then
		elapsed = 0
	end
	if isOpen then
		renderMark()
		controls.Crosshair.Visible = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
		return -- minimap tertutup peta
	end
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		if isDue then
			targetRadius = minimapRadiusAt(root.Position)
		end
		local half = minimap.Canvas.Size.X.Offset / 2
		minimapView:render(root.Position, half / minimapRadius, {
			PinRadius = half - MinimapConfig.EdgePadding,
			IconScale = MinimapConfig.IconScale,
			PlayerScale = if currentLand then MinimapConfig.Land.PlayerScale else 1,
		})
	end
end

function MapController:Start()
	bindHud()
	for _, attribute in { "UnlockedLayer", "MapLayerCount" } do
		Workspace:GetAttributeChangedSignal(attribute):Connect(function()
			if isOpen then
				drawGrid()
			end
		end)
	end
	GameInput.onPressed("ToggleMap", function()
		setOpen(not isOpen)
	end)
	Activity.Changed:Connect(function()
		if not Activity.allowsInput("ToggleMap") then
			setOpen(false)
		end
	end)
	RunService.RenderStepped:Connect(onRender)
end

return MapController
