--!strict
-- Penggambar peta 2D dari ReplicatedStorage.MapMarkers; dipakai minimap & map penuh.
-- Utara (-Z dunia) selalu di atas, timur (+X) di kanan. GREYBOX (Design Backlog GM-11).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)

local LIT_COLOR = Color3.fromRGB(255, 190, 70)
local TREASURE_COLOR = Color3.fromRGB(230, 60, 50)
local DUG_COLOR = Color3.fromRGB(150, 140, 130)
local SELF_COLOR = Color3.new(1, 1, 1)
local CREW_COLOR = Color3.fromRGB(120, 220, 255)
local MARK_COLOR = Color3.fromRGB(110, 240, 190)
local ALLY_COLOR = Color3.fromRGB(80, 170, 200)
local ALLY_TAG = "AllyShip"
local SHIP_COLOR = Color3.fromRGB(190, 130, 80)

export type MapView = {
	render: (self: MapView, center: Vector3, scale: number, options: RenderOptions) -> (),
	_canvas: GuiObject,
	_markers: { [Instance]: GuiObject },
	_players: { [Player]: TextLabel },
	_allies: { [Instance]: Frame },
	_ship: Frame,
	_shipCFrame: CFrame?,
}

export type RenderOptions = {
	PinRadius: number?, -- tanda X & tanda kru di luar radius ini (piksel) ditempel di tepi sebagai penunjuk arah
	MinIslandSize: number?, -- piksel
}

local MapView = {}
MapView.__index = MapView

local function symbol(
	name: string,
	text: string,
	size: number,
	color: Color3,
	zIndex: number,
	parent: Instance
): TextLabel
	return Greybox.label(name, text, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(size, size),
		Font = Enum.Font.GothamBlack,
		TextColor3 = color,
		TextStrokeTransparency = 0.3,
		ZIndex = zIndex,
	}, parent)
end

-- Sudut GUI (searah jarum jam dari atas) untuk arah hadap dunia.
local function headingOf(cframe: CFrame): number
	local look = cframe.LookVector
	return math.deg(math.atan2(look.X, -look.Z))
end

function MapView.new(canvas: GuiObject): MapView
	local ship = Greybox.frame("Ship", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(8, 16),
		BackgroundColor3 = SHIP_COLOR,
		ZIndex = 4,
		Visible = false,
	}, canvas)
	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.new(1, 1, 1)
	stroke.Parent = ship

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
		return symbol("Treasure", "X", 24, TREASURE_COLOR, 5, canvas)
	elseif marker:GetAttribute("Kind") == "Mark" then
		return symbol("Mark", "◎", 28, MARK_COLOR, 6, canvas) -- tujuan kapal (Captain's Wheel)
	end
	local island = Greybox.frame("Island", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = marker:GetAttribute("Color"),
		ZIndex = 2,
	}, canvas)
	local stroke = Instance.new("UIStroke")
	stroke.Name = "BeaconRing"
	stroke.Parent = island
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
	ring.Color = if lit then LIT_COLOR else Color3.fromRGB(60, 60, 60)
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
				if pin and object:IsA("TextLabel") and point.Magnitude > pin then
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
				object = Greybox.frame("Ally", {
					AnchorPoint = Vector2.new(0.5, 0.5),
					Size = UDim2.fromOffset(7, 13),
					BackgroundColor3 = ALLY_COLOR,
					ZIndex = 4,
				}, self._canvas)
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
				object = symbol("Player", "▲", 16, color, if isSelf then 7 else 6, self._canvas)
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
