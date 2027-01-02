--!strict
-- Penggambar peta 2D dari ReplicatedStorage.MapMarkers; dipakai minimap & map penuh.
-- Utara (-Z dunia) selalu di atas, timur (+X) di kanan. Ukuran ikon dalam piksel kanvas (x options.IconScale), jadi tidak
-- ikut membesar saat peta di-zoom. Gambar pulau dari IslandChartsConfig; yang belum punya gambar = bentuk warna polos.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local Icons = require(script.Parent.Icons)
local Text = require(script.Parent.Parent.Text)

local ChartsConfig = Config.IslandCharts
local PlansConfig = Config.IslandPlans

local UNKNOWN_LAND = Color3.fromHex("b9a77c") -- pulau yang belum punya gambar
local FOG_COLOR = Color3.fromHex("c9d3cf") -- warna kabut penutup pulau yang belum didarati
local FOG_CORE = Color3.fromHex("dfe6e2")
local INK = Color3.fromHex("34220f")
local PAPER = Color3.fromHex("f0e1be")
local DUG_TINT = Color3.fromHex("a89c8a") -- harta yang sudah digali
local CREW_TINT = Color3.fromHex("e9bf62") -- teman satu kru
local ALLY_TINT = Color3.fromHex("b5cfd6") -- kapal sekutu: gambar kapal yang sama, kebiruan
local ALLY_TAG = "AllyShip"
local SHIP_SIZE = 46
local ALLY_SIZE = 36
local MARK_SIZE = 52
local TREASURE_SIZE = 30
local BEACON_SIZE = 40
local BEACON_RATIO = 0.55 -- ikon Beacon paling besar sebanyak ini dari lebar pulaunya, supaya pulau kecil tetap terlihat
local PLAYER_SIZE = 26
local NAME_SIZE = Vector2.new(190, 24)
local NAME_GAP = 4
local FONT = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Bold, Enum.FontStyle.Italic)

type Entry = { Object: GuiObject, Beacon: ImageLabel?, Name: TextLabel?, Fog: Frame? }

export type MapView = {
	render: (self: MapView, center: Vector3, scale: number, options: RenderOptions) -> (),
	_canvas: GuiObject,
	_markers: { [Instance]: Entry },
	_players: { [Player]: ImageLabel },
	_allies: { [Instance]: ImageLabel },
	_ship: ImageLabel,
	_shipCFrame: CFrame?,
}

export type RenderOptions = {
	PinRadius: number?, -- tanda X & tanda kru di luar radius ini (piksel) ditempel di tepi sebagai penunjuk arah
	MinIslandSize: number?, -- piksel
	IconScale: number?,
	PlayerScale: number?, -- pengali tambahan untuk panah pemain
	ShowNames: boolean?, -- nama pulau di bawah gambarnya
}

local MapView = {}
MapView.__index = MapView

local function centered(object: GuiObject, name: string, size: number, zIndex: number, parent: Instance)
	object.Name = name
	object.AnchorPoint = Vector2.new(0.5, 0.5)
	object.Size = UDim2.fromOffset(size, size)
	object.BackgroundTransparency = 1
	object.BorderSizePixel = 0
	object.ZIndex = zIndex
	object.Parent = parent
end

local function newIcon(name: string, image: string, size: number, zIndex: number, parent: Instance): ImageLabel
	local label = Instance.new("ImageLabel")
	label.Image = Icons.image(image)
	label.ScaleType = Enum.ScaleType.Fit
	centered(label, name, size, zIndex, parent)
	return label
end

local function resize(object: GuiObject, size: number)
	object.Size = UDim2.fromOffset(size, size)
end

-- Sudut GUI (searah jarum jam dari atas) untuk arah hadap dunia.
local function headingOf(cframe: CFrame): number
	local look = cframe.LookVector
	return math.deg(math.atan2(look.X, -look.Z))
end

function MapView.new(canvas: GuiObject): MapView
	local ship = newIcon("Ship", "ChartShip", SHIP_SIZE, 5, canvas)
	ship.Visible = false

	return setmetatable({
		_canvas = canvas,
		_markers = {},
		_players = {},
		_allies = {},
		_ship = ship,
		_shipCFrame = nil,
	}, MapView) :: any
end

-- Gambar pulau ini sekarang; nil bila belum dibuat.
local function chartOf(marker: Instance): any?
	local id = marker:GetAttribute("PrefabId")
	if type(id) ~= "string" then
		return nil
	end
	local rebuilt = if marker:GetAttribute("Rebuilt") == true
		then ChartsConfig.Images[id .. ChartsConfig.RebuiltSuffix]
		else nil
	return rebuilt or ChartsConfig.Images[id]
end

-- Lebar daratan dalam stud, atau nil bila penanda ini bukan daratan.
function MapView.landSpan(marker: Instance): number?
	local chart = chartOf(marker)
	if chart then
		return chart.Span * ChartsConfig.LandRatio
	end
	local size = marker:GetAttribute("Size")
	return if typeof(size) == "Vector3" then math.max(size.X, size.Z) else nil
end

local function createName(marker: Instance, canvas: GuiObject): TextLabel?
	local text = if marker:GetAttribute("Kind") == "Fortress"
		then Text.Map.Fort
		else PlansConfig.Names[marker:GetAttribute("PrefabId")]
	if not text then
		return nil
	end
	local label = Instance.new("TextLabel")
	label.Text = text
	label.TextSize = 17
	label.FontFace = FONT
	label.TextColor3 = INK
	local stroke = Instance.new("UIStroke")
	stroke.Color = PAPER
	stroke.Thickness = 2
	stroke.Transparency = 0.15
	stroke.Parent = label
	centered(label, "IslandName", 0, 4, canvas)
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Size = UDim2.fromOffset(NAME_SIZE.X, NAME_SIZE.Y)
	return label
end

local function createFog(canvas: GuiObject): Frame
	local fog = Instance.new("Frame")
	centered(fog, "IslandFog", 0, 3, canvas)
	-- Tiga gumpalan kabut lembut bertumpuk agar terlihat seperti efek awan kabut di atas peta.
	local puffs = {
		{ Pos = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.15, 1.15), Color = FOG_COLOR, Trans = 0.22 },
		{ Pos = UDim2.fromScale(0.36, 0.44), Size = UDim2.fromScale(0.78, 0.72), Color = FOG_CORE, Trans = 0.16 },
		{ Pos = UDim2.fromScale(0.64, 0.56), Size = UDim2.fromScale(0.74, 0.7), Color = FOG_CORE, Trans = 0.18 },
	}
	for index, puff in puffs do
		local layer = Instance.new("Frame")
		layer.Name = `Puff{index}`
		layer.AnchorPoint = Vector2.new(0.5, 0.5)
		layer.Position = puff.Pos
		layer.Size = puff.Size
		layer.BackgroundColor3 = puff.Color
		layer.BackgroundTransparency = puff.Trans
		layer.BorderSizePixel = 0
		layer.ZIndex = 3
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = layer
		layer.Parent = fog
	end
	return fog
end

local function createMarker(marker: Instance, canvas: GuiObject): Entry
	local kind = marker:GetAttribute("Kind")
	if kind == "Treasure" then
		return { Object = newIcon("Treasure", "ChartTreasure", TREASURE_SIZE, 6, canvas) }
	elseif kind == "Mark" then
		return { Object = newIcon("Mark", "ChartMark", MARK_SIZE, 7, canvas) }
	end
	local island = Instance.new("ImageLabel")
	centered(island, "Island", 0, 2, canvas)
	if not chartOf(marker) then
		island.BackgroundTransparency = 0
		island.BackgroundColor3 = UNKNOWN_LAND
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.35, 0)
		corner.Parent = island
		local stroke = Instance.new("UIStroke")
		stroke.Color = INK
		stroke.Thickness = 1.5
		stroke.Parent = island
	end
	return {
		Object = island,
		Beacon = if marker:GetAttribute("Lit") ~= nil
			then newIcon("Beacon", "ChartBeacon", BEACON_SIZE, 3, canvas)
			else nil,
		Name = createName(marker, canvas),
		Fog = if kind == "Island" then createFog(canvas) else nil,
	}
end

-- Letak Beacon dari pusat pulau (stud, sudah ikut arah hadap pulau).
local function beaconOffset(marker: Instance): Vector3
	local plan = PlansConfig.Plans[marker:GetAttribute("PrefabId")]
	local place = plan and plan.Places.Beacon
	return if place then CFrame.Angles(0, marker:GetAttribute("Yaw") :: number, 0) * place.Position else Vector3.zero
end

local function styleIsland(marker: Instance, island: ImageLabel, scale: number, minSize: number)
	local chart = chartOf(marker)
	island.Rotation = -math.deg(marker:GetAttribute("Yaw") :: number)
	if chart then
		island.Image = chart.Image
		resize(island, math.max(chart.Span * scale, minSize))
	else
		local size = marker:GetAttribute("Size") :: Vector3
		island.Size = UDim2.fromOffset(math.max(size.X * scale, minSize), math.max(size.Z * scale, minSize))
	end
end

local function destroyEntry(entry: Entry)
	for _, object in entry :: any do
		object:Destroy()
	end
end

-- `center` = titik dunia di tengah kanvas; `scale` = piksel per stud.
function MapView.render(self: MapView, center: Vector3, scale: number, options: RenderOptions)
	local function toCanvas(position: Vector3): Vector2
		return Vector2.new((position.X - center.X) * scale, (position.Z - center.Z) * scale)
	end
	local function place(object: GuiObject, point: Vector2)
		object.Position = UDim2.new(0.5, point.X, 0.5, point.Y)
	end

	local iconScale = options.IconScale or 1

	-- Penanda yang sudah dihapus server (pulau terkunci lagi, isi pulau dibagi ulang).
	for marker, entry in self._markers do
		if not marker.Parent then
			destroyEntry(entry)
			self._markers[marker] = nil
		end
	end

	-- Pulau, harta, & tanda kru.
	local folder = ReplicatedStorage:FindFirstChild("MapMarkers")
	for _, marker in if folder then folder:GetChildren() else {} do
		local position = marker:GetAttribute("Position")
		if typeof(position) ~= "Vector3" then
			continue
		end
		local entry = self._markers[marker]
		if not entry then
			entry = createMarker(marker, self._canvas)
			self._markers[marker] = entry
		end
		local object = entry.Object
		local point = toCanvas(position)
		local span = MapView.landSpan(marker)
		if span then
			local discovered = marker:GetAttribute("Kind") == "Fortress" or marker:GetAttribute("Discovered") == true
			local width = math.max(span * scale, options.MinIslandSize or 0)
			object.Visible = discovered
			if discovered then
				styleIsland(marker, object :: ImageLabel, scale, options.MinIslandSize or 0)
			end
			local fog = entry.Fog
			if fog then
				fog.Visible = not discovered
				if not discovered then
					resize(fog, math.max(width * 1.15, (options.MinIslandSize or 20) * 1.25))
					place(fog, point)
				end
			end
			local beacon = entry.Beacon
			if beacon then
				beacon.Visible = discovered
				if discovered then
					beacon.Image =
						Icons.image(if marker:GetAttribute("Lit") == true then "ChartBeaconLit" else "ChartBeacon")
					resize(beacon, math.min(BEACON_SIZE * iconScale, width * BEACON_RATIO))
					-- Pulau yang diperbesar ke MinIslandSize: letak Beacon ikut diperbesar.
					place(
						beacon,
						point + (toCanvas(position + beaconOffset(marker)) - point) * (width / (span * scale))
					)
				end
			end
			local name = entry.Name
			if name then
				name.Visible = discovered and options.ShowNames == true
				if name.Visible then
					place(name, point + Vector2.new(0, span * scale / 2 + NAME_GAP))
				end
			end
		else
			local isMark = marker:GetAttribute("Kind") == "Mark"
			resize(object, (if isMark then MARK_SIZE else TREASURE_SIZE) * iconScale)
			local dug = marker:GetAttribute("Dug") == true
			if dug then
				(object :: ImageLabel).ImageColor3 = DUG_TINT
			end
			local pin = options.PinRadius
			local isFar = pin ~= nil and point.Magnitude > pin
			object.Visible = not (isFar and dug)
			if isFar and pin then
				point = point.Unit * pin
			end
		end
		place(object, point)
	end

	-- Kapal kru: posisi terakhir dipertahankan saat kapal keluar dari jangkauan streaming.
	ShipSimulation.forEachShip(function(_, hull)
		self._shipCFrame = hull.CFrame
	end)
	if self._shipCFrame then
		self._ship.Visible = true
		resize(self._ship, SHIP_SIZE * iconScale)
		self._ship.Rotation = headingOf(self._shipCFrame)
		place(self._ship, toCanvas(self._shipCFrame.Position))
	end

	-- Kapal sekutu.
	for model, object in self._allies do
		if not model.Parent or not model:HasTag(ALLY_TAG) then
			object:Destroy()
			self._allies[model] = nil
		end
	end
	for _, model in CollectionService:GetTagged(ALLY_TAG) do
		local hull = if model:IsA("Model") then model.PrimaryPart else nil
		if hull and model.Parent then
			local object = self._allies[model]
			if not object then
				object = newIcon("Ally", "ChartShip", ALLY_SIZE * iconScale, 4, self._canvas)
				object.ImageColor3 = ALLY_TINT
				self._allies[model] = object
			end
			object.Rotation = headingOf(hull.CFrame)
			place(object, toCanvas(hull.Position))
		end
	end

	-- Pemain.
	for player, object in self._players do
		if not player.Parent then
			object:Destroy()
			self._players[player] = nil
		end
	end
	for _, player in Players:GetPlayers() do
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		local object = self._players[player]
		if root and root:IsA("BasePart") then
			if not object then
				local isSelf = player == Players.LocalPlayer
				object = newIcon("Player", "ChartPlayer", PLAYER_SIZE, if isSelf then 9 else 8, self._canvas)
				if not isSelf then
					object.ImageColor3 = CREW_TINT
				end
				self._players[player] = object
			end
			object.Visible = true
			resize(object, PLAYER_SIZE * iconScale * (options.PlayerScale or 1))
			object.Rotation = headingOf(root.CFrame)
			place(object, toCanvas(root.Position))
		elseif object then
			object.Visible = false
		end
	end
end

return MapView
