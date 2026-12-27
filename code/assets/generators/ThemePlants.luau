-- Perakit set tanaman tema (Hutan Berkabut: source/mist_forest.py, Ngarai Hijau: source/gorge_forest.py,
-- Pine Forest: source/pine_forest.py + pine_stump.py, Birch Meadow: source/birch_meadow.py, Bog: source/bog_plants.py,
-- Hutan Redwood: source/redwood_forest.py). Dijalankan di
-- mode Edit pada Main Game, sesudah aset satu set
-- dimasukkan ke Workspace dengan nama "PlantKit". Bukan skrip game.
-- Hasil: ServerStorage.Assets.ThemePlants.<MistGiant, GorgeCanopy, ...>, pangkal tiap tanaman di titik asalnya.
-- CENTERS = pusat mesh dari pangkalnya (angka UKURAN yang dicetak skrip model).

local ServerStorage = game:GetService("ServerStorage")

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local CENTERS = {
	MistGiant_MistBark = Vector3.new(-0.0771, 14.1385, 0.5621),
	MistGiant_MistLeaf = Vector3.new(0.1153, 18.5541, -0.6706),
	MistStilt_MistBark = Vector3.new(1.2247, 8.9558, 0.1283),
	MistStilt_MistLeaf = Vector3.new(3.7957, 14.3539, 1.1894),
	MistSnag_MistBark = Vector3.new(0.2587, 10.7351, -0.0225),
	MistSnag_MistLeaf = Vector3.new(0.1319, 9.9997, -1.0941),
	MistFern_MistLeaf = Vector3.new(0.3233, 0.8284, -0.2955),
	MistMushroom_MistLeaf = Vector3.new(0.3111, 1.9906, -0.144),
	MistMoss_MistLeaf = Vector3.new(0.3309, 0.5596, 0.1161),
	GorgeCanopy_GorgeBark = Vector3.new(0.1791, 10.1751, 0.2788),
	GorgeCanopy_GorgeLeaf = Vector3.new(0.1495, 23.2182, 0.3292),
	GorgeSpire_GorgeBark = Vector3.new(0.098, 15.8072, -0.0317),
	GorgeSpire_GorgeLeaf = Vector3.new(0.066, 28.4074, 0.2984),
	GorgeVine_GorgeBark = Vector3.new(4.4226, 9.1377, -1.1916),
	GorgeVine_GorgeLeaf = Vector3.new(4.0933, 11.672, -1.7755),
	GorgeTreeFern_GorgeBark = Vector3.new(0.6544, 0.184, 0.313),
	GorgeTreeFern_GorgeLeaf = Vector3.new(0.063, 2.6326, 0.0736),
	GorgeTaro_GorgeLeaf = Vector3.new(0.1389, 1.9256, -0.158),
	GorgeBush_GorgeLeaf = Vector3.new(0.0703, 1.8639, -0.2503),
	PineTall_PineBark = Vector3.new(0.4509, 16.3117, -0.1015),
	PineTall_PineLeaf = Vector3.new(0.1059, 24.4168, -0.05),
	PineTwin_PineBark = Vector3.new(-0.2486, 13.055, -0.0862),
	PineTwin_PineLeaf = Vector3.new(-0.1667, 19.3777, 0.1405),
	PineYoung_PineBark = Vector3.new(0.0119, 8.0861, 0.2114),
	PineYoung_PineLeaf = Vector3.new(0.0572, 9.3593, 0.1504),
	PineBerry_PineLeaf = Vector3.new(0.2704, 0.6908, -0.3658),
	PineGrass_PineLeaf = Vector3.new(0.3438, 1.7435, -0.5499),
	PineLog_PineBark = Vector3.new(0.307, 1.811, -0.5096),
	PineLog_PineLeaf = Vector3.new(0.307, 1.1708, 0.2288),
	PineStump_PineBark = Vector3.new(0.1243, 0.9806, 0.0946),
	PineStump_PineLeaf = Vector3.new(-0.4001, 1.2142, 0.204),
	PineStumpOld_PineBark = Vector3.new(-0.1293, 1.5514, -0.1807),
	PineStumpOld_PineLeaf = Vector3.new(-0.1755, 1.5602, -0.1006),
	BirchClump_BirchBark = Vector3.new(0.0126, 8.5142, 1.0314),
	BirchClump_BirchLeaf = Vector3.new(0.2096, 11.79, 1.2634),
	BirchFlower_BirchLeaf = Vector3.new(-0.1853, 1.348, 0.0993),
	BirchGrass_BirchLeaf = Vector3.new(0.4933, 1.6965, 0.122),
	BirchOak_BirchBark = Vector3.new(0.5573, 6.3914, -0.2175),
	BirchOak_BirchLeaf = Vector3.new(0.7649, 10.3267, -0.1376),
	BirchShrub_BirchBark = Vector3.new(-1.113, 1.1949, 0.2751),
	BirchShrub_BirchLeaf = Vector3.new(-0.3096, 2.2389, -0.0106),
	BirchTall_BirchBark = Vector3.new(0.3224, 11.3397, 0.129),
	BirchTall_BirchLeaf = Vector3.new(0.3423, 16.5791, 0.1555),
	RedwoodGiant_RedwoodBark = Vector3.new(-0.2063, 118.56, 2.8612),
	RedwoodGiant_RedwoodLeaf = Vector3.new(-3.2792, 172.0556, 6.8075),
	RedwoodTall_RedwoodBark = Vector3.new(-0.8381, 81.51, -0.7271),
	RedwoodTall_RedwoodLeaf = Vector3.new(-2.4169, 116.4525, -0.7451),
	RedwoodYoung_RedwoodBark = Vector3.new(-0.2192, 35.2506, -0.0599),
	RedwoodYoung_RedwoodLeaf = Vector3.new(-0.3027, 43.6017, -0.9999),
	RedwoodFern_RedwoodLeaf = Vector3.new(0.2277, 0.4841, 0.0506),
	RedwoodHuckle_RedwoodLeaf = Vector3.new(0.2704, 0.6908, -0.3658),
	RedwoodSorrel_RedwoodLeaf = Vector3.new(0.352, 0.3956, -0.4534),
	BogElder_BogBark = Vector3.new(0.3495, 11.4656, -0.7084),
	BogElder_BogLeaf = Vector3.new(0.4847, 12.874, -0.6655),
	BogFern_BogLeaf = Vector3.new(0.1761, 1.1086, -0.1549),
	BogLily_BogLeaf = Vector3.new(0.1207, 0.3643, 0.1668),
	BogLog_BogBark = Vector3.new(0.2201, 2.3485, 0.0228),
	BogLog_BogLeaf = Vector3.new(-0.0228, 2.1775, 0.5513),
	BogMoss_BogLeaf = Vector3.new(-0.0105, 0.5273, 0.0496),
	BogPitcher_BogLeaf = Vector3.new(0.0791, 1.6682, 0.0309),
	BogReed_BogLeaf = Vector3.new(0.4204, 2.4769, -0.3348),
	BogTwin_BogBark = Vector3.new(0.5775, 3.5298, -0.1258),
	BogTwin_BogLeaf = Vector3.new(0.4447, 6.806, -0.2779),
	BogUmbrella_BogBark = Vector3.new(0.3591, 5.1448, -0.6004),
	BogUmbrella_BogLeaf = Vector3.new(0.2886, 9.9145, -0.4995),
}

local kit = assert(workspace:FindFirstChild("PlantKit"), "Masukkan aset PlantKit ke Workspace dulu")

local function model(name: string, parent: Instance): Model
	local result = Instance.new("Model")
	result.Name = name
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one * 0.2
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
	root.CFrame = CFrame.identity
	root.Parent = result
	result.PrimaryPart = root
	result.Parent = parent
	return result
end

local plants = ServerStorage.Assets:FindFirstChild("ThemePlants") or model("ThemePlants", ServerStorage.Assets)
local built = {}
for _, source in kit:GetDescendants() do
	local center = source:IsA("MeshPart") and CENTERS[source.Name]
	if not center then
		continue
	end
	local name = source.Name:match("^(%a+)_")
	if not built[name] then
		local old = plants:FindFirstChild(name)
		if old then
			old:Destroy()
		end
		built[name] = model(name, plants)
	end
	local part = source:Clone()
	part.CFrame = CFrame.new(center) * FLIP
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	surface.MetalnessMap = ""
	if source.Name:find("Leaf") then
		part.DoubleSided = true
		surface.AlphaMode = Enum.AlphaMode.Transparency
	end
	part.Parent = built[name]
end
kit:Destroy()
