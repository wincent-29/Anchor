-- Perakit tenda Blacksmith & Shipwright (GM-21, GM-22). Dijalankan di mode Edit pada Main Game, sesudah aset "FortStallsKit"
-- (139481767197134) dimasukkan ke Workspace. Bukan skrip game. Hasil: mesh & kolisi di ServerStorage.Assets.Fortress:
--   mesh tetap di Model-nya, Ruin* di "Abandoned", Tidy* + lentera + bara di "Tidy" (Server/World/FortRestore), dan
--   Folder "Stalls" berisi Part "Blocker" (kolisi) serta "BlacksmithSpot" / "ShipwrightSpot" (tengah tenda, depan = -Z).
-- Blockers, Lamps, Fire: keluaran source/fort_stalls.py (FortStalls.json), salin ulang bila skrip itu dijalankan lagi.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local GLOW = Color3.fromRGB(255, 175, 95)
local FLOOR = 0.22 -- permukaan paving halaman
-- Pojok bertembok miring; depannya menghadap tengah halaman.
local STALLS = {
	Blacksmith = CFrame.new(-46.83, FLOOR, -48.83) * CFrame.Angles(0, math.rad(-135), 0),
	Shipwright = CFrame.new(46.83, FLOOR, -48.83) * CFrame.Angles(0, math.rad(135), 0),
}
-- Mesh acuan & pusatnya: letak mesh lain mengikuti letak relatif di aset.
local ANCHOR, ANCHOR_CENTER = "Blacksmith_Wood", Vector3.new(0, 5.6974, -0.9631)

-- { Color, Normal, Roughness, Metalness }
local TEXTURES = {
	FortStone = { 113678113034701, 130460157238761, 76207623297561 },
	Wood = { 91833775971644, 129307630817672, 93618611629057 },
	Metal = { 100679689115460, 77580491013174, 110872778202878, 121465050589533 }, -- tali & kuningan
	Iron = { 83976892562476, 132283017273721, 89475162174147 }, -- ShipTrim
	Steel = { 111474576706710, 139926665846269, 140704883642446, 131016786661706 }, -- PiShipGear
	Cloth = { 138852876533107, 89139362194766, 70922601298277 },
	Paper = { 110314881647852, 128793549334069, 118440970589429 },
}

-- { tenda, pusat xyz, ukuran xyz }
local BLOCKERS: { { any } } = {
	{ "Blacksmith", 0, 3.5, 5, 14, 7, 0.7 },
	{ "Blacksmith", -7.8, 3.5, 2.23, 1.8, 7, 4.85 },
	{ "Blacksmith", -8, 5, -4.6, 1, 10, 1 },
	{ "Blacksmith", 7.8, 3.5, 2.23, 1.8, 7, 4.85 },
	{ "Blacksmith", 8, 5, -4.6, 1, 10, 1 },
	{ "Blacksmith", 4.3, 1.4, 2.4, 4, 2.8, 3.4 },
	{ "Blacksmith", 4.3, 2.3, 3.87, 4, 4.6, 0.95 },
	{ "Blacksmith", -0.15, 1.65, 2.4, 4.9, 3.3, 2 },
	{ "Blacksmith", -2.35, 1.57, -2.95, 6.5, 3.15, 2.1 },
	{ "Blacksmith", 3.6, 1.7, -2.7, 2, 3.4, 1.8 },
	{ "Blacksmith", 6.55, 1.5, -1.2, 2.3, 3, 2.2 },
	{ "Blacksmith", -5.9, 1.7, 0.25, 2.2, 3.4, 2.9 },
	{ "Blacksmith", -4.3, 3.1, 4.22, 4.4, 6.2, 0.85 },
	{ "Blacksmith", -6.9, 1.3, -2.5, 2, 2.6, 2 },
	{ "Shipwright", 0, 3.5, 5, 14, 7, 0.7 },
	{ "Shipwright", -7.8, 3.5, 2.23, 1.8, 7, 4.85 },
	{ "Shipwright", -8, 5, -4.6, 1, 10, 1 },
	{ "Shipwright", 7.8, 3.5, 2.23, 1.8, 7, 4.85 },
	{ "Shipwright", 8, 5, -4.6, 1, 10, 1 },
	{ "Shipwright", -2.65, 2.1, 0.9, 8.7, 4.2, 3.2 },
	{ "Shipwright", 4.4, 1.57, -2.95, 4.8, 3.15, 2.1 },
	{ "Shipwright", 4, 0.65, 3.15, 5.2, 1.3, 1.9 },
	{ "Shipwright", 0, 3.2, 4.18, 13.2, 6.4, 0.95 },
	{ "Shipwright", 6.95, 0.95, 0.1, 1.5, 1.9, 4.2 },
	{ "Shipwright", -7, 1.9, -5.5, 2.8, 3.8, 1 },
	{ "Shipwright", -5.05, 0.45, -3.1, 1.9, 0.9, 1.8 },
}
-- { tenda, x, y, z pusat kaca, skala }
local LAMPS: { { any } } = {
	{ "Blacksmith", 5, 7.7, -4.6, 0.85 },
	{ "Shipwright", 5, 7.7, -4.6, 0.85 },
}
-- Bara tungku: { tenda, pusat xyz, panjang x, panjang z }
local FIRE: { any } = { "Blacksmith", 4.3, 2.3, 2.43, 2.4, 1.8 }

local kit = assert(workspace:FindFirstChild("FortStallsKit"), "Masukkan aset FortStallsKit ke Workspace dulu")
local fortress = ServerStorage.Assets.Fortress
local anchor = kit:FindFirstChild(ANCHOR, true) :: MeshPart
local toStall = CFrame.new(ANCHOR_CENTER) * FLIP * anchor.CFrame:Inverse()

local function passive(part: BasePart)
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
end

-- Buang rumah lama, lampunya, dan hasil perakitan sebelumnya.
for _, item in fortress:GetDescendants() do
	local part = item:IsA("BasePart") and item
	local group = item.Name:match("^(%a+)_") or item.Name
	if
		group:match("Blacksmith")
		or group:match("Shipwright")
		or item.Name == "Stalls"
		or item.Name == "StallLights"
	then
		item:Destroy()
	elseif
		part
		and part.Name == "Lantern"
		and (Vector3.new(math.abs(part.Position.X), part.Position.Y, part.Position.Z) - Vector3.new(30.4, 5.3, -46)).Magnitude
			< 0.2
	then
		part:Destroy()
	end
end

for _, source in kit:GetDescendants() do
	if not source:IsA("MeshPart") then
		continue
	end
	local group, material = source.Name:match("^(.-)_(%w+)$")
	local part = source:Clone()
	part:ClearAllChildren()
	part.CFrame = STALLS[(group:gsub("^Tidy", ""):gsub("^Ruin", ""))] * toStall * source.CFrame
	passive(part)
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.DoubleSided = false
	part.Color = Color3.new(1, 1, 1)
	local maps = TEXTURES[material]
	local surface = Instance.new("SurfaceAppearance")
	surface.ColorMap = `rbxassetid://{maps[1]}`
	surface.NormalMap = `rbxassetid://{maps[2]}`
	surface.RoughnessMap = `rbxassetid://{maps[3]}`
	if maps[4] then
		surface.MetalnessMap = `rbxassetid://{maps[4]}`
	end
	surface.Parent = part
	part.Parent = if group:match("^Tidy")
		then fortress.Tidy
		elseif group:match("^Ruin") then fortress.Abandoned
		else fortress
end

local stalls = Instance.new("Folder")
stalls.Name = "Stalls"
for _, box in BLOCKERS do
	local blocker = Instance.new("Part")
	blocker.Name = "Blocker"
	blocker.Anchored = true
	blocker.Transparency = 1
	blocker.CastShadow = false
	blocker.Size = Vector3.new(box[5], box[6], box[7])
	blocker.CFrame = STALLS[box[1]] * CFrame.new(box[2], box[3], box[4])
	blocker.Parent = stalls
end
for name, frame in STALLS do
	local spot = Instance.new("Part")
	spot.Name = `{name}Spot`
	spot.Size = Vector3.one * 0.2
	spot.Transparency = 1
	spot.CFrame = frame
	passive(spot)
	spot.Parent = stalls
end
stalls.Parent = fortress

local lights = Instance.new("Folder")
lights.Name = "StallLights"
local function neon(name: string, size: Vector3, frame: CFrame, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Material = Enum.Material.Neon
	part.Color = color
	part.Size = size
	part.CFrame = frame
	part.CastShadow = false
	passive(part)
	part.Parent = lights
	return part
end
local function light(parent: Instance, range: number, brightness: number)
	local point = Instance.new("PointLight")
	point.Color, point.Range, point.Brightness = GLOW, range, brightness
	point.Parent = parent
end
for _, lamp in LAMPS do
	local frame = STALLS[lamp[1]] * CFrame.new(lamp[2], lamp[3], lamp[4])
	light(neon("Lantern", Vector3.new(0.75, 1.15, 0.75) * lamp[5], frame, Color3.fromRGB(255, 195, 130)), 16, 0.5)
end
local bed = neon(
	"ForgeFire",
	Vector3.new(FIRE[5], 0.2, FIRE[6]),
	STALLS[FIRE[1]] * CFrame.new(FIRE[2], FIRE[3], FIRE[4]),
	Color3.fromRGB(255, 120, 40)
)
light(bed, 14, 0.9)
local flame = Instance.new("ParticleEmitter")
flame.Name = "Flame"
flame.Texture = "rbxasset://textures/particles/smoke_main.dds"
flame.Color = ColorSequence.new(Color3.fromRGB(255, 205, 120), Color3.fromRGB(255, 95, 25))
flame.Size = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1.5),
	NumberSequenceKeypoint.new(0.25, 1.9),
	NumberSequenceKeypoint.new(1, 0.25),
})
flame.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.5),
	NumberSequenceKeypoint.new(0.15, 0.1),
	NumberSequenceKeypoint.new(1, 0.9),
})
flame.Lifetime = NumberRange.new(0.4, 0.75)
flame.Speed = NumberRange.new(2.5, 4.5)
flame.SpreadAngle = Vector2.new(6, 6)
flame.Rotation = NumberRange.new(0, 360)
flame.RotSpeed = NumberRange.new(-90, 90)
flame.Rate = 32
flame.LightEmission = 1
flame.LightInfluence = 0
flame.Parent = bed
lights.Parent = fortress.Tidy

kit:Destroy()
ChangeHistoryService:SetWaypoint("Pasang tenda Fortress")
