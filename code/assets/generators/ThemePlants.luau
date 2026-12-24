-- Perakit set tanaman tema (Hutan Berkabut: source/mist_forest.py, Ngarai Hijau: source/gorge_forest.py). Dijalankan di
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
