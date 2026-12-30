-- Perakit Fortress (GM-25) & gerbangnya (GM-26). Dijalankan di mode Edit pada Main Game (dan design), sesudah aset
-- "FortressKit" (88299704938358) dan tanaman AO_* di PLANTS dimasukkan ke Workspace.
-- Bukan skrip game. Hasil: ServerStorage.Assets.Fortress (titik asal = pusat permukaan tanah Fort) dan
-- ServerStorage.Assets.FortAreas.<Barracks|Workshop>.<L1..L3>, ServerStorage.Assets.FortBarrel, dan
-- ServerStorage.Assets.FortGates.<Outer|Inner>.<Leaf|Broken> (titik asal = engsel bawah, daun membentang ke +X).
-- Isi Fortress: mesh tetap, Folder "Abandoned" (Ruin*, + "Skins"), dan Folder "Tidy" (Tidy* + lampu). Pergantiannya:
-- Server/World/FortRestore.
-- Mesh hanya tampilan; kolisi tetap balok FortressPlan. Lamps & Blockers: keluaran source/fortress.py
-- (FortressExtras.json), salin ulang bila skrip itu dijalankan lagi.
-- Sesudahnya jalankan generators/FortStalls.luau (tenda Blacksmith & Shipwright), karena Fortress dibuat ulang dari nol.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local GLOW = Color3.fromRGB(255, 175, 95)
-- Satu mesh acuan (pusat dari Fortress.json) cukup: letak mesh lain mengikuti letak relatif di aset.
local ANCHOR, ANCHOR_CENTER = "WallFront_FortStone", Vector3.new(0, 7.765, -62)

-- { Color, Normal, Roughness, Metalness }
local TEXTURES = {
	-- Batu, lantai, karang, & tanah memakai warna hutan (fortress_jungle_tex.py) + Normal & Roughness tekstur asalnya.
	FortStone = { 113678113034701, 130460157238761, 76207623297561 },
	FortPaving = { 76665092933479, 72140779757869, 90181298755941 },
	Rock = { 121569109222259, 94969937811970, 114637141570340 },
	Grass = { 114219759570640, 108198770368489, 102565049097012 },
	Foliage = { 76332342726409, 103939311042935, 90308220855825 },
	Sand = { 107473163571743, 85268349853635, 118798683037709 }, -- Beach_*: sama dengan pantai pulau (generators/Island.luau)
	Wood = { 91833775971644, 129307630817672, 93618611629057 },
	Metal = { 100679689115460, 77580491013174, 110872778202878, 121465050589533 },
	Plaster = { 132706073220568, 118442746912471, 86030120682443 },
	Roof = { 91113853084457, 77205758275555, 80437318584270 },
	Cloth = { 138852876533107, 89139362194766, 70922601298277 },
}
-- Warna saat terbengkalai: bahan yang sama dengan lumut jauh lebih tebal.
local WILD = { FortStone = 74412221876109, FortPaving = 116708569895260, Rock = 93553574792889 }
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
	{ -5.5, 5.3, -154, 0.85, 1 },
	{ 5.5, 5.3, -154, 0.85, 1 },
	{ -5.5, 5.3, -110, 0.85, 1 },
	{ 5.5, 5.3, -110, 0.85, 1 },
}

-- Kolisi sederhana area terbuka: { nama, pusat xyz, ukuran xyz } dari titik bangunnya.
local BLOCKERS: { { any } } = {
	{ "BarracksL1", 4.1, 3.5, -5, 1.6, 7, 1.6 },
	{ "BarracksL1", 4.1, 3.5, 1.2, 1.6, 7, 1.6 },
	{ "BarracksL1", -5.2, 2, -4.7, 1.4, 4, 5 },
	{ "BarracksL2", 2.7, 3.5, 4, 0.6, 7, 0.6 },
	{ "BarracksL2", 2.7, 3.5, 8.2, 0.6, 7, 0.6 },
	{ "BarracksL2", 5.8, 3.5, 4, 0.6, 7, 0.6 },
	{ "BarracksL2", 5.8, 3.5, 8.2, 0.6, 7, 0.6 },
	{ "BarracksL2", 4.65, 1.5, 6.15, 2.5, 3, 3.9 },
	{ "BarracksL2", -4.7, 2.7, 6.75, 3, 5.4, 2.9 },
	{ "BarracksL3", -5.7, 5, -8.1, 0.6, 10, 0.6 },
	{ "BarracksL3", -5.35, 2.2, 3.05, 1.1, 4.4, 3.9 },
	{ "BarracksL3", 5.2, 2.7, -2, 1.6, 5.4, 1.4 },
	{ "WorkshopL1", -4.45, 1.55, -4.5, 2.7, 3.1, 5.4 },
	{ "WorkshopL1", 4.35, 1.5, 4.8, 3.7, 3, 6.2 },
	{ "WorkshopL2", 4.35, 2, -4.6, 3.5, 4, 3.2 },
	{ "WorkshopL2", -4.5, 1.4, 4.2, 3, 2.8, 4.4 },
	{ "WorkshopL3", -5, 5.5, 7.6, 2, 11, 1.8 },
}

-- Cetakan tanaman; letak tiap salinannya di Plans/FortressPlan.Decor (dipasang World/FortressLayout).
local PLANTS = { "AO_TropicalBush", "AO_PalmTall", "AO_PalmTwin", "AO_CanopyTree" }
-- Pusat tiap mesh tanaman dari pangkalnya (sama dengan prefab di Lobby).
local PLANT_PARTS = {
	Palm_TrunkAndCoconuts = Vector3.new(0.85, 10.29, 0),
	Palm_Fronds = Vector3.new(-0.65, 20.843, 0.205),
	PalmTwin_Trunks = Vector3.new(0, 8.587, 0),
	PalmTwin_Fronds = Vector3.new(-1.063, 15.687, 1.068),
	Bush_LeavesAndFlowers = Vector3.new(-0.227, 2.314, -0.338),
	Bush_FoliageCore = Vector3.new(0, 1.589, 0),
	Tree_TrunkAndBranches = Vector3.new(-0.3, 10.095, -0.08),
	Tree_FoliageCore = Vector3.new(-0.635, 19.475, 0.1),
	Tree_LeafBranches = Vector3.new(-0.445, 19.06, -0.64),
}

local LEAVES = { Palm_Fronds = true, PalmTwin_Fronds = true, Bush_LeavesAndFlowers = true, Tree_LeafBranches = true }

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

local function skin(material: string, color: number?): SurfaceAppearance
	local maps = TEXTURES[material]
	local surface = Instance.new("SurfaceAppearance")
	surface.ColorMap = `rbxassetid://{color or maps[1]}`
	surface.NormalMap = `rbxassetid://{maps[2]}`
	surface.RoughnessMap = `rbxassetid://{maps[3]}`
	if maps[4] then
		surface.MetalnessMap = `rbxassetid://{maps[4]}`
	end
	return surface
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
	local surface = skin(material)
	if material == "Foliage" then
		part.DoubleSided = true
		surface.AlphaMode = Enum.AlphaMode.Transparency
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
			light.Brightness = 0.35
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
local areas = Instance.new("Folder")
areas.Name = "FortAreas"
local barrel = newModel("FortBarrel")
origin(barrel, "Root")
local decor = newModel("Decor", fortress)
local function version(name: string): Folder
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = fortress
	return folder
end
local abandoned, tidy = version("Abandoned"), version("Tidy")
local skins = Instance.new("Folder")
skins.Name = "Skins"
skins.Parent = abandoned
for material, color in WILD do
	local surface = skin(material, color)
	surface.Name = material
	surface.Parent = skins
end

local function child(parent: Instance, name: string, root: string): Model
	local model = parent:FindFirstChild(name) :: Model?
	if not model then
		model = newModel(name, parent)
		origin(model :: Model, root)
	end
	return model :: Model
end

for _, source in kit:GetDescendants() do
	if source:IsA("MeshPart") then
		local kind, broken = source.Name:match("^Leaf(%u%l+)(%a*)_")
		local area, level = source.Name:match("^Yard(%a+)(L%d)_")
		local plant = source.Name:match("^(Plant%a+)_")
		if kind then
			local group = gates:FindFirstChild(kind) or newModel(kind, gates)
			mesh(source, child(group, if broken == "Broken" then "Broken" else "Leaf", "Hinge"))
		elseif area then
			mesh(source, child(areas:FindFirstChild(area) or newModel(area, areas), level, "Root"))
		elseif plant then
			mesh(source, child(decor, plant, "Root"))
		elseif source.Name:match("^FortBarrel_") then
			mesh(source, barrel)
		elseif source.Name:match("^Ruin") then
			mesh(source, abandoned)
		elseif source.Name:match("^Tidy") then
			mesh(source, tidy)
		else
			mesh(source, fortress)
		end
	end
end
for _, box in BLOCKERS do
	local area, level = box[1]:match("^(%a+)(L%d)$")
	local blocker = Instance.new("Part")
	blocker.Name = "Blocker"
	blocker.Anchored = true
	blocker.Transparency = 1
	blocker.CastShadow = false
	blocker.Size = Vector3.new(box[5], box[6], box[7])
	blocker.CFrame = CFrame.new(box[2], box[3], box[4])
	blocker.Parent = child(areas:FindFirstChild(area) :: Instance, level, "Root")
end
addLamps(newModel("Lights", tidy))
addDecor(decor)

local assets = ServerStorage.Assets
for _, item in { fortress, gates, areas, barrel } :: { Instance } do
	local old = assets:FindFirstChild(item.Name)
	if old then
		old:Destroy()
	end
	item.Parent = assets
end
kit:Destroy()
for _, name in PLANTS do
	pick(name):Destroy()
end
ChangeHistoryService:SetWaypoint("Pasang Fortress")
