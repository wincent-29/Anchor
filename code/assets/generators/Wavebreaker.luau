-- Perakit kapal kedua, Wavebreaker (SH-02). Dijalankan sekali di mode Edit (Command Bar / alat agen) di Main Game,
-- sesudah aset "WavebreakerKit" (ID 94600722871021) dimasukkan ke Workspace. Bukan skrip game.
-- Hasil: ServerStorage.Assets.Ships.Wavebreaker. Meriamnya dipasang CannonService saat main.
-- Mesh hanya tampilan; kolisi memakai Part "Collider_*" tak terlihat. Rumus lambung disalin dari
-- source/wavebreaker_cabin_shape.py: ubah di sana dulu, lalu samakan di sini.

local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local LOBBY = game.PlaceId == 98497258283953
local DECK, KEEL, WALL, RAIL = 3.6, -6, 1, 2.7
local BOW, STERN = -26, 20.5
local CABIN_Z, ROOF = 7.5, 11 -- dinding depan kabin; muka geladak kemudi
local ROOF_FRONT = 7 -- tepi depan geladak kemudi
local DOOR_HALF, DOOR_HEIGHT = 2.5, 6
local STAIR = { Left = -9, Right = -5.6, Front = -0.9 }
local CEILING = ROOF - 0.7
local GUN_WALL = 5.2 -- tinggi dinding tak terlihat di bukaan meriam: alas meriam bisa dipijak, lalu pemain tercebur
local IRON_TINT = Color3.fromRGB(215, 196, 176) -- menahan pantulan biru langit pada besi
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat

-- Pusat mesh relatif titik asal komponennya (dari WavebreakerKit.json).
local CENTERS = {
	Hull_Wood = Vector3.new(0, 18.075, -8.8999),
	Hull_Metal = Vector3.new(0, 19.3048, -8.5777),
	Hull_ShipTrim = Vector3.new(0, 16.265, -8.3535),
	HelmBase_Wood = Vector3.new(0, 1.75, 0.1),
	HelmWheel_Wood = Vector3.new(0, 3.1, 0.475),
	Sail_Metal = Vector3.new(-0.0014, 19.2148, 2.0635),
	Sail_ShipTrim = Vector3.new(0, 22.3105, -3.0472),
	Sail_Wood = Vector3.new(0, 31.75, -1.25),
	SideSail_Metal = Vector3.new(0.003, 19.074, -16.3122),
	SideSail_ShipTrim = Vector3.new(-0.5116, 19.8, -19.3),
	Barrel_Wood = Vector3.new(0, 0, 0),
	Barrel_Metal = Vector3.new(0, 0.012, 0),
}

-- Titik komponen relatif Part "Hull" (haluan -Z, kanan/starboard +X). Letak meriam = ShipsConfig.
local HELM = CFrame.new(0, ROOF, 10.4)
local MAST_Z = -7.4
local SAIL = CFrame.new(0, DECK, MAST_Z)
local BARRELS = { CFrame.new(5.6, DECK + 1.8, 17.6), CFrame.new(-5.6, DECK + 1.8, 17.6) }
local CANNONS = {}
for _, spot in { Vector2.new(6.56, -12.6), Vector2.new(7.93, -4) } do
	for _, side in { -1, 1 } do
		table.insert(CANNONS, CFrame.new(side * spot.X, DECK, spot.Y) * CFrame.Angles(0, side * math.rad(-90), 0))
	end
end

local kit = assert(workspace:FindFirstChild("WavebreakerKit"), "Masukkan aset WavebreakerKit ke Workspace dulu")

-- ===== Bentuk lambung =====

local PROFILE = { { 0, 0 }, { 0.52, 0.05 }, { 0.8, 0.2 }, { 0.95, 0.42 }, { 1, 0.66 }, { 1, 0.86 }, { 0.985, 1 } }

local function half(z: number): number
	if z < -5 then
		return 10.5 * math.sin(math.max((z - BOW) / 21, 0) * math.pi / 2) ^ 0.52
	end
	return 10.5 - 1.7 * ((z + 5) / 25.5) ^ 2.2
end

local function keel(z: number): number
	return KEEL + 5.6 * math.max(0, (-z - 10) / 16) ^ 2.2 + 4 * math.max(0, (z - 7) / 13.5) ^ 1.9
end

local function bulwark(z: number): number -- puncak dinding pagar
	return DECK + WALL + 2.1 * math.max(0, (-z - 7) / 19) ^ 1.7 + math.max(0, (z - 9) / 11.5) ^ 1.5
end

local function lean(z: number, y: number): number -- haluan & buritan condong keluar
	local f = math.clamp((y - KEEL) / (DECK + WALL - KEEL), 0, 1.25)
	return z - 1.6 * math.max(0, (-z - 16) / 10) ^ 1.4 * f ^ 1.5 + 1.6 * math.max(0, (z - 12.5) / 8) ^ 1.4 * f ^ 1.3
end

local function skin(z: number, y: number): Vector3 -- sisi kanan
	local bottom = keel(z)
	local h = math.clamp((y - bottom) / (bulwark(z) - bottom), 0, 1)
	local width = 0.985
	for i = 1, #PROFILE - 1 do
		local a, b = PROFILE[i], PROFILE[i + 1]
		if h <= b[2] then
			width = a[1] + (b[1] - a[1]) * (h - a[2]) / (b[2] - a[2])
			break
		end
	end
	return Vector3.new(half(z) * width, y, lean(z, y))
end

local function cabinWall(z: number, y: number): Vector3
	local f = (y - bulwark(z)) / (ROOF - bulwark(z))
	return Vector3.new(skin(z, bulwark(z)).X * (1 - 0.035 * f), y, lean(z, y))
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
		if name == "Hull_ShipTrim" then
			surface.Color = IRON_TINT
		end
	end
	if name == "Sail_ShipTrim" or name == "SideSail_ShipTrim" then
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

local function mirrored(point: Vector3, side: number): Vector3
	return Vector3.new(point.X * side, point.Y, point.Z)
end

-- Papan tegak dari `a` ke `b` (tinggi keduanya diabaikan), dari `bottom` sampai `top`.
local function plank(name: string, a: Vector3, b: Vector3, bottom: number, top: number, parent: Instance)
	local y = (bottom + top) / 2
	local from, to = Vector3.new(a.X, y, a.Z), Vector3.new(b.X, y, b.Z)
	block(name, Vector3.new(0.7, top - bottom, (to - from).Magnitude + 0.3), CFrame.lookAt((from + to) / 2, to), parent)
end

local function buildColliders(ship: Model)
	local folder = Instance.new("Folder")
	folder.Name = "Colliders"
	folder.Parent = ship

	local function slab(name: string, left: number, right: number, bottom: number, top: number, z0: number, z1: number)
		block(
			name,
			Vector3.new(right - left, top - bottom, z1 - z0),
			CFrame.new((left + right) / 2, (bottom + top) / 2, (z0 + z1) / 2),
			folder
		)
	end

	-- Lambung + geladak: ruas atas selebar dek, ruas bawah menyempit mengikuti lunas.
	local nodes =
		{ -25.7, -24.7, -23.5, -22, -20, -17.5, -14.35, -10.85, -5.75, -2.25, 3, CABIN_Z, 10.5, 13.5, 17, STERN }
	for i = 1, #nodes - 1 do
		local a, b = nodes[i], nodes[i + 1]
		local width = (skin(a, DECK).X + skin(b, DECK).X) / 2
		slab("Collider_Hull", -width, width, -1, DECK, lean(a, DECK), lean(b, DECK))
		local bottom = math.max(keel(a), keel(b)) + 0.4
		if bottom < -1.5 then
			local low = math.min(skin(a, -3).X, skin(b, -3).X)
			slab("Collider_Hull", -low, low, bottom, -1, lean(a, -2), lean(b, -2))
		end
		-- Pagar sampai kabin.
		if b <= CABIN_Z then
			local gun = a == -14.35 or a == -5.75
			local top = if gun then DECK + GUN_WALL else (bulwark(a) + bulwark(b)) / 2 + RAIL - WALL
			for _, side in { -1, 1 } do
				plank(
					"Collider_Rail",
					mirrored(skin(a, bulwark(a)) - Vector3.new(0.3, 0, 0), side),
					mirrored(skin(b, bulwark(b)) - Vector3.new(0.3, 0, 0), side),
					DECK - 0.5,
					top,
					folder
				)
			end
		else
			-- Dinding kabin dan pagar geladak kemudi di atasnya.
			for _, side in { -1, 1 } do
				local inset = Vector3.new(0.3, 0, 0)
				plank(
					"Collider_Cabin",
					mirrored(cabinWall(a, 7) - inset, side),
					mirrored(cabinWall(b, 7) - inset, side),
					DECK - 0.5,
					CEILING,
					folder
				)
				plank(
					"Collider_Rail",
					mirrored(cabinWall(a, ROOF) - inset, side),
					mirrored(cabinWall(b, ROOF) - inset, side),
					ROOF - 0.5,
					ROOF + RAIL,
					folder
				)
			end
			local roof = (cabinWall(a, ROOF).X + cabinWall(b, ROOF).X) / 2
			local front = if a == CABIN_Z then ROOF_FRONT else lean(a, ROOF)
			slab("Collider_Roof", -roof, roof, CEILING, ROOF, front, lean(b, ROOF))
		end
	end

	-- Buritan, dinding depan kabin dengan lubang pintu, pagar belakang & depan geladak kemudi.
	local back = lean(STERN, 7)
	slab("Collider_Cabin", -8.4, 8.4, DECK - 0.5, CEILING, back - 0.7, back)
	local side = cabinWall(CABIN_Z, 7).X
	slab("Collider_Cabin", -side, -DOOR_HALF, DECK - 0.5, CEILING, CABIN_Z, CABIN_Z + 0.5)
	slab("Collider_Cabin", DOOR_HALF, side, DECK - 0.5, CEILING, CABIN_Z, CABIN_Z + 0.5)
	slab("Collider_Cabin", -DOOR_HALF, DOOR_HALF, DECK + DOOR_HEIGHT, CEILING, CABIN_Z, CABIN_Z + 0.5)
	local rear = lean(STERN, ROOF)
	slab("Collider_Rail", -8.4, 8.4, ROOF - 0.5, ROOF + RAIL, rear - 0.5, rear)
	slab("Collider_Rail", STAIR.Right, 9.6, ROOF - 0.5, ROOF + RAIL, ROOF_FRONT - 0.1, ROOF_FRONT + 0.4)

	-- Tangga luar = bidang miring (naik ke belakang), dengan pagar tangan di sisi dalam.
	local rise, run = ROOF - DECK, ROOF_FRONT - STAIR.Front
	block(
		"Collider_Stairs",
		Vector3.new(STAIR.Right - STAIR.Left, rise, run),
		CFrame.new((STAIR.Left + STAIR.Right) / 2, DECK + rise / 2, STAIR.Front + run / 2),
		folder,
		"WedgePart"
	)
	local open = 0.2 -- bagian bawah tanpa pagar tangan: jarak ke meriam belakang sempit
	local middle = (1 + open) / 2
	block(
		"Collider_Rail",
		Vector3.new(0.4, 1, math.sqrt(rise ^ 2 + run ^ 2) * (1 - open)),
		CFrame.new(STAIR.Right, DECK + rise * middle + RAIL - 0.5, STAIR.Front + run * middle)
			* CFrame.Angles(-math.atan2(rise, run), 0, 0),
		folder
	)

	-- Kamera pemain di kabin tidak boleh keluar menembus dinding, atap, atau geladak (CameraController).
	local walls = { Collider_Cabin = true, Collider_Roof = true, Collider_Hull = true }
	for _, part in folder:GetChildren() do
		if walls[part.Name] then
			CollectionService:AddTag(part, "CameraWall")
		end
	end

	local mast = block(
		"Collider_Mast",
		Vector3.new(38, 1.8, 1.8),
		CFrame.new(0, DECK + 19, MAST_Z) * CFrame.Angles(0, 0, math.rad(90)),
		folder
	)
	mast.Shape = Enum.PartType.Cylinder
	block("Collider_Helm", Vector3.new(1.4, 3.5, 1), HELM * CFrame.new(0, 1.75, 0.1), folder)
	block("Collider_Bench", Vector3.new(1.6, 1.5, 5.2), CFrame.new(7.5, DECK + 0.75, 11.9), folder)
	-- Tangga tali di kiri: tombolnya dipasang ShipLadders.
	block("Ladder", Vector3.new(2, 10, 2), CFrame.new(-skin(-17.5, DECK).X - 0.2, 1.2, -17.5), folder, "TrussPart")
end

local function buildShip(): Model
	local ship = model("Wavebreaker")
	ship:SetAttribute("ShipId", "Wavebreaker")
	local hull = block("Hull", Vector3.new(21, 5, 46), CFrame.identity, ship)
	hull.CanCollide = false
	hull.Massless = false
	ship.PrimaryPart = hull
	attachment("BowProbe", CFrame.new(0, 0, -27), hull)
	attachment("PushPort", CFrame.new(-11, 3, 0), hull)
	attachment("PushStarboard", CFrame.new(11, 3, 0), hull)
	attachment("HelmSlot", HELM, hull)
	attachment("SailSlot", SAIL, hull)
	attachment("FigureheadSlot", CFrame.new(0, 5.2, -28.6), hull)
	attachment("Nameplate", CFrame.new(0, 1.95, lean(STERN, 1.95) + 0.3) * FLIP, hull)

	local deck = block("Deck", Vector3.new(16, 1, 8), CFrame.new(0, DECK - 0.5, 2), ship)
	for i, spot in { Vector2.new(0, 1.5), Vector2.new(4, 1.5), Vector2.new(-3, -0.5) } do
		attachment(`DeckSpawn{i}`, CFrame.new(spot.X, DECK + 3, spot.Y), deck)
	end

	local body = model("HullModel", ship)
	for _, name in { "Hull_Wood", "Hull_Metal", "Hull_ShipTrim" } do
		mesh(name, CFrame.identity, body)
	end
	local helm = model("Helm", ship)
	mesh("HelmBase_Wood", HELM, helm)
	mesh("HelmWheel_Wood", HELM, helm, "Wheel")
	-- Side sail bagian dari layar: berganti bersama Sail di tiangnya (keputusan user).
	local sail = model("Sail", ship)
	for _, name in { "Sail_Wood", "Sail_Metal", "Sail_ShipTrim" } do
		mesh(name, SAIL, sail)
	end
	local sideSail = model("SideSail", sail)
	for _, name in { "SideSail_Metal", "SideSail_ShipTrim" } do
		mesh(name, SAIL, sideSail)
	end
	for index, spot in BARRELS do
		attachment(`BarrelSlot{index}`, spot, hull)
		local barrel = model("Barrel", ship)
		local barrelBody =
			block("StorageBarrel", Vector3.new(3.6, 2.7, 2.7), spot * CFrame.Angles(0, 0, math.rad(90)), barrel)
		barrelBody.Shape = Enum.PartType.Cylinder
		mesh("Barrel_Wood", spot, barrel)
		mesh("Barrel_Metal", spot, barrel)
	end
	-- Lentera menyala: di kabin & di buritan.
	for name, spot in
		{ CabinLight = Vector3.new(0, ROOF - 1.95, 13), SternLight = Vector3.new(0, ROOF + RAIL + 1.65, 22.5) }
	do
		attachment(name, CFrame.new(spot), hull)
		local light = Instance.new("PointLight")
		light.Color = Color3.fromRGB(255, 190, 120)
		light.Range = 18
		light.Brightness = 1.2
		light.Parent = hull:FindFirstChild(name)
	end

	if not LOBBY then
		local seat = block("HelmSeat", Vector3.new(2, 1, 2), CFrame.new(0, ROOF + 0.5, 13.4), ship, "Seat")
		seat.CanCollide = false
	end
	for index, slot in CANNONS do
		attachment(`CannonSlot{index}`, slot, hull)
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
kit:Destroy()
ChangeHistoryService:SetWaypoint("Pasang Wavebreaker")
