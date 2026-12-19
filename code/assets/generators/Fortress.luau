-- Perakit Fortress (GM-25) & gerbangnya (GM-26). Dijalankan di mode Edit pada Main Game (dan design), sesudah aset
-- "FortressKit" (94744393501873) dan AO_PalmTall / AO_PalmTwin / AO_TropicalBush dimasukkan ke Workspace.
-- Bukan skrip game. Hasil: ServerStorage.Assets.Fortress (titik asal = pusat permukaan tanah Fort) dan
-- ServerStorage.Assets.FortGates.<Outer|Inner>.<Leaf|Broken> (titik asal = engsel bawah, daun membentang ke +X).
-- Mesh hanya tampilan; kolisi tetap balok FortressPlan. Lamps: keluaran source/fortress.py
-- (FortressExtras.json), salin ulang bila skrip itu dijalankan lagi.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local STONE_TINT = Color3.fromRGB(255, 248, 234)
local GLOW = Color3.fromRGB(255, 175, 95)
-- Satu mesh acuan (pusat dari Fortress.json) cukup: letak mesh lain mengikuti letak relatif di aset.
local ANCHOR, ANCHOR_CENTER = "WallFront_Wood", Vector3.new(0, 12.7, -66.5)

-- { Color, Normal, Roughness, Metalness }
local TEXTURES = {
	FortStone = { 117434601844679, 130460157238761, 76207623297561 },
	FortPaving = { 105101285326581, 72140779757869, 90181298755941 },
	Rock = { 100250709840703, 94969937811970, 114637141570340 },
	Grass = { 96724590523996, 108198770368489, 102565049097012 },
	Sand = { 87541085824770, 100047097317076, 126387264551243 },
	Wood = { 91833775971644, 129307630817672, 93618611629057 },
	Metal = { 100679689115460, 77580491013174, 110872778202878, 121465050589533 },
	Plaster = { 132706073220568, 118442746912471, 86030120682443 },
	Roof = { 91113853084457, 77205758275555, 80437318584270 },
	Cloth = { 138852876533107, 89139362194766, 70922601298277 },
}
-- Kulit tipis yang membungkus balok layout.
local SKIN = { FortStone = true, FortPaving = true, Plaster = true, Sand = true, Rock = true }

-- { x, y, z pusat kaca, skala, 1 = diberi PointLight }
local LAMPS = {
	{ -8.1, 9.1, -68.2, 0.85, 1 },
	{ 8.1, 9.1, -68.2, 0.85, 1 },
	{ -8.1, 9.1, -55.8, 0.85, 0 },
	{ 8.1, 9.1, -55.8, 0.85, 0 },
	{ 66.2, 9.1, -38.1, 0.85, 1 },
	{ 66.2, 9.1, -21.9, 0.85, 1 },
	{ 53.8, 9.1, -38.1, 0.85, 0 },
	{ 53.8, 9.1, -21.9, 0.85, 0 },
	{ -66.2, 9.1, 32.1, 0.85, 1 },
	{ -66.2, 9.1, 15.9, 0.85, 1 },
	{ -53.8, 9.1, 32.1, 0.85, 0 },
	{ -53.8, 9.1, 15.9, 0.85, 0 },
	{ -8.6, 18.1, -21.2, 0.85, 1 },
	{ 8.6, 18.1, -21.2, 0.85, 1 },
	{ -7.1, 30.1, 11.8, 0.85, 1 },
	{ 7.1, 30.1, 11.8, 0.85, 1 },
	{ -15.5, 29.8, 24, 0.85, 1 },
	{ 15.5, 29.8, 24, 0.85, 1 },
	{ -30.4, 5.3, -46, 0.6, 1 },
	{ 30.4, 5.3, -46, 0.6, 1 },
	{ 37.7, 17.9, 14.1, 0.7, 1 },
	{ -30.3, 17.9, 17.1, 0.7, 1 },
	{ -23.3, 18.9, -7.4, 0.7, 1 },
	{ -5.5, 5.3, -154, 0.85, 1 },
	{ 5.5, 5.3, -154, 0.85, 1 },
	{ -5.5, 5.3, -110, 0.85, 1 },
	{ 5.5, 5.3, -110, 0.85, 1 },
}

-- Cetakan tanaman; letak tiap salinannya di Plans/FortressPlan.Decor (dipasang World/FortressLayout).
local PLANTS = { "AO_TropicalBush", "AO_PalmTall", "AO_PalmTwin" }
-- Pusat tiap mesh tanaman dari pangkalnya (sama dengan prefab di Lobby).
local PLANT_PARTS = {
	Palm_TrunkAndCoconuts = Vector3.new(0.85, 10.29, 0),
	Palm_Fronds = Vector3.new(-0.65, 20.843, 0.205),
	PalmTwin_Trunks = Vector3.new(0, 8.587, 0),
	PalmTwin_Fronds = Vector3.new(-1.063, 15.687, 1.068),
	Bush_LeavesAndFlowers = Vector3.new(-0.227, 2.314, -0.338),
	Bush_FoliageCore = Vector3.new(0, 1.589, 0),
}

local LEAVES = { Palm_Fronds = true, PalmTwin_Fronds = true, Bush_LeavesAndFlowers = true }

local function pick(name: string): Instance
	return assert(workspace:FindFirstChild(name), `Masukkan aset {name} ke Workspace dulu`)
end

local kit = pick("FortressKit")
local anchor = kit:FindFirstChild(ANCHOR, true) :: MeshPart
local toFort = CFrame.new(ANCHOR_CENTER) * FLIP * anchor.CFrame:Inverse()

local function passive(part: BasePart)
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
end

local function newModel(name: string, parent: Instance?): Model
	local model = Instance.new("Model")
	model.Name = name
	model.Parent = parent
	return model
end

-- Titik asal tak terlihat sebagai PrimaryPart.
local function origin(model: Model, name: string): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = Vector3.one * 0.2
	part.Transparency = 1
	part.CFrame = CFrame.identity
	passive(part)
	part.Parent = model
	model.PrimaryPart = part
	return part
end

local function mesh(source: MeshPart, parent: Instance)
	local part = source:Clone()
	local group, material = source.Name:match("^(.-)_(%w+)$")
	part.CFrame = toFort * source.CFrame
	passive(part)
	part.CastShadow = material ~= "Sand"
	part.DoubleSided = false
	if SKIN[material] then
		part.RenderFidelity = Enum.RenderFidelity.Precise -- kulit tipis: penyederhanaan jarak jauh menembus intinya
	end
	-- Atap bangunan padat supaya pemain yang melompat ke sana tidak berdiri di dalamnya.
	if material == "Roof" and group:match("Top$") and group ~= "KeepTop" then
		part.CollisionFidelity = Enum.CollisionFidelity.Hull
		part.CanCollide, part.CanQuery = true, true
	else
		part.CollisionFidelity = Enum.CollisionFidelity.Box
	end
	part.Color = Color3.new(1, 1, 1)
	local old = part:FindFirstChildOfClass("SurfaceAppearance")
	if old then
		old:Destroy()
	end
	local maps = TEXTURES[material]
	local surface = Instance.new("SurfaceAppearance")
	surface.ColorMap = `rbxassetid://{maps[1]}`
	surface.NormalMap = `rbxassetid://{maps[2]}`
	surface.RoughnessMap = `rbxassetid://{maps[3]}`
	if maps[4] then
		surface.MetalnessMap = `rbxassetid://{maps[4]}`
	end
	if material == "Rock" or material == "FortStone" then
		surface.Color = STONE_TINT
	end
	surface.Parent = part
	part.Parent = parent
end

local function addLamps(parent: Instance)
	for _, lamp in LAMPS do
		local glass = Instance.new("Part")
		glass.Name = "Lantern"
		glass.Material = Enum.Material.Neon
		glass.Color = Color3.fromRGB(255, 195, 130)
		glass.Size = Vector3.new(0.75, 1.15, 0.75) * lamp[4]
		glass.CFrame = CFrame.new(lamp[1], lamp[2], lamp[3])
		glass.CastShadow = false
		passive(glass)
		if lamp[5] == 1 then
			local light = Instance.new("PointLight")
			light.Color = GLOW
			light.Range = 14
			light.Brightness = 0.5
			light.Parent = glass
		end
		glass.Parent = parent
	end
end

local function addDecor(parent: Instance)
	for _, name in PLANTS do
		local copy = newModel(name)
		origin(copy, "Root")
		for _, source in pick(name):GetDescendants() do
			if source:IsA("MeshPart") then
				local part = source:Clone()
				part.CFrame = CFrame.new(PLANT_PARTS[part.Name])
				passive(part)
				-- Aset mentah datang tanpa ini: tepi daun jadi putih dan daun hilang dari sisi belakang.
				if LEAVES[part.Name] then
					part.DoubleSided = true
					local surface = part:FindFirstChildOfClass("SurfaceAppearance") :: SurfaceAppearance
					surface.AlphaMode = Enum.AlphaMode.Transparency
				end
				part.Parent = copy
			end
		end
		copy.Parent = parent
	end
end

local fortress = newModel("Fortress")
origin(fortress, "Origin")
local gates = Instance.new("Folder")
gates.Name = "FortGates"
for _, source in kit:GetDescendants() do
	if source:IsA("MeshPart") then
		local kind, broken = source.Name:match("^Leaf(%u%l+)(%a*)_")
		if kind then
			local group = gates:FindFirstChild(kind) or newModel(kind, gates)
			local name = if broken == "Broken" then "Broken" else "Leaf"
			local leaf = group:FindFirstChild(name)
			if not leaf then
				leaf = newModel(name, group)
				origin(leaf, "Hinge")
			end
			mesh(source, leaf)
		else
			mesh(source, fortress)
		end
	end
end
addLamps(newModel("Lights", fortress))
addDecor(newModel("Decor", fortress))

local assets = ServerStorage.Assets
for _, item in { fortress, gates } :: { Instance } do
	local old = assets:FindFirstChild(item.Name)
	if old then
		old:Destroy()
	end
	item.Parent = assets
end
for _, name in { "FortressKit", "AO_PalmTall", "AO_PalmTwin", "AO_TropicalBush" } do
	pick(name):Destroy()
end
ChangeHistoryService:SetWaypoint("Pasang Fortress")
