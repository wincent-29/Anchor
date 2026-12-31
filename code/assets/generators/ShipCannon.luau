-- Perakit meriam kapal level 1 (SH-02). Dijalankan sekali di mode Edit pada KEDUA place, sesudah aset "ShipCannonKit"
-- (ID 110672069506423) dimasukkan ke Workspace dan StarterShip terpasang (StarterShip.luau). Bukan skrip game.
-- Main Game: ServerStorage.Assets.ShipComponents.StarterCannon (dipasang CannonService di kapal, Fortress, & kapal sekutu).
-- Lobby: 2 meriam pajangan di ServerStorage.Assets.Ships.StarterShip. Bentuk: source/player_ship_kit.py build_cannon.

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local LOBBY = game.PlaceId == 98497258283953
local DECK = 3.5
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local BARREL_TINT = Color3.fromRGB(215, 163, 118) -- menahan pantulan biru langit supaya tampak besi tuang gelap
local FITTING_TINT = Color3.fromRGB(230, 180, 135)
-- Badan yang menghalangi pemain: kereta saja, supaya kru tetap bisa lewat di antara dua meriam.
local BASE_SIZE = Vector3.new(3.4, 2.2, 3.3)
local BASE_Z = -0.2
local MUZZLE = CFrame.new(0, 2.3, -4.55)

-- Pusat mesh relatif titik asal (tengah kereta di lantai), dari ShipCannonKit.json.
local CENTERS = {
	CannonBase_Wood = Vector3.new(0, 1.08, 0.225),
	CannonBase_ShipTrim = Vector3.new(0, 1.49, 0.04),
	CannonBarrel_ShipTrim = Vector3.new(0, 2.33, -1.225),
}

-- Letak meriam di StarterShip = ShipsConfig.Cannons.
local SLOTS = {
	CFrame.new(-3.5, DECK, 5) * CFrame.Angles(0, math.rad(90), 0),
	CFrame.new(3.5, DECK, 5) * CFrame.Angles(0, math.rad(-90), 0),
}

local kit = assert(workspace:FindFirstChild("ShipCannonKit"), "Masukkan aset ShipCannonKit ke Workspace dulu")

local function mesh(name: string, rename: string, parent: Instance, tint: Color3?): MeshPart
	local part = kit:FindFirstChild(name, true):Clone() :: MeshPart
	part.Name = rename
	part.CFrame = CFrame.new(CENTERS[name]) * FLIP
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.Massless = true
	part.Anchored = LOBBY
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.MetalnessMap = "" -- importir mengisinya putih
		if tint then
			surface.Color = tint
		end
	end
	part.Parent = parent
	return part
end

-- Kontrak CannonService: PrimaryPart "Base" (arah -Z = laras), "Barrel" > Attachment "Muzzle". Pivot = lantai.
local function build(): Model
	local cannon = Instance.new("Model")
	cannon.Name = "StarterCannon"
	local base = Instance.new("Part")
	base.Name = "Base"
	base.Size = BASE_SIZE
	base.CFrame = CFrame.new(0, BASE_SIZE.Y / 2, BASE_Z)
	base.PivotOffset = CFrame.new(0, -BASE_SIZE.Y / 2, -BASE_Z)
	base.Transparency = 1
	base.CastShadow = false
	base.CanTouch = false
	base.Massless = true
	base.Anchored = LOBBY
	base.Parent = cannon
	cannon.PrimaryPart = base
	mesh("CannonBase_Wood", "Carriage", cannon)
	mesh("CannonBase_ShipTrim", "Fittings", cannon, FITTING_TINT)
	local barrel = mesh("CannonBarrel_ShipTrim", "Barrel", cannon, BARREL_TINT)
	local muzzle = Instance.new("Attachment")
	muzzle.Name = "Muzzle"
	muzzle.CFrame = barrel.CFrame:ToObjectSpace(MUZZLE)
	muzzle.Parent = barrel
	return cannon
end

local assets = ServerStorage.Assets
local ship = assets.Ships.StarterShip
for index, slot in SLOTS do
	local point = ship.Hull:FindFirstChild(`CannonSlot{index}`)
	if point then
		point.CFrame = slot
	end
end
if LOBBY then
	for _, child in ship:GetChildren() do
		if child.Name == "StarterCannon" then
			child:Destroy()
		end
	end
	for _, slot in SLOTS do
		local cannon = build()
		cannon:PivotTo(ship:GetPivot() * slot)
		cannon.Parent = ship
	end
else
	local old = assets.ShipComponents:FindFirstChild("StarterCannon")
	if old then
		old:Destroy()
	end
	build().Parent = assets.ShipComponents
end
kit:Destroy()
ChangeHistoryService:SetWaypoint("Pasang ShipCannon")
