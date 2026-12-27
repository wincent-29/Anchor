--!strict
-- Alat layout yang bisa digeser user di Main Game (mode Edit, dijalankan agen). Cara pakai: vault Rojo_and_MCP_Workflow 5.
--   push(nama, force?) : Config/Plans -> Workspace.Design.<nama>. Menolak bila ada geseran yang belum ditulis ke repo.
--   pull(nama)         : geseran -> daftar perubahan yang terbaca + JSON untuk tools/design_plan.py <nama>.
-- `nama` = kunci TARGETS di bawah ("Fortress", "ThreePalms", ...). Push satu layout tidak menyentuh layout lain.
-- Saat Play geserannya langsung dipakai tanpa pull (Shared/Design/LivePlans); pull hanya supaya masuk repo & git.
-- Kontrak: Workspace.Design.<nama> > Part "Ground" (acuan letak), Folder "Blocks", "Decor", satu Folder per jenis penanda
--   (Gates, Enemy, ...), dan "Look" = model jadi yang terkunci, hanya untuk dilihat. <nama> berupa Folder, bukan Model, supaya
--   satu klik memilih satu benda.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local IslandCatalog = require(ReplicatedStorage.GameShared.IslandCatalog)
local PlanRead = require(ReplicatedStorage.Shared.Design.PlanRead)
local IslandLayout = require(ServerScriptService.GameServer.World.IslandLayout)
local WorldLabel = require(ServerScriptService.GameServer.World.WorldLabel)
local PlanParts = require(script.PlanParts)

local SEA_LEVEL = -4
local SEA_SIZE = Vector3.new(1760, 1, 5750) -- seluruh laut; dipotong per ubin karena batas satu Part 2048
local SEA_CENTER = Vector3.new(350, 0, -2545)
local SEA_TILES = 3 -- ke arah Z
local SEA_COLOR = Color3.fromRGB(92, 168, 190)
local TITLE = { Height = 125, MaxDistance = 5000, Lines = 36, Width = 215 } -- terbaca dari jauh; jangan OnTop (tidak tergambar)

local FORTRESS_MARKERS: { [string]: Color3 } = {
	Gates = Color3.fromRGB(255, 150, 60),
	Sites = Color3.fromRGB(255, 215, 80),
	Walls = Color3.fromRGB(120, 200, 255),
	Cracks = Color3.fromRGB(255, 90, 90),
	Places = Color3.fromRGB(120, 230, 130),
	Barrels = Color3.fromRGB(150, 90, 50),
}
local ISLAND_MARKERS: { [string]: Color3 } = {
	Places = Color3.fromRGB(120, 230, 130), -- Beacon
	Enemy = Color3.fromRGB(255, 90, 90),
	Tool = Color3.fromRGB(80, 170, 255),
	Container = Color3.fromRGB(150, 90, 50),
	Mark = Color3.fromRGB(255, 215, 80),
	Guard = Color3.fromRGB(110, 230, 110),
	FogSpawn = Color3.fromRGB(240, 240, 240),
	ShipEnemy = Color3.fromRGB(255, 90, 90), -- isi kapal Abandoned Harbor
	ShipBoss = Color3.fromRGB(190, 40, 40),
	ShipLoot = Color3.fromRGB(150, 90, 50),
	Landing = Color3.fromRGB(255, 140, 40), -- bala bantuan Raiders turun di sini (Distress Signal)
	Berth = Color3.fromRGB(120, 200, 255), -- tempat kapal, di laut
}

type Target = {
	Module: ModuleScript,
	Title: string, -- papan nama di atas layout
	PrefabId: string?,
	Asset: string, -- model jadi di ServerStorage.Assets
	Top: CFrame, -- pusat permukaan tanah. Fortress di (0, 0, 0): angka di Studio sama dengan angka di data
	Size: Vector3,
	Tones: { [string]: Color3 },
	Markers: { [string]: Color3 },
}

local Plans = ReplicatedStorage.Shared.Config.Plans

local function island(name: string, prefabId: string, top: CFrame): Target
	local prefab = assert(IslandCatalog.find(prefabId), `Prefab {prefabId} tidak ada di WorldConfig`)
	return {
		Title = `{IslandCatalog.groupOf(prefab)}\n{IslandCatalog.displayName(prefabId)}`,
		PrefabId = prefabId,
		Module = Plans:FindFirstChild(`{name}Plan`) :: ModuleScript,
		Asset = `Island_{prefabId}`,
		Top = top,
		Size = prefab.Size,
		Tones = IslandLayout.tones(prefabId),
		Markers = ISLAND_MARKERS,
	}
end

-- Pulau baru: satu baris di sini + IslandPlansConfig. Letak per tier: 1 di Z -420 & -620, 2 di Z -930 & -1300, 3 di Z -1840, -2560, -3280, & -4000,
-- Chained Island di Z -4720 & -5180;
-- lautnya (SEA_*) harus muat.
local TARGETS: { [string]: Target } = {
	Fortress = {
		Title = "FORTRESS",
		Module = Plans.FortressPlan,
		Asset = "Fortress",
		Top = CFrame.identity,
		Size = Config.World.Fortress.Size,
		Tones = Config.FortressLayout.Tones,
		Markers = FORTRESS_MARKERS,
	},
	ThreePalms = island("ThreePalms", "T1_Palms", CFrame.new(0, 0, -420)),
	MossyHollow = island("MossyHollow", "T1_MossyHollow", CFrame.new(230, 0, -420)),
	OldCampsite = island("OldCampsite", "T1_OldCampsite", CFrame.new(0, 0, -620)),
	VerdantGorge = island("VerdantGorge", "T1_VerdantGorge", CFrame.new(-230, 0, -420)),
	MistyPines = island("MistyPines", "T1_MistyPines", CFrame.new(230, 0, -620)),
	AmberMeadow = island("AmberMeadow", "T1_AmberMeadow", CFrame.new(-230, 0, -620)),
	ShipbreakerYard = island("ShipbreakerYard", "T2_ShipbreakerYard", CFrame.new(0, 0, -930)),
	RaiderOutpost = island("RaiderOutpost", "T2_Outpost", CFrame.new(420, 0, -930)),
	LighthousePoint = island("LighthousePoint", "T2_Lighthouse", CFrame.new(0, 0, -1300)),
	AbandonedHarbor = island("AbandonedHarbor", "T2_Harbor", CFrame.new(420, 0, -1300)),
	SailorsRest = island("SailorsRest", "T2_SailorsRest", CFrame.new(840, 0, -930)),
	SmugglersDen = island("SmugglersDen", "T2_SmugglersDen", CFrame.new(840, 0, -1300)),
	CorsairsHollow = island("CorsairsHollow", "T3_CorsairsHollow", CFrame.new(210, 0, -1840)),
	TimberfallChute = island("TimberfallChute", "T3_TimberfallChute", CFrame.new(350, 0, -2560)),
	FloodgateValley = island("FloodgateValley", "T3_FloodgateValley", CFrame.new(350, 0, -3280)),
	PinewatchFort = island("PinewatchFort", "T3_PinewatchFort", CFrame.new(350, 0, -4000)),
	Havenbrook = island("Havenbrook", "DS2_Havenbrook", CFrame.new(350, 0, -4720)),
	SignalCove = island("SignalCove", "DS1_SignalCove", CFrame.new(60, 0, -5180)),
	RedtideHold = island("RedtideHold", "DS3_RedtideHold", CFrame.new(560, 0, -5180)),
}

local function targetOf(name: string): (Target, any)
	local target = assert(TARGETS[name], `Layout "{name}" tidak dikenal`)
	return target, require(target.Module) :: any
end

local DesignTools = {}

local function folder(name: string, parent: Instance): Folder
	local result = Instance.new("Folder")
	result.Name = name
	result.Parent = parent
	return result
end

local function root(): Instance
	return Workspace:FindFirstChild("Design") or folder("Design", Workspace)
end

local function clear(name: string)
	local old = root():FindFirstChild(name)
	if old then
		old:Destroy()
	end
end

local function slab(name: string, size: Vector3, topAt: CFrame, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Locked = true -- tidak ikut terpilih saat mengklik
	part.Size = size
	part.CFrame = topAt * CFrame.new(0, -size.Y / 2, 0)
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

local function asset(name: string): Instance?
	local assets = ServerStorage:FindFirstChild("Assets")
	return assets and assets:FindFirstChild(name)
end

-- Cetakan tanaman: kit bersama (Fortress.Decor) + set khusus tema (ThemePlants).
local function decorTemplates(): { [string]: Model }
	local templates = {}
	local fortress = asset("Fortress")
	for _, holder in { fortress and fortress:FindFirstChild("Decor") or false, asset("ThemePlants") or false } do
		for _, child in if holder then (holder :: Instance):GetChildren() else {} do
			if child:IsA("Model") then
				templates[child.Name] = child
			end
		end
	end
	return templates
end

-- Model jadi di atas baloknya. Terkunci, jadi klik di Studio tetap mengenai balok di dalamnya. Balok & tanah dibuat tembus
-- pandang supaya tidak menimpa modelnya (user bisa menampilkannya: pilih isi Blocks, Transparency = 0).
local function addLook(target: Target, parent: Instance, hidden: { Instance })
	local source = asset(target.Asset)
	if not source or not source:IsA("Model") then
		return
	end
	local look = source:Clone()
	look.Name = "Look"
	for _, name in { "Decor", "Tidy" } do -- tanaman punya Folder sendiri; Tidy baru tampil setelah Beacon menyala
		local extra = look:FindFirstChild(name)
		if extra then
			extra:Destroy()
		end
	end
	look:PivotTo(target.Top)
	-- Pulau berlaguna: pantai & lagunanya melandai lewat cetakan dasar lautnya sendiri (Seabed.addFoot).
	local foot = target.PrefabId
		and Config.IslandPlans.Hollow[target.PrefabId]
		and asset(`IslandFoot_{target.PrefabId}`)
	for _, child in if foot then foot:GetChildren() else {} do
		if child:IsA("MeshPart") then
			local part = child:Clone()
			part.CFrame = target.Top * CFrame.new(0, SEA_LEVEL, 0) * child.CFrame
			part.Parent = look
		end
	end
	for _, part in look:GetDescendants() do
		if part:IsA("BasePart") then
			part.Locked = true
			part.Anchored = true
		end
	end
	look.Parent = parent
	for _, part in hidden do
		if part:IsA("BasePart") then
			part.Transparency = 1
			part.CastShadow = false
		end
	end
end

-- Kolisi pohon kecil (balok "SmallPalm*" & "Tree*") dititipkan di pohon terdekat, supaya ikut saat pohonnya digeser.
-- awalan balok -> pola nama tanamannya (pohon tema baru: tambah di Tree)
local HOSTED = {
	SmallPalm = { "Palm" },
	Tree = {
		"^AO_Canopy",
		"^AO_Palm",
		"^Mist[GS]",
		"^GorgeCanopy",
		"^GorgeSpire",
		"^GorgeVine",
		"^Pine[TYSL]",
		"^Birch[TCO]",
		"^Bog[UTE]",
		"^Redwood[GTY]",
	},
}
local function hosts(prefix: string, treeName: string): boolean
	for _, pattern in HOSTED[prefix] do
		if treeName:find(pattern) then
			return true
		end
	end
	return false
end

local function hostTrees(plan: any, parts: { BasePart }, decor: Instance)
	local host: Instance? = nil
	for index, entry in plan.Blocks do
		local prefix = entry.Name:match("^(SmallPalm)") or entry.Name:match("^(Tree)")
		if not prefix then
			continue
		end
		if entry.Name == `{prefix}Trunk` then
			host = nil
			local distance = math.huge
			for _, tree in decor:GetChildren() do
				if tree:IsA("Model") and hosts(prefix, tree.Name) then
					local offset = parts[index].Position - tree:GetPivot().Position
					local away = Vector2.new(offset.X, offset.Z).Magnitude
					if away < distance then
						host, distance = tree, away
					end
				end
			end
		end
		if host then
			parts[index].Parent = host
		end
	end
end

local function buildSea()
	clear("Sea")
	local sea = folder("Sea", root())
	local length = SEA_SIZE.Z / SEA_TILES
	for index = 1, SEA_TILES do
		local z = SEA_CENTER.Z - SEA_SIZE.Z / 2 + (index - 0.5) * length
		local size = Vector3.new(SEA_SIZE.X, SEA_SIZE.Y, length)
		slab("SeaTile", size, CFrame.new(SEA_CENTER.X, SEA_LEVEL, z), SEA_COLOR, sea)
	end
end

function DesignTools.push(name: string, force: boolean?)
	local target, plan = targetOf(name)
	local top = target.Top
	local existing = root():FindFirstChild(name)
	if existing and not force then
		local _, lines = PlanRead.compare(existing, plan)
		assert(
			#lines == 0,
			`Ada {#lines} geseran yang belum ditulis ke repo. Jalankan pull() dulu, atau push("{name}", true).`
		)
	end
	clear(name)
	buildSea()

	local design = Instance.new("Folder")
	design.Name = name
	local ground = slab("Ground", target.Size, top, Config.FortressLayout.Tones.Beach, design)
	WorldLabel.create(ground, target.Title, TITLE)
	local blocks = folder("Blocks", design)
	local parts: { BasePart } = {}
	for index, entry in plan.Blocks do
		parts[index] = PlanParts.block(top, entry, index, target.Tones)
		parts[index].Parent = blocks
	end
	for group, color in target.Markers do
		if not plan[group] then
			continue -- Guard & FogSpawn hanya ada di pulau Tipe 2 ke atas
		end
		local holder = folder(group, design)
		for id, entry in plan[group] do
			PlanParts.marker(top, group, id, entry, color).Parent = holder
		end
	end
	local templates = decorTemplates()
	local decor = folder("Decor", design)
	for index, entry in plan.Decor do
		local template = templates[entry.Name]
		if template then
			local copy = template:Clone()
			copy:ScaleTo(entry.Scale or 1)
			copy:PivotTo(PlanParts.place(top, entry, 0))
			copy:SetAttribute("Index", index)
			copy.Parent = decor
		end
	end
	local hidden = blocks:GetChildren()
	table.insert(hidden, ground)
	if target.PrefabId and Config.IslandPlans.Hollow[target.PrefabId] then
		ground.Transparency = 1 -- pulau tanpa lantai persegi: pantainya balok sendiri
	end
	addLook(target, design, hidden)
	hostTrees(plan, parts, decor)
	design:SetAttribute("HasDecor", next(templates) ~= nil)
	design:SetAttribute("PlanStamp", PlanRead.stamp(plan))
	design.Parent = root()
end

function DesignTools.pull(name: string): string
	local _, plan = targetOf(name)
	local design = root():FindFirstChild(name)
	assert(design, `{name} belum ada: jalankan push() dulu`)
	assert(
		design:GetAttribute("PlanStamp") == PlanRead.stamp(plan),
		`{name}Plan berubah sejak push terakhir: cocokkan dulu sebelum menarik geseran`
	)
	local change, lines, warnings = PlanRead.compare(design, plan)
	return table.concat({
		`PERUBAHAN ({#lines})`,
		table.concat(lines, "\n"),
		`PERINGATAN ({#warnings})`,
		table.concat(warnings, "\n"),
		"JSON",
		HttpService:JSONEncode(change),
	}, "\n")
end

return DesignTools
