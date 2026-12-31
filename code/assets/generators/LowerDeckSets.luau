-- Perakit layar, sulur haluan, & Livery semua set untuk Tradewind & Sovereign. Dijalankan di mode Edit di Main Game sesudah aset
-- "LowerDeckSet_<set>" dimasukkan ke Workspace; yang ada saja yang dirakit. Bukan skrip game. Bentuk: source/ship_sets_merge.py.
-- Menambah Model "<ShipId>" ke folder komponen yang sudah ada (ShipSet.luau & ShipLivery.luau). Kontrak: World/ShipParts.

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)
local CENTERS = {
	ironbound = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 3.442, -16.742),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 4.299, -21.113),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	navalbrass = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 6.708, -4.955),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 8.024, -5.886),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	gilded = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 6.165, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 8.024, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 26.455, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 32.542, 8.596),
	},
	marlin = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.338, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.404, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	turtle = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.517, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.607, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	ram = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.512, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.601, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	shark = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.338, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.404, -5.601),
		SailT_Flag = Vector3.new(0.002, 23.594, 7.208),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0.002, 30.313, 8.638),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	eagle = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0.004, 5.656, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(-0.001, 6.782, -5.601),
		SailT_Flag = Vector3.new(-0.001, 23.723, 7.208),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.801, -3.181),
		SailV_Flag = Vector3.new(-0.001, 30.423, 8.639),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.781, 8.596),
		ScrollT_Paint = Vector3.new(0, -0.974, 2.133),
		ScrollV_Paint = Vector3.new(0, -0.972, 2.131),
	},
	lion = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.37, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.436, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
}
-- </DATA>

-- Asset = ID model. Figurehead: patungnya disalin dari kapal awal, sulurnya khusus kapal ini. Tint = sama dengan ShipLivery.luau.
local SETS = {
	ironbound = {
		Asset = "128676498318266",
		Sail = "ReinforcedSail",
		Livery = "IronboundLivery",
		Tint = Color3.fromRGB(215, 175, 135),
	},
	navalbrass = { Asset = "93793386947484", Sail = "NavalSail", Livery = "NavalBrassLivery" },
	gilded = { Asset = "73406678131831", Sail = "GildedSail", Livery = "GildedLivery" },
	marlin = {
		Asset = "140365431600329",
		Sail = "MarlinSail",
		Livery = "MarlinLivery",
		Figurehead = "MarlinFigurehead",
		Tint = Color3.fromRGB(235, 200, 165),
	},
	turtle = {
		Asset = "105677316934349",
		Sail = "IronshellSail",
		Livery = "IronshellLivery",
		Figurehead = "IronshellFigurehead",
	},
	ram = {
		Asset = "104146042393734",
		Sail = "RamhornSail",
		Livery = "RamhornLivery",
		Figurehead = "RamhornFigurehead",
	},
	shark = {
		Asset = "130809702378428",
		Sail = "ReefsharkSail",
		Livery = "ReefsharkLivery",
		Figurehead = "ReefsharkFigurehead",
	},
	eagle = {
		Asset = "114721488276531",
		Sail = "SeaEagleSail",
		Livery = "SeaEagleLivery",
		Figurehead = "SeaEagleFigurehead",
	},
	lion = {
		Asset = "123114182503026",
		Sail = "LionheartSail",
		Livery = "LionheartLivery",
		Figurehead = "LionheartFigurehead",
	},
}
local SHIPS = { T = "Tradewind", V = "Sovereign" }
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat

local components = ServerStorage.Assets.ShipComponents

-- Model berpivot di titik slot, menggantikan versi lamanya di folder komponen.
local function install(folderName: string, shipId: string, parts: { BasePart })
	local folder = assert(components:FindFirstChild(folderName), folderName)
	local old = folder:FindFirstChild(shipId)
	if old then
		old:Destroy()
	end
	local model = Instance.new("Model")
	model.Name = shipId
	for _, part in parts do
		part.Parent = model
	end
	parts[1].PivotOffset = parts[1].CFrame:Inverse()
	model.PrimaryPart = parts[1]
	model.Parent = folder
end

for set, info in SETS do
	local kit = workspace:FindFirstChild(`LowerDeckSet_{set}`)
	if not kit then
		continue
	end
	local function mesh(name: string, rename: string?): MeshPart
		local part = assert(kit:FindFirstChild(name, true), name):Clone() :: MeshPart
		part.Name = rename or name
		part.CFrame = CFrame.new(CENTERS[set][name]) * FLIP
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Massless = true
		part.Anchored = false
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		if surface then
			surface.MetalnessMap = "" -- importir mengisinya putih; sesudahnya tekstur butuh ±1-5 menit untuk muncul (BUG-012)
			if name:match("_Trim$") and info.Tint then
				surface.Color = info.Tint
			end
		end
		if name:match("_Flag$") or name:match("_Jib$") then
			part.CastShadow = false -- kain tipis membayangi dirinya sendiri
		end
		return part
	end
	for key, shipId in SHIPS do
		install(info.Sail, shipId, { mesh(`Sail{key}_Paint`), mesh(`Sail{key}_Flag`), mesh(`Sail{key}_Jib`) })
		install(info.Livery, shipId, { mesh(`Livery{key}_Hull`, "LiveryHull"), mesh(`Livery{key}_Trim`, "LiveryTrim") })
		if info.Figurehead then
			local statue = components[info.Figurehead].StarterShip.Figurehead_Paint:Clone()
			local starter = components[info.Figurehead].StarterShip
			statue.CFrame = starter:GetPivot():ToObjectSpace(statue.CFrame)
			install(info.Figurehead, shipId, { statue, mesh(`Scroll{key}_Paint`) })
		end
	end
	kit:Destroy()
end
ChangeHistoryService:SetWaypoint("Pasang set kapal berdek bawah")
