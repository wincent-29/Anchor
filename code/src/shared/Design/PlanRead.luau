--!strict
-- Membaca layout yang digeser user (Workspace.Design.<Nama>) menjadi selisih terhadap data Config/Plans.
-- Dipakai dua pihak: LivePlans (saat bermain) dan DesignTools (mode Edit, untuk menulis ke repo).
--   compare(design, plan) : selisih siap JSON, baris yang terbaca, peringatan
--   patch(plan, change)   : menerapkan selisih itu ke tabel Plan (langsung diubah)
--   stamp(plan)           : sidik isi Plan; berbeda = data di repo sudah berganti sejak layout ditampilkan
-- Posisi data = tengah ALAS relatif pusat permukaan tanah (atas Part "Ground").

local PlanDiff = require(script.Parent.PlanDiff)

export type Record = { [string]: any }
export type Change = { [string]: { Set: { [string]: any }, Add: { any }?, Del: { any } } }

local SHAPES = { WedgePart = "Ramp", CornerWedgePart = "Corner" }
local TILT_LIMIT = 0.5 -- derajat
local LISTS = { Blocks = true, Decor = true }
-- Titik isi pulau: boleh digandakan dan dihapus bebas. Penanda lain (gerbang, retakan, ...) terdaftar di Config.
local FREE = { Enemy = true, Tool = true, Container = true, Mark = true, Guard = true, FogSpawn = true }
local KEYS = { "Name", "Shape", "Size", "Position", "Yaw", "Pitch", "Scale", "Tone", "Label" }

local PlanRead = {}

PlanRead.DefaultTone = "Wall"

local function round(value: number): number
	local result = math.round(value * 1000) / 1000
	return if result == 0 then 0 else result -- buang -0
end

local function roundVector(value: Vector3): Vector3
	return Vector3.new(round(value.X), round(value.Y), round(value.Z))
end

-- Letak & arah sebuah CFrame. Hasil ketiga true bila miring (data hanya mengenal putaran mendatar, kecuali balok ber-Pitch).
local function readPose(top: CFrame, cframe: CFrame, height: number): (Vector3, number, boolean)
	local pose = top:ToObjectSpace(cframe)
	local look = pose.LookVector
	local yaw = math.deg(math.atan2(-look.X, -look.Z))
	local tilt = math.deg(math.acos(math.clamp(pose.UpVector.Y, -1, 1))) > TILT_LIMIT
	return roundVector(pose.Position - Vector3.new(0, height / 2, 0)), round(yaw), tilt
end

local function readBlock(top: CFrame, part: BasePart): (Record, boolean)
	local position, yaw, tilt = readPose(top, part.CFrame, part.Size.Y)
	local tone = part:GetAttribute("Tone")
	local pitch: number? = nil
	if part:GetAttribute("Pitch") then -- balok yang memang miring (kabel); selain itu kemiringan = salah geser
		local pose = top:ToObjectSpace(part.CFrame)
		pitch = round(math.deg(math.asin(math.clamp(pose.LookVector.Y, -1, 1))))
		tilt = math.abs(pose.RightVector.Y) > math.sin(math.rad(TILT_LIMIT))
	end
	return {
		Name = part.Name,
		Shape = SHAPES[part.ClassName],
		Size = roundVector(part.Size),
		Position = position,
		Yaw = if yaw ~= 0 then yaw else nil,
		Pitch = pitch,
		Tone = if tone ~= PlanRead.DefaultTone then tone else nil,
		Label = part:GetAttribute("Label"),
	},
		tilt
end

local function encode(record: Record): Record
	local result = {}
	for key, value in record do
		result[key] = if typeof(value) == "Vector3" then { value.X, value.Y, value.Z } else value
	end
	return result
end

local function decode(record: Record): Record
	local result = {}
	for key, value in record do
		result[key] = if type(value) == "table" then Vector3.new(value[1], value[2], value[3]) else value
	end
	return result
end

local function show(value: any): string
	if typeof(value) == "Vector3" then
		return string.format("(%g, %g, %g)", value.X, value.Y, value.Z)
	end
	return if type(value) == "number" then string.format("%g", value) else tostring(value or "-")
end

local function sortedKeys(source: { [string]: any }): { string }
	local keys = {}
	for key in source do
		table.insert(keys, key)
	end
	table.sort(keys)
	return keys
end

local function readBlocks(design: Instance, top: CFrame, warnings: { string }): { any }
	local blocks = {}
	local parts = (design:FindFirstChild("Blocks") :: Instance):GetDescendants()
	for _, part in (design:FindFirstChild("Decor") :: Instance):GetDescendants() do
		if part:GetAttribute("Tone") then -- batang palem kecil dititipkan di pohonnya supaya ikut bergeser
			table.insert(parts, part)
		end
	end
	for _, part in parts do
		if not part:IsA("BasePart") then
			continue
		end
		local isBlock = part:IsA("Part") and part.Shape == Enum.PartType.Block
		if not (isBlock or part:IsA("WedgePart") or part:IsA("CornerWedgePart")) then
			table.insert(warnings, `{part.Name}: bentuk ini belum didukung, dilewati`)
			continue
		end
		local record, tilt = readBlock(top, part)
		if tilt then
			table.insert(warnings, `{part.Name} di {show(record.Position)} miring: hanya putaran mendatar yang dipakai`)
		end
		table.insert(blocks, { Index = part:GetAttribute("Index"), Record = record })
	end
	return blocks
end

local function readDecor(design: Instance, top: CFrame): { any }
	local decor = {}
	for _, model in (design:FindFirstChild("Decor") :: Instance):GetChildren() do
		if model:IsA("Model") then
			local position, yaw = readPose(top, model:GetPivot(), 0)
			table.insert(decor, {
				Index = model:GetAttribute("Index"),
				Record = { Name = model.Name, Position = position, Yaw = yaw, Scale = round(model:GetScale()) },
			})
		end
	end
	return decor
end

-- Nama berikutnya yang belum dipakai: "E05" yang digandakan menjadi "E15".
local function nextId(id: string, taken: { [string]: any }): string
	local prefix = id:match("^%a+") or "P"
	local number = 1
	while taken[string.format("%s%02d", prefix, number)] do
		number += 1
	end
	return string.format("%s%02d", prefix, number)
end

function PlanRead.compare(design: Instance, plan: any): (Change, { string }, { string })
	local ground = design:FindFirstChild("Ground") :: BasePart?
	assert(ground, `{design.Name}: Part "Ground" hilang`)
	assert(
		design:FindFirstChild("Blocks") and design:FindFirstChild("Decor"),
		`{design.Name}: isi layout tidak lengkap`
	)
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	local change: Change, lines: { string }, warnings: { string } = {}, {}, {}

	local function describe(kind: string, id: string, old: Record, new: Record)
		local parts = {}
		for _, key in PlanDiff.changed(old, new) do
			table.insert(parts, `{key} {show(old[key])} -> {show(new[key])}`)
		end
		table.insert(lines, `~ {kind} {id}: {table.concat(parts, "; ")}`)
	end

	local function list(kind: string, found: { any })
		local result = PlanDiff.list(plan[kind], found)
		if next(result.Set) == nil and #result.Add == 0 and #result.Del == 0 then
			return
		end
		for index, record in result.Set do
			describe(kind, `{record.Name} #{index}`, plan[kind][tonumber(index) :: number], record)
			result.Set[index] = encode(record)
		end
		for index, record in result.Add do
			table.insert(lines, `+ {kind} {record.Name} di {show(record.Position)}`)
			result.Add[index] = encode(record)
		end
		for _, index in result.Del do
			table.insert(lines, `- {kind} {plan[kind][index].Name} #{index}`)
		end
		change[kind] = result
	end

	local function markers(group: string, holder: Instance)
		local result = { Set = {}, Del = {} }
		local taken: { [string]: any } = table.clone(plan[group])
		local spares: { { Id: string, Record: Record } } = {}
		local seen: { [string]: Record } = {}
		for _, part in holder:GetChildren() do
			if not part:IsA("BasePart") then
				continue
			end
			local old = plan[group][part.Name]
			local position, yaw = readPose(top, part.CFrame, part.Size.Y)
			local record: Record = {
				Position = position,
				Yaw = if old and old.Yaw then yaw else nil,
				Size = if old and old.Size then roundVector(part.Size) else nil,
			}
			local other = seen[part.Name]
			if old and other and #PlanDiff.changed(old, record) == 0 then -- yang masih di tempat = aslinya
				seen[part.Name] = record
				table.insert(spares, { Id = part.Name, Record = other })
			elseif not old or other then
				table.insert(spares, { Id = part.Name, Record = record })
			else
				seen[part.Name] = record
			end
		end
		for _, id in sortedKeys(plan[group]) do
			local record = seen[id]
			if record then
				if #PlanDiff.changed(plan[group][id], record) > 0 then
					describe(group, id, plan[group][id], record)
					result.Set[id] = encode(record)
				end
			elseif FREE[group] then
				table.insert(lines, `- {group} {id}`)
				table.insert(result.Del, id)
			else
				table.insert(warnings, `Penanda {group}.{id} hilang: letak lamanya tetap dipakai`)
			end
		end
		for _, spare in spares do
			if FREE[group] then
				local id = nextId(spare.Id, taken)
				taken[id] = spare.Record
				table.insert(lines, `+ {group} {id} di {show(spare.Record.Position)}`)
				result.Set[id] = encode(spare.Record)
			else
				table.insert(
					warnings,
					`Penanda tambahan {group}.{spare.Id}: titik baru perlu didaftarkan agen di Config`
				)
			end
		end
		if next(result.Set) or #result.Del > 0 then
			change[group] = result
		end
	end

	list("Blocks", readBlocks(design, top, warnings))
	-- Tanpa cetakan tanaman (Assets.Fortress.Decor) tanaman tidak pernah ditampilkan: jangan dianggap terhapus.
	if design:GetAttribute("HasDecor") then
		list("Decor", readDecor(design, top))
	end
	for _, group in sortedKeys(plan) do
		if LISTS[group] then
			continue
		end
		local holder = design:FindFirstChild(group)
		if holder then
			markers(group, holder)
		else
			table.insert(warnings, `Folder {group} hilang: letak lamanya tetap dipakai`)
		end
	end
	return change, lines, warnings
end

function PlanRead.patch(plan: any, change: Change)
	for group, diff in change do
		if LISTS[group] then
			for index, record in diff.Set do
				plan[group][tonumber(index) :: number] = decode(record)
			end
			table.sort(diff.Del)
			for at = #diff.Del, 1, -1 do
				table.remove(plan[group], diff.Del[at])
			end
			for _, record in diff.Add or {} do
				table.insert(plan[group], decode(record))
			end
		else
			for id, record in diff.Set do
				plan[group][id] = decode(record)
			end
			for _, id in diff.Del do
				plan[group][id] = nil
			end
		end
	end
end

function PlanRead.stamp(plan: any): string
	local sum, count = 0, 0
	local function add(text: string)
		count += 1
		for index = 1, #text do
			sum = (sum * 31 + string.byte(text, index)) % 2147483647
		end
	end
	for _, group in sortedKeys(plan) do
		local ids: { any } = {}
		for id in plan[group] do
			table.insert(ids, id)
		end
		table.sort(ids)
		for _, id in ids do
			add(`{group}.{id}`)
			for _, key in KEYS do
				local value = plan[group][id][key]
				if value ~= nil then
					add(`{key}={show(value)}`)
				end
			end
		end
	end
	return `{count}-{sum}`
end

return PlanRead
