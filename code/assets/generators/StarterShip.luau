-- Perakit kapal awal (SH-02). Dijalankan sekali di mode Edit (Command Bar / alat agen) pada KEDUA place, sesudah
-- aset "StarterShipKit" (ID 90854882828140) dimasukkan ke Workspace. Bukan skrip game.
-- Hasil: ServerStorage.Assets.Ships.StarterShip, dan di Main Game juga ServerStorage.Assets.ShipComponents.StarterCannon.
-- Lobby: semua part Anchored dan 2 meriam ikut terpasang (hanya pajangan). Main Game: meriam dipasang CannonService.
-- Mesh hanya tampilan; kolisi memakai Part "Collider_*" tak terlihat. Ukuran sama dengan source/starter_ship_shape.py.

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local LOBBY = game.PlaceId == 98497258283953
local DECK = 3.5
local IRON_TINT = Color3.fromRGB(215, 196, 176) -- menahan pantulan biru langit pada besi
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat

-- Pusat mesh relatif titik asal komponennya (dari StarterShipKit.json).
local CENTERS = {
	Hull_Wood = Vector3.new(0.1073, 10.9625, -1.8875),
	Hull_Metal = Vector3.new(4.9524, 1.7955, 5.5105),
	Hull_ShipTrim = Vector3.new(1.44, 10.365, 8.1363),
	HelmBase_Wood = Vector3.new(0, 1.75, 0.1),
	HelmWheel_Wood = Vector3.new(0, 3.1, 0.475),
	CannonBase_Wood = Vector3.new(0, 0.85, 0),
	CannonBarrel_ShipTrim = Vector3.new(0, 1.85, -0.925),
	Sail_Metal = Vector3.new(0.0009, 13.3606, 0.7378),
	Sail_ShipTrim = Vector3.new(0, 14.6091, -2.2981),
	Sail_Wood = Vector3.new(0, 21.5, -0.95),
	Barrel_Wood = Vector3.new(0, 0, 0),
	Barrel_Metal = Vector3.new(0, 0.012, 0),
}

-- Titik komponen relatif Part "Hull" (haluan -Z, kanan/starboard +X). Letak meriam = ShipsConfig.Cannons.
local HELM = CFrame.new(0, DECK, 11)
local SAIL = CFrame.new(0, DECK, -2)
local BARREL = CFrame.new(3.5, DECK + 1.8, -10)
local CANNONS = {
	CFrame.new(-3.85, DECK, 5) * CFrame.Angles(0, math.rad(90), 0),
	CFrame.new(3.85, DECK, 5) * CFrame.Angles(0, math.rad(-90), 0),
}

local kit = assert(workspace:FindFirstChild("StarterShipKit"), "Masukkan aset StarterShipKit ke Workspace dulu")

local function half(z: number): number -- setengah lebar lambung setinggi dek
	if z < -4 then
		return 6.4 * math.sin(math.max((z + 22) / 18, 0) * math.pi / 2) ^ 0.62
	end
	return 6.4 - 1.5 * ((z + 4) / 21) ^ 2.2
end

local function sheer(z: number): number -- tinggi puncak pagar
	return DECK + 2.6 + 1.9 * math.max(0, (-z - 4) / 18) ^ 1.8 + 0.9 * math.max(0, (z - 6) / 11) ^ 1.6
end

local function keel(z: number): number
	return -5 + 5.2 * math.max(0, (-z - 12) / 10) ^ 2
end

local function mesh(name: string, origin: CFrame, parent: Instance, rename: string?): MeshPart
	local part = kit:FindFirstChild(name, true):Clone() :: MeshPart
	part.Name = rename or name
	part.CFrame = origin * CFrame.new(CENTERS[name]) * FLIP
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.Massless = true
	part.Anchored = LOBBY
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.MetalnessMap = "" -- importir mengisinya putih
		if name == "CannonBarrel_ShipTrim" or name == "Hull_ShipTrim" then
			surface.Color = IRON_TINT
		end
	end
	if name == "Sail_ShipTrim" then
		part.CastShadow = false -- kain tipis membayangi dirinya sendiri
	end
	part.Parent = parent
	return part
end

local function block(name: string, size: Vector3, cframe: CFrame, parent: Instance, className: string?): BasePart
	local part = Instance.new(className or "Part") :: BasePart
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Transparency = 1
	part.CastShadow = false
	part.CanTouch = false
	part.Massless = true
	part.Anchored = LOBBY
	part.Parent = parent
	return part
end

local function model(name: string, parent: Instance?): Model
	local result = Instance.new("Model")
	result.Name = name
	result.Parent = parent
	return result
end

local function attachment(name: string, cframe: CFrame, parent: BasePart)
	local point = Instance.new("Attachment")
	point.Name = name
	point.CFrame = parent.CFrame:ToObjectSpace(cframe)
	point.Parent = parent
end

-- Kontrak CannonService: PrimaryPart "Base" (arah -Z = laras), "Barrel" > Attachment "Muzzle". Pivot = lantai.
local function buildCannon(parent: Instance?): Model
	local cannon = model("StarterCannon", parent)
	local base = block("Base", Vector3.new(2.64, 1.7, 2.8), CFrame.new(0, 0.85, 0), cannon)
	base.PivotOffset = CFrame.new(0, -0.85, 0)
	cannon.PrimaryPart = base
	mesh("CannonBase_Wood", CFrame.identity, cannon, "Carriage")
	local barrel = mesh("CannonBarrel_ShipTrim", CFrame.identity, cannon, "Barrel")
	attachment("Muzzle", CFrame.new(0, 1.85, -3.3), barrel)
	return cannon
end

local function buildColliders(ship: Model)
	local folder = Instance.new("Folder")
	folder.Name = "Colliders"
	folder.Parent = ship
	local nodes = { -22, -21, -19.5, -17.5, -15, -12, -8, -4, 0, 3.1, 6.9, 10, 13.5, 17 }
	for i = 1, #nodes - 1 do
		local a, b = nodes[i], nodes[i + 1]
		local middle = (a + b) / 2
		-- Lambung + dek jadi satu balok per ruas.
		local bottom = math.max(keel(a), keel(b)) + 0.5
		local width = math.max(half(a) + half(b) - 0.4, 0.8)
		block(
			"Collider_Hull",
			Vector3.new(width, DECK - bottom, b - a),
			CFrame.new(0, (DECK + bottom) / 2, middle),
			folder
		)
		-- Pagar kiri & kanan; rendah di bukaan meriam.
		local top = if a == 3.1 then DECK + 0.7 else math.min(sheer(a), sheer(b)) + 0.35
		for _, side in { -1, 1 } do
			local from = Vector3.new(side * math.max(half(a) - 0.35, 0), (DECK - 0.5 + top) / 2, a)
			local to = Vector3.new(side * math.max(half(b) - 0.35, 0), from.Y, b)
			block(
				"Collider_Rail",
				Vector3.new(0.9, top - DECK + 0.5, (to - from).Magnitude + 0.3),
				CFrame.lookAt((from + to) / 2, to),
				folder
			)
		end
	end
	block("Collider_Stern", Vector3.new(9.6, 4.2, 0.8), CFrame.new(0, DECK + 1.6, 16.75), folder)
	local upright = CFrame.Angles(0, 0, math.rad(90))
	local mast = block("Collider_Mast", Vector3.new(24, 1.5, 1.5), CFrame.new(0, DECK + 12, -2) * upright, folder)
	mast.Shape = Enum.PartType.Cylinder
	block("Collider_Helm", Vector3.new(1.4, 3.5, 1), CFrame.new(0, DECK + 1.75, 11.1), folder)
	-- Tangga tali di kanan bisa dipanjat dari air.
	block("Ladder", Vector3.new(2, 10, 2), CFrame.new(5.85, 1.2, -6.2), folder, "TrussPart")
end

local function buildShip(): Model
	local ship = model("StarterShip")
	ship:SetAttribute("ShipId", "StarterShip")
	local hull = block("Hull", Vector3.new(12, 5, 34), CFrame.identity, ship)
	hull.CanCollide = false
	hull.Massless = false
	ship.PrimaryPart = hull
	attachment("BowProbe", CFrame.new(0, 0, -22), hull)
	attachment("PushPort", CFrame.new(-6.5, 3, 0), hull)
	attachment("PushStarboard", CFrame.new(6.5, 3, 0), hull)
	attachment("HelmSlot", HELM, hull)
	attachment("SailSlot", SAIL, hull)
	attachment("BarrelSlot1", BARREL, hull)
	attachment("FigureheadSlot", CFrame.new(0, 5.2, -22.9), hull)
	attachment("Nameplate", CFrame.new(0, 5.3, 17.55) * FLIP, hull)

	local deck = block("Deck", Vector3.new(11, 1, 18), CFrame.new(0, DECK - 0.5, 1), ship)
	for i, spot in { Vector2.new(-2.8, 8.6), Vector2.new(2.8, 8.6), Vector2.new(-2.5, -6), Vector2.new(1.5, -6) } do
		attachment(`DeckSpawn{i}`, CFrame.new(spot.X, DECK + 3, spot.Y), deck)
	end

	local body = model("HullModel", ship)
	for _, name in { "Hull_Wood", "Hull_Metal", "Hull_ShipTrim" } do
		mesh(name, CFrame.identity, body)
	end
	local helm = model("Helm", ship)
	mesh("HelmBase_Wood", HELM, helm)
	mesh("HelmWheel_Wood", HELM, helm, "Wheel")
	local sail = model("Sail", ship)
	for _, name in { "Sail_Wood", "Sail_Metal", "Sail_ShipTrim" } do
		mesh(name, SAIL, sail)
	end
	local barrel = model("Barrel", ship)
	local barrelBody =
		block("StorageBarrel", Vector3.new(3.6, 2.7, 2.7), BARREL * CFrame.Angles(0, 0, math.rad(90)), barrel)
	barrelBody.Shape = Enum.PartType.Cylinder
	mesh("Barrel_Wood", BARREL, barrel)
	mesh("Barrel_Metal", BARREL, barrel)

	if not LOBBY then
		local seat = block("HelmSeat", Vector3.new(2, 1, 2), CFrame.new(0, DECK + 0.5, 14), ship, "Seat")
		seat.CanCollide = false
	end
	for index, slot in CANNONS do
		attachment(`CannonSlot{index}`, slot, hull)
		if LOBBY then
			buildCannon(ship):PivotTo(slot)
		end
	end
	buildColliders(ship)

	if not LOBBY then
		for _, part in ship:GetDescendants() do
			if part:IsA("BasePart") and part ~= hull then
				local weld = Instance.new("WeldConstraint")
				weld.Part0 = hull
				weld.Part1 = part
				weld.Parent = part
			end
		end
	end
	return ship
end

local function place(item: Instance, folderName: string)
	local assets = ServerStorage:FindFirstChild("Assets")
	local folder = assets:FindFirstChild(folderName)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = folderName
		folder.Parent = assets
	end
	local old = folder:FindFirstChild(item.Name)
	if old then
		old:Destroy()
	end
	item.Parent = folder
end

place(buildShip(), "Ships")
if not LOBBY then
	place(buildCannon(), "ShipComponents")
end
kit:Destroy()
ChangeHistoryService:SetWaypoint("Pasang StarterShip")
