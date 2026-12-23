--!strict
-- Alat place "design" (mode Edit, dijalankan agen). Cara pakai: vault Rojo_and_MCP_Workflow bagian 5.
--   push(nama, force?) : Config/Plans -> Workspace.Design.<nama>. Menolak bila ada editan yang belum disinkronkan.
--   pull(nama)         : editan -> daftar perubahan yang terbaca + JSON untuk tools/design_plan.py <nama>.
--   preview()          : susun ulang Fortress jadi (model 3D) di sebelahnya, terkunci, hanya untuk dilihat.
-- `nama` = kunci TARGETS di bawah ("Fortress", "ThreePalms", ...). Push satu layout tidak menyentuh layout lain.
-- Kontrak: Workspace.Design.<nama> > Folder "Blocks", "Decor", dan satu Folder per jenis penanda (Gates, Enemy, ...).

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local FortressLayout = require(ServerStorage.DesignWorld.FortressLayout)
local GateLeaves = require(ServerStorage.DesignWorld.GateLeaves)
local PlanDiff = require(script.PlanDiff)
local PlanParts = require(script.PlanParts)

local PREVIEW_TOP = CFrame.new(340, 0, 0)
local SEA_LEVEL = -4
local SEA_SIZE = Vector3.new(1100, 1, 1100)
local SEA_CENTER = Vector3.new(170, 0, -200)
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
	Name: string,
	Module: ModuleScript,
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
		Name = name,
		Module = Plans:FindFirstChild(`{name}Plan`) :: ModuleScript,
		Top = top,
		Size = prefabSize(prefabId),
		Tones = Config.IslandPlans.Tones,
		Markers = ISLAND_MARKERS,
	}
end

-- Pulau baru: satu baris di sini (deret Z -420) + IslandPlansConfig.
local TARGETS: { [string]: Target } = {
	Fortress = {
		Name = "Fortress",
		Module = Plans.FortressPlan,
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

local function ground(top: CFrame, size: Vector3, title: string, parent: Instance): Part
	local part = slab("Ground", size, top, Config.FortressLayout.Tones.Beach, parent)
	local WorldLabel = require(ServerStorage.DesignWorld.WorldLabel)
	WorldLabel.create(part, title, TITLE)
	return part
end

local function readVector(value: any): any
	return if typeof(value) == "Vector3" then { value.X, value.Y, value.Z } else value
end

local function encode(record: { [string]: any }): { [string]: any }
	local result = {}
	for key, value in record do
		result[key] = readVector(value)
	end
	return result
end

local function show(value: any): string
	if typeof(value) == "Vector3" then
		return string.format("(%g, %g, %g)", value.X, value.Y, value.Z)
	end
	return if type(value) == "number" then string.format("%g", value) else tostring(value or "-")
end

-- { data untuk JSON, baris yang terbaca, peringatan }
local function compare(name: string): ({ [string]: any }, { string }, { string })
	local target, Plan = targetOf(name)
	local TOP = target.Top
	local design = assert(root():FindFirstChild(name), `{name} belum ada: jalankan push() dulu`)
	local change: { [string]: any } = {}
	local lines: { string }, warnings: { string } = {}, {}

	local function describe(kind: string, id: string, old: { [string]: any }, new: { [string]: any })
		local parts = {}
		for _, key in PlanDiff.changed(old, new) do
			table.insert(parts, `{key} {show(old[key])} -> {show(new[key])}`)
		end
		table.insert(lines, `~ {kind} {id}: {table.concat(parts, "; ")}`)
	end

	local function list(kind: string, found: { any })
		local result = PlanDiff.list(Plan[kind], found)
		if next(result.Set) == nil and #result.Add == 0 and #result.Del == 0 then
			return
		end
		for index, record in result.Set do
			describe(kind, `{record.Name} #{index}`, Plan[kind][tonumber(index) :: number], record)
			result.Set[index] = encode(record)
		end
		for index, record in result.Add do
			table.insert(lines, `+ {kind} {record.Name} di {show(record.Position)}`)
			result.Add[index] = encode(record)
		end
		for _, index in result.Del do
			table.insert(lines, `- {kind} {Plan[kind][index].Name} #{index}`)
		end
		change[kind] = result
	end

	local blocks = {}
	for _, part in design:FindFirstChild("Blocks"):GetDescendants() do
		if not part:IsA("BasePart") then
			continue
		end
		local isBlock = part:IsA("Part") and part.Shape == Enum.PartType.Block
		if not (isBlock or part:IsA("WedgePart") or part:IsA("CornerWedgePart")) then
			table.insert(warnings, `{part:GetFullName()}: bentuk ini belum didukung, dilewati`)
			continue
		end
		local record, tilt = PlanParts.readBlock(TOP, part)
		if tilt then
			table.insert(
				warnings,
				`{part.Name} di {show(record.Position)} miring: hanya putaran mendatar yang tersimpan`
			)
		end
		table.insert(blocks, { Index = part:GetAttribute("Index"), Record = record })
	end
	list("Blocks", blocks)

	local decor = {}
	for _, model in design:FindFirstChild("Decor"):GetChildren() do
		if model:IsA("Model") then
			local position, yaw = PlanParts.readPose(TOP, model:GetPivot(), 0)
			local scale = math.round(model:GetScale() * 1000) / 1000
			table.insert(decor, {
				Index = model:GetAttribute("Index"),
				Record = { Name = model.Name, Position = position, Yaw = yaw, Scale = scale },
			})
		end
	end
	-- Tanpa model Fortress tidak ada cetakan tanaman: jangan dianggap terhapus.
	if design:GetAttribute("HasDecor") then
		list("Decor", decor)
	end

	for group in target.Markers do
		local holder = design:FindFirstChild(group)
		for id, old in Plan[group] do
			local part = holder and holder:FindFirstChild(id) :: BasePart?
			if not part then
				table.insert(warnings, `Penanda {group}.{id} hilang: letak lamanya tetap dipakai`)
				continue
			end
			local position, yaw = PlanParts.readPose(TOP, part.CFrame, part.Size.Y)
			local record = {
				Position = position,
				Yaw = if old.Yaw then yaw else nil,
				Size = if old.Size then part.Size else nil,
			}
			if #PlanDiff.changed(old, record) > 0 then
				describe(group, id, old, record)
				change[group] = change[group] or {}
				change[group][id] = encode(record)
			end
		end
		local count = 0
		for _ in Plan[group] do
			count += 1
		end
		if holder and #holder:GetChildren() > count then
			table.insert(warnings, `Ada penanda tambahan di {group}: titik baru perlu didaftarkan agen di Config`)
		end
	end
	return change, lines, warnings
end

-- Sidik isi Plan saat push: pull menolak bila file Plan sudah berubah sesudahnya.
local function planStamp(name: string): string
	local source = ((targetOf(name)).Module :: any).Source
	local sum = 0
	for index = 1, #source do
		sum = (sum * 31 + string.byte(source, index)) % 2147483647
	end
	return `{#source}-{sum}`
end

local function decorTemplates(): { [string]: Model }
	local templates = {}
	local assets = ServerStorage:FindFirstChild("Assets")
	local model = assets and assets:FindFirstChild("Fortress")
	local decor = model and model:FindFirstChild("Decor")
	if decor then
		for _, child in decor:GetChildren() do
			templates[child.Name] = child :: Model
		end
	end
	return templates
end

function DesignTools.push(name: string, force: boolean?)
	local target, Plan = targetOf(name)
	local TOP = target.Top
	local existing = root():FindFirstChild(name)
	if existing and not force then
		local _, lines = compare(name)
		assert(
			#lines == 0,
			`Ada {#lines} editan yang belum disinkronkan. Jalankan pull() dulu, atau push("{name}", true).`
		)
	end
	clear(name)
	clear("Sea")
	slab("Sea", SEA_SIZE, CFrame.new(SEA_CENTER + Vector3.new(0, SEA_LEVEL, 0)), SEA_COLOR, root())

	local design = Instance.new("Model")
	design.Name = name
	ground(TOP, target.Size, `{name} Layout (edit here)`, design)
	local blocks = folder("Blocks", design)
	for index, entry in Plan.Blocks do
		PlanParts.block(TOP, entry, index, target.Tones).Parent = blocks
	end
	for group, color in target.Markers do
		local holder = folder(group, design)
		for id, entry in Plan[group] do
			PlanParts.marker(TOP, group, id, entry, color).Parent = holder
		end
	end
	local templates = if name == "Fortress" then decorTemplates() else {}
	local decor = folder("Decor", design)
	for index, entry in Plan.Decor do
		local template = templates[entry.Name]
		if template then
			local copy = template:Clone()
			copy:ScaleTo(entry.Scale or 1)
			copy:PivotTo(PlanParts.place(TOP, entry, 0))
			copy:SetAttribute("Index", index)
			copy.Parent = decor
		end
	end
	design:SetAttribute("HasDecor", next(templates) ~= nil)
	design:SetAttribute("PlanStamp", planStamp(name))
	design.Parent = root()
end

function DesignTools.pull(name: string): string
	local design = root():FindFirstChild(name)
	assert(
		design and design:GetAttribute("PlanStamp") == planStamp(name),
		`{name}Plan berubah sejak push terakhir: cocokkan dulu sebelum menarik editan`
	)
	local change, lines, warnings = compare(name)
	return table.concat({
		`PERUBAHAN ({#lines})`,
		table.concat(lines, "\n"),
		`PERINGATAN ({#warnings})`,
		table.concat(warnings, "\n"),
		"JSON",
		HttpService:JSONEncode(change),
	}, "\n")
end

function DesignTools.preview()
	clear("FortressPreview")
	local model = Instance.new("Model")
	model.Name = "FortressPreview"
	model.PrimaryPart = ground(PREVIEW_TOP, Config.World.Fortress.Size, "Fortress Finished (view only)", model)
	FortressLayout.build(model)
	local gates = folder("Gates", model)
	for _, info in Config.FortGates.Gates do
		local gate = Instance.new("Model")
		gate.Name = info.Id
		GateLeaves.attach(gate, info, PREVIEW_TOP)
		gate.Parent = gates
	end
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.Locked = true
			part.Anchored = true
		elseif part:IsA("WeldConstraint") then
			part:Destroy() -- semuanya sudah ter-Anchor; garis weld di Studio terlihat seperti cacat model
		end
	end
	model.Parent = root()
end

return DesignTools
