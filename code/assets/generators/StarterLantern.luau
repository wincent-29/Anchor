-- Lentera haluan kapal awal (user 2027-01-01). Dijalankan di mode Edit pada KEDUA place, sesudah aset "StarterLanternKit" (84779407468611)
-- dimasukkan ke Workspace, dan lagi setiap kali StarterShip.luau dijalankan ulang. Bukan skrip game. Bentuk: source/starter_lantern.py.
-- Hasil: Model "BowLantern" di ServerStorage.Assets.Ships.StarterShip. Terpisah dari HullModel & slot komponen, jadi
-- World/ShipParts (Livery, Figurehead) tidak menyembunyikan atau menghapusnya. Aman dijalankan berulang.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local LOBBY = game.PlaceId == 98497258283953 -- di Lobby semua part kapal Anchored (pajangan)
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local IRON_TINT = Color3.fromRGB(215, 196, 176) -- sama dengan besi lambung (StarterShip.luau)
local LAMP = Color3.fromRGB(255, 190, 120)

-- Relatif Part "Hull" (dari StarterLanternKit.json & GLOW di starter_lantern.py).
local CENTERS = {
	BowLantern_Metal = Vector3.new(0, 11.422, -23.95),
	BowLantern_ShipTrim = Vector3.new(0, 10.8214, -22.8525),
}
local GLASS = { Position = Vector3.new(0, 11.15, -23.95), Size = Vector3.new(0.663, 0.986, 0.663) }

local kit = assert(workspace:FindFirstChild("StarterLanternKit"), "Masukkan aset StarterLanternKit ke Workspace dulu")
local ship = ServerStorage.Assets.Ships.StarterShip
local hull = assert(ship.PrimaryPart, "StarterShip tanpa PrimaryPart")

local lantern = Instance.new("Model")
lantern.Name = "BowLantern"

local function attach(part: BasePart, offset: CFrame)
	part.CFrame = hull.CFrame * offset
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Massless = true
	part.Anchored = LOBBY
	part.Parent = lantern
	if not LOBBY then
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = hull
		weld.Part1 = part
		weld.Parent = part
	end
end

for name, center in CENTERS do
	local part = assert(kit:FindFirstChild(name, true), name):Clone() :: MeshPart
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.MetalnessMap = "" -- importir mengisinya putih
		if name == "BowLantern_ShipTrim" then
			surface.Color = IRON_TINT
		end
	end
	attach(part, CFrame.new(center) * FLIP)
end

local glass = Instance.new("Part")
glass.Name = "Glass"
glass.Size = GLASS.Size
glass.Material = Enum.Material.Neon
glass.Color = Color3.fromRGB(255, 176, 92)
glass.CastShadow = false
attach(glass, CFrame.new(GLASS.Position))

local light = Instance.new("PointLight")
light.Color = LAMP
light.Range = 16
light.Brightness = 1.2
light.Shadows = false
light.Parent = glass

local old = ship:FindFirstChild("BowLantern")
if old then
	old:Destroy()
end
lantern.Parent = ship
kit:Destroy()
ChangeHistoryService:SetWaypoint("Pasang lentera haluan StarterShip")
