--!strict
-- Penggambar peta 2D dari ReplicatedStorage.MapMarkers; dipakai minimap & map penuh.
-- Utara (-Z dunia) selalu di atas, timur (+X) di kanan. Ukuran penanda dalam piksel kanvas.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local Icons = require(script.Parent.Icons)

local LIT_COLOR = Color3.fromHex("e0a21f")
local UNLIT_COLOR = Color3.fromHex("5a3a1a")
local TREASURE_COLOR = Color3.fromHex("a3201a")
local DUG_COLOR = Color3.fromHex("8f8272")
local SELF_COLOR = Color3.fromHex("fff3d6")
local CREW_COLOR = Color3.fromHex("ffd34d")
local OUTLINE_COLOR = Color3.fromHex("2b1a0d")
local ALLY_TINT = Color3.fromHex("9fd3e6") -- kapal sekutu: gambar kapal yang sama, kebiruan
local ALLY_TAG = "AllyShip"
local SHIP_SIZE = 26
local ALLY_SIZE = 20
local MARK_SIZE = 16
local TREASURE_SIZE = 22
local PLAYER_SIZE = 14
local FONT = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Heavy)

export type MapView = {
	render: (self: MapView, center: Vector3, scale: number, options: RenderOptions) -> (),
	_canvas: GuiObject,
	_markers: { [Instance]: GuiObject },
	_players: { [Player]: TextLabel },
	_allies: { [Instance]: ImageLabel },
	_ship: ImageLabel,
	_shipCFrame: CFrame?,
}

export type RenderOptions = {
	PinRadius: number?, -- tanda X & tanda kru di luar radius ini (piksel) ditempel di tepi sebagai penunjuk arah
	MinIslandSize: number?, -- piksel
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

local function outline(parent: Instance, name: string, color: Color3, thickness: number)
	local stroke = Instance.new("UIStroke")
	stroke.Name = name
	stroke.Color = color
	stroke.Thickness = thickness
	stroke.Parent = parent
end

local function symbol(
	name: string,
	text: string,
	size: number,
	color: Color3,
	zIndex: number,
	parent: Instance
): TextLabel
	local label = Instance.new("TextLabel")
	label.Text = text
	label.TextSize = size
	label.FontFace = FONT
	label.TextColor3 = color
	outline(label, "Outline", OUTLINE_COLOR, 1.5)
	centered(label, name, size, zIndex, parent)
	return label
end

local function shipIcon(name: string, size: number, tint: Color3, parent: Instance): ImageLabel
	local image = Instance.new("ImageLabel")
	image.Image = Icons.image("ShipArrow")
	image.ImageColor3 = tint
	image.ScaleType = Enum.ScaleType.Fit
	centered(image, name, size, 4, parent)
	return image
end

-- Sudut GUI (searah jarum jam dari atas) untuk arah hadap dunia.
local function headingOf(cframe: CFrame): number
	local look = cframe.LookVector
	return math.deg(math.atan2(look.X, -look.Z))
end

function MapView.new(canvas: GuiObject): MapView
	local ship = shipIcon("Ship", SHIP_SIZE, Color3.new(1, 1, 1), canvas)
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

local function createMarker(marker: Instance, canvas: GuiObject): GuiObject
	if marker:GetAttribute("Kind") == "Treasure" then
		return symbol("Treasure", "X", TREASURE_SIZE, TREASURE_COLOR, 5, canvas)
	elseif marker:GetAttribute("Kind") == "Mark" then
		-- Tujuan kapal (Captain's Wheel): lingkaran merah.
		local mark = Instance.new("Frame")
		centered(mark, "Mark", MARK_SIZE, 6, canvas)
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(0.5, 0)
		round.Parent = mark
		outline(mark, "Outline", TREASURE_COLOR, 3.5)
		return mark
	end
	local island = Instance.new("Frame")
	centered(island, "Island", 0, 2, canvas)
	island.BackgroundTransparency = 0
	island.BackgroundColor3 = marker:GetAttribute("Color") :: Color3
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.35, 0)
	corner.Parent = island
	outline(island, "BeaconRing", UNLIT_COLOR, 1)
	return island
end

local function styleMarker(marker: Instance, object: GuiObject, scale: number, minSize: number)
	if marker:GetAttribute("Kind") == "Mark" then
		return
	elseif object:IsA("TextLabel") then
		object.TextColor3 = if marker:GetAttribute("Dug") == true then DUG_COLOR else TREASURE_COLOR
		return
	end
	local size = marker:GetAttribute("Size") :: Vector3
	object.Size = UDim2.fromOffset(math.max(size.X * scale, minSize), math.max(size.Z * scale, minSize))
	object.Rotation = -math.deg(marker:GetAttribute("Yaw") :: number)
	local ring = object:FindFirstChild("BeaconRing") :: UIStroke
	local lit = marker:GetAttribute("Lit") == true
	ring.Color = if lit then LIT_COLOR else UNLIT_COLOR
	ring.Thickness = if lit then 3 else 1
end

-- `center` = titik dunia di tengah kanvas; `scale` = piksel per stud.
function MapView.render(self: MapView, center: Vector3, scale: number, options: RenderOptions)
	local function toCanvas(position: Vector3): Vector2
		return Vector2.new((position.X - center.X) * scale, (position.Z - center.Z) * scale)
	end
	local function place(object: GuiObject, point: Vector2)
		object.Position = UDim2.new(0.5, point.X, 0.5, point.Y)
	end

	-- Penanda yang sudah dihapus server (pulau terkunci lagi, isi pulau dibagi ulang).
	for marker, object in self._markers do
		if not marker.Parent then
			object:Destroy()
			self._markers[marker] = nil
		end
	end

	-- Pulau & tanda X.
	local folder = ReplicatedStorage:FindFirstChild("MapMarkers")
	if folder then
		for _, marker in folder:GetChildren() do
			local position = marker:GetAttribute("Position")
			if typeof(position) == "Vector3" then
				local object = self._markers[marker]
				if not object then
					object = createMarker(marker, self._canvas)
					self._markers[marker] = object
				end
				styleMarker(marker, object, scale, options.MinIslandSize or 0)
				local point = toCanvas(position)
				local pin = options.PinRadius
				if pin and marker:GetAttribute("Size") == nil and point.Magnitude > pin then
					object.Visible = marker:GetAttribute("Dug") ~= true
					point = point.Unit * pin
				else
					object.Visible = true
				end
				place(object, point)
			end
		end
	end

	-- Kapal kru: posisi terakhir dipertahankan saat kapal keluar dari jangkauan streaming.
	ShipSimulation.forEachShip(function(_, hull)
		self._shipCFrame = hull.CFrame
	end)
	if self._shipCFrame then
		self._ship.Visible = true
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
				object = shipIcon("Ally", ALLY_SIZE, ALLY_TINT, self._canvas)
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
				local color = if isSelf then SELF_COLOR else CREW_COLOR
				object = symbol("Player", "▲", PLAYER_SIZE, color, if isSelf then 7 else 6, self._canvas)
				self._players[player] = object
			end
			object.Visible = true
			object.Rotation = headingOf(root.CFrame)
			place(object, toCanvas(root.Position))
		elseif object then
			object.Visible = false
		end
	end
end

return MapView
