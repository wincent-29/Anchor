--!strict
-- Alat layout yang bisa digeser user di Main Game (mode Edit, dijalankan agen). Cara pakai: vault Rojo_and_MCP_Workflow 5.
--   push(nama, force?) : Config/Plans -> Workspace.Design.<nama>. Menolak bila ada geseran yang belum ditulis ke repo.
--   pull(nama)         : geseran -> daftar perubahan yang terbaca + JSON untuk tools/design_plan.py <nama>.
-- `nama` = kunci TARGETS di bawah ("Fortress", "ThreePalms", ...). Push satu layout tidak menyentuh layout lain.
-- Saat Play geserannya langsung dipakai tanpa pull (Shared/Design/LivePlans); pull hanya supaya masuk repo & git.
-- Kontrak: Workspace.Design.<nama> > Part "Ground" (acuan letak), Folder "Blocks", "Decor", satu Folder per jenis penanda
--   (Gates, Enemy, ...), dan "Look" = model jadi yang terkunci, hanya untuk dilihat. <nama> berupa Folder, bukan Model, supaya
--   satu klik memilih satu benda. Pulau berpotongan: isi Blocks = Model per potongan (balok tembus pandang + mesh "Skin").

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local PlanRead = require(ReplicatedStorage.Shared.Design.PlanRead)
local PieceParts = require(ServerScriptService.GameServer.World.PieceParts)
local WorldLabel = require(ServerScriptService.GameServer.World.WorldLabel)
local PlanParts = require(script.PlanParts)

local SEA_LEVEL = -4
local SEA_SIZE = Vector3.new(700, 1, 1000)
local SEA_CENTER = Vector3.new(0, 0, -200)
local SEA_COLOR = Color3.fromRGB(92, 168, 190)
local TITLE = { Height = 95, MaxDistance = 2000, Lines = 4 }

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
}

type Target = {
	Module: ModuleScript,
	Asset: string, -- model jadi di ServerStorage.Assets
	Top: CFrame, -- pusat permukaan tanah. Fortress di (0, 0, 0): angka di Studio sama dengan angka di data
	Size: Vector3,
	Tones: { [string]: Color3 },
	Markers: { [string]: Color3 },
}

local Plans = ReplicatedStorage.Shared.Config.Plans

local function prefabSize(prefabId: string): Vector3
	for _, pool in Config.World.Map.Prefabs do
		for _, prefab in pool do
			if prefab.Id == prefabId then
				return prefab.Size
			end
		end
	end
	error(`Prefab {prefabId} tidak ada di WorldConfig`)
end

local function island(name: string, prefabId: string, top: CFrame): Target
	return {
		Module = Plans:FindFirstChild(`{name}Plan`) :: ModuleScript,
		Asset = `Island_{prefabId}`,
		Top = top,
		Size = prefabSize(prefabId),
		Tones = Config.IslandPlans.Tones,
		Markers = ISLAND_MARKERS,
	}
end

-- Pulau baru: satu baris di sini (deret Z -420) + IslandPlansConfig.
local TARGETS: { [string]: Target } = {
	Fortress = {
		Module = Plans.FortressPlan,
		Asset = "Fortress",
		Top = CFrame.identity,
		Size = Config.World.Fortress.Size,
		Tones = Config.FortressLayout.Tones,
		Markers = FORTRESS_MARKERS,
	},
	ThreePalms = island("ThreePalms", "T1_Palms", CFrame.new(0, 0, -420)),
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

-- Cetakan tanaman bersama (dipakai Fortress & semua pulau).
local function decorTemplates(): { [string]: Model }
	local templates = {}
	local fortress = asset("Fortress")
	local decor = fortress and fortress:FindFirstChild("Decor")
	if decor then
		for _, child in decor:GetChildren() do
			templates[child.Name] = child :: Model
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
	-- Tanaman & potongan punya Folder sendiri; Tidy baru tampil setelah Beacon menyala.
	for _, name in { "Decor", "Tidy", "Pieces" } do
		local extra = look:FindFirstChild(name)
		if extra then
			extra:Destroy()
		end
	end
	look:PivotTo(target.Top)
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

local function flatDistance(a: BasePart, b: Vector3): number
	return ((a.Position - b) * Vector3.new(1, 0, 1)).Magnitude
end

-- Balok + meshnya dalam satu Model, jadi satu klik menggeser keduanya. Ruas pohon ikut balok utamanya yang terdekat.
local function groupPieces(plan: any, parts: { BasePart }, pieces: Instance, parent: Instance)
	local groups: { [string]: { Model } } = {}
	for index, entry in plan.Blocks do
		local piece = entry.Piece and pieces:FindFirstChild(entry.Piece)
		if piece and piece:GetAttribute("Anchor") == entry.Name then
			local group = Instance.new("Model")
			group.Name = entry.Name
			parts[index].Parent = group
			group.PrimaryPart = parts[index]
			PieceParts.attach(pieces, entry, parts[index], group)
			for _, mesh in group:GetChildren() do
				if mesh:IsA("MeshPart") then
					mesh:SetAttribute("Skin", true)
				end
			end
			group.Parent = parent
			groups[entry.Piece] = groups[entry.Piece] or {}
			table.insert(groups[entry.Piece], group)
		end
	end
	for index, entry in plan.Blocks do
		local part = parts[index]
		local best, distance = nil, math.huge
		for _, group in groups[entry.Piece or ""] or {} do
			local away = flatDistance(part, (group.PrimaryPart :: BasePart).Position)
			if away < distance then
				best, distance = group, away
			end
		end
		if best then
			part.Parent = best
		end
	end
end

-- Kolisi palem kecil (balok "SmallPalm*") dititipkan di pohon terdekat, supaya ikut saat pohonnya digeser.
local function hostSmallPalms(plan: any, parts: { BasePart }, decor: Instance)
	local host: Instance? = nil
	for index, entry in plan.Blocks do
		if entry.Name == "SmallPalmTrunk" then
			local distance = math.huge
			for _, tree in decor:GetChildren() do
				if tree:IsA("Model") and tree.Name:find("Palm") then
					local away = flatDistance(parts[index], tree:GetPivot().Position)
					if away < distance then
						host, distance = tree, away
					end
				end
			end
		end
		if host and entry.Name:find("^SmallPalm") then
			parts[index].Parent = host
		end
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
	clear("Sea")
	slab("Sea", SEA_SIZE, CFrame.new(SEA_CENTER + Vector3.new(0, SEA_LEVEL, 0)), SEA_COLOR, root())

	local design = Instance.new("Folder")
	design.Name = name
	local ground = slab("Ground", target.Size, top, Config.FortressLayout.Tones.Beach, design)
	WorldLabel.create(ground, `{name} Layout (edit here)`, TITLE)
	local blocks = folder("Blocks", design)
	local parts: { BasePart } = {}
	for index, entry in plan.Blocks do
		parts[index] = PlanParts.block(top, entry, index, target.Tones)
		parts[index].Parent = blocks
	end
	for group, color in target.Markers do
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
	local source = asset(target.Asset)
	local pieces = source and source:FindFirstChild("Pieces")
	local hidden: { Instance } = { ground }
	for index, entry in plan.Blocks do
		-- Balok tambahan user tidak punya potongan: tetap terlihat polos.
		if not pieces or entry.Piece or Config.IslandPlans.Core.Hidden[entry.Name] then
			table.insert(hidden, parts[index])
		end
	end
	if pieces then
		groupPieces(plan, parts, pieces, blocks)
		hostSmallPalms(plan, parts, decor)
	end
	addLook(target, design, hidden)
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
