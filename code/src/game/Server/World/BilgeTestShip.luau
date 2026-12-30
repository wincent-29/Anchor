--!strict
-- Greybox kapal UJI: lambung ukuran Brigantine (54 x 20) dengan bilge yang lantainya di bawah garis air.
-- Hanya untuk menilai air, renang, kamera, dan momentum di dalam lambung (panel DEV > SHIP > Bilge Test Ship).
-- Tanpa meriam, barrel stok, dan lubang. Hapus begitu bentuk kapal kedua diputuskan.
-- Satuan stud relatif Part "Hull"; haluan = -Z, garis air = -FloatOffset (-1,8).

local CollectionService = game:GetService("CollectionService")

local BilgeTestShip = {}

BilgeTestShip.ShipId = "BilgeTestShip"

local DECK = 4 -- muka geladak
local PLANK = 0.8 -- tebal geladak & dinding
local FLOOR = -5.5 -- muka lantai bilge
local KEEL = -6.6
local RAIL = DECK + 3
local BOW, STERN = -30, 24
local HALF_WIDTH = 10
local HOLD = { X = 7, Front = -16, Back = 13 } -- dinding dalam bilge
local HATCH = { X = 3, Front = 2.5, Back = 12 } -- lubang tangga di geladak; anak tangga turun ke arah haluan
local LADDER_Z = -8
local GLOOM_Y = -0.6 -- penutup gelap di atas puncak ombak yang menembus lambung

local WOOD = Color3.fromRGB(124, 84, 52)
local DARK_WOOD = Color3.fromRGB(88, 60, 40)
local DECK_WOOD = Color3.fromRGB(158, 116, 76)
local CANVAS = Color3.fromRGB(226, 216, 190)
local GLOOM = Color3.fromRGB(14, 11, 9)
local LANTERN = Color3.fromRGB(255, 190, 110)

local NODES = { BOW, -28, -25, -21, -16, -10, -4, HATCH.Front, HATCH.Back, 18, STERN }

local function half(z: number): number -- setengah lebar lambung
	if z < -5 then
		return math.max(HALF_WIDTH * math.sin((z - BOW) / 25 * math.pi / 2) ^ 0.62, 0.4)
	end
	return HALF_WIDTH - 2.3 * ((z + 5) / 29) ^ 2.2
end

local function block(name: string, size: Vector3, cframe: CFrame, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = Enum.Material.WoodPlanks
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CanTouch = false
	part.Massless = true
	part.Parent = parent
	return part
end

-- Balok dari titik sudut `low` ke `high`.
local function span(name: string, low: Vector3, high: Vector3, color: Color3, parent: Instance): Part
	return block(name, high - low, CFrame.new((low + high) / 2), color, parent)
end

local function marker(name: string, low: Vector3, high: Vector3, parent: Instance): Part
	local part = span(name, low, high, GLOOM, parent)
	part.CanCollide = false
	part.CanQuery = false
	part.CastShadow = false
	return part
end

local function attachment(name: string, position: Vector3, parent: BasePart)
	local point = Instance.new("Attachment")
	point.Name = name
	point.Position = parent.CFrame:PointToObjectSpace(position)
	point.Parent = parent
end

local function buildShell(parent: Instance)
	for index = 1, #NODES - 1 do
		local a, b = NODES[index], NODES[index + 1]
		local wide = (half(a) + half(b)) / 2
		span("Bottom", Vector3.new(-wide, KEEL, a), Vector3.new(wide, FLOOR, b), DARK_WOOD, parent)
		for _, side in { -1, 1 } do
			local middle = (KEEL + RAIL) / 2
			local from = Vector3.new(side * half(a), middle, a)
			local to = Vector3.new(side * half(b), middle, b)
			local size = Vector3.new(PLANK, RAIL - KEEL, (to - from).Magnitude + 0.4)
			block("Side", size, CFrame.lookAt((from + to) / 2, to), WOOD, parent)
			-- Geladak; di ruas lubang tangga hanya kedua sisinya.
			local inner = if a == HATCH.Front then HATCH.X else 0
			span(
				"DeckPlank",
				Vector3.new(if side < 0 then -wide else inner, DECK - PLANK, a),
				Vector3.new(if side < 0 then -inner else wide, DECK, b),
				DECK_WOOD,
				parent
			)
		end
	end
	local back = half(STERN)
	span("Transom", Vector3.new(-back, KEEL, STERN), Vector3.new(back, RAIL, STERN + PLANK), WOOD, parent)
end

local function buildHold(ship: Model, parent: Instance)
	local ceiling = DECK - PLANK
	for _, side in { -1, 1 } do
		local x = side * (HOLD.X + PLANK / 2)
		local low = Vector3.new(x - PLANK / 2, FLOOR, HOLD.Front)
		span("HoldWall", low, Vector3.new(x + PLANK / 2, ceiling, HOLD.Back), DARK_WOOD, parent)
	end
	for _, z in { HOLD.Front - PLANK, HOLD.Back } do
		local low = Vector3.new(-HOLD.X - PLANK, FLOOR, z)
		span("HoldBulkhead", low, Vector3.new(HOLD.X + PLANK, ceiling, z + PLANK), DARK_WOOD, parent)
	end

	-- Tangga: tinggi anak tangga ±1 stud, puncaknya di sisi buritan lubang.
	local steps = 9
	local rise, run = (DECK - FLOOR) / (steps + 1), (HATCH.Back - HATCH.Front) / steps
	for index = 1, steps do
		local z = HATCH.Front + (index - 1) * run
		local low = Vector3.new(-HATCH.X + 0.2, FLOOR, z)
		span("Step", low, Vector3.new(HATCH.X - 0.2, FLOOR + rise * index, z + run), DECK_WOOD, parent)
	end
	span(
		"StepBack",
		Vector3.new(-HATCH.X, FLOOR, HATCH.Back),
		Vector3.new(HATCH.X, ceiling, HOLD.Back),
		DARK_WOOD,
		parent
	)

	for _, spot in { Vector3.new(0, 1, HOLD.Front + 0.3), Vector3.new(5, 1, HOLD.Back - 0.3) } do
		local lantern = block("Lantern", Vector3.new(0.6, 0.9, 0.6), CFrame.new(spot), LANTERN, parent)
		lantern.Material = Enum.Material.Neon
		local light = Instance.new("PointLight")
		light.Color = LANTERN
		light.Range = 22
		light.Brightness = 1.6
		light.Parent = lantern
	end
	for _, spot in { Vector3.new(5.2, 0, -13.5), Vector3.new(5.2, 0, -10), Vector3.new(-5.2, 0, -14) } do
		local cframe = CFrame.new(spot.X, FLOOR + 1.6, spot.Z) * CFrame.Angles(0, 0, math.pi / 2)
		block("Barrel", Vector3.new(3.2, 2.6, 2.6), cframe, WOOD, parent).Shape = Enum.PartType.Cylinder
	end

	local hold = marker("Hold", Vector3.new(-HOLD.X, FLOOR, HOLD.Front), Vector3.new(HOLD.X, ceiling, HOLD.Back), ship)
	hold.Transparency = 1
	CollectionService:AddTag(hold, "ShipHold")
	local gloom = marker(
		"HoldGloom",
		Vector3.new(-HOLD.X, GLOOM_Y, HOLD.Front),
		Vector3.new(HOLD.X, GLOOM_Y + 0.1, HOLD.Back),
		ship
	)
	gloom.Material = Enum.Material.SmoothPlastic
	CollectionService:AddTag(gloom, "HoldGloom")
end

local function buildRig(parent: Instance)
	for index, z in { -18, -5 } do
		local height = 34 + index * 2
		local mast = block(
			"Mast",
			Vector3.new(height, 1.5, 1.5),
			CFrame.new(0, DECK + height / 2, z) * CFrame.Angles(0, 0, math.pi / 2),
			DARK_WOOD,
			parent
		)
		mast.Shape = Enum.PartType.Cylinder
		local sail = block("Sail", Vector3.new(22, 16, 0.3), CFrame.new(0, DECK + 21, z - 1.2), CANVAS, parent)
		sail.Material = Enum.Material.Fabric
		sail.CanCollide = false
	end
end

function BilgeTestShip.build(): Model
	local ship = Instance.new("Model")
	ship.Name = BilgeTestShip.ShipId
	ship:SetAttribute("ShipId", BilgeTestShip.ShipId)

	local hull = marker("Hull", Vector3.new(-9.5, -2.5, -22), Vector3.new(9.5, 2.5, 22), ship)
	hull.Transparency = 1
	hull.Massless = false
	ship.PrimaryPart = hull
	attachment("BowProbe", Vector3.new(0, 0, BOW), hull)
	attachment("PushPort", Vector3.new(-10.5, 3, 0), hull)
	attachment("PushStarboard", Vector3.new(10.5, 3, 0), hull)

	local body = Instance.new("Model")
	body.Name = "Greybox"
	body.Parent = ship
	buildShell(body)
	buildHold(ship, body)
	buildRig(body)

	local deck = marker("Deck", Vector3.new(-8, DECK - 0.5, -14), Vector3.new(8, DECK - 0.1, 0), ship)
	deck.Transparency = 1
	for index, spot in { Vector2.new(-4, -1), Vector2.new(4, -1), Vector2.new(-4, -10), Vector2.new(4, -10) } do
		attachment(`DeckSpawn{index}`, Vector3.new(spot.X, DECK + 3, spot.Y), deck)
	end

	block("HelmPost", Vector3.new(1.4, 3.5, 1), CFrame.new(0, DECK + 1.75, 16.5), DARK_WOOD, body)
	local seat = Instance.new("Seat")
	seat.Name = "HelmSeat"
	seat.Size = Vector3.new(2, 1, 2)
	seat.CFrame = CFrame.new(0, DECK + 0.5, 19.4)
	seat.Transparency = 1
	seat.CanCollide = false
	seat.Massless = true
	seat.Parent = ship
	local ladder = Instance.new("TrussPart")
	ladder.Name = "Ladder"
	ladder.Size = Vector3.new(2, 12, 2)
	ladder.CFrame = CFrame.new(half(LADDER_Z) + 1.2, 1, LADDER_Z)
	ladder.Color = DARK_WOOD
	ladder.Massless = true
	ladder.Parent = body

	for _, part in ship:GetDescendants() do
		if part:IsA("BasePart") and part ~= hull then
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = hull
			weld.Part1 = part
			weld.Parent = part
		end
	end
	return ship
end

return BilgeTestShip
