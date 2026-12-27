--!strict
-- Membandingkan data Plan lama dengan hasil edit di Workspace.Design.

export type Record = { [string]: any }

local TOLERANCE = 0.006 -- studs / derajat: lebih kecil dari ini dianggap pembulatan

local PlanDiff = {}

local function near(a: number, b: number): boolean
	return math.abs(a - b) <= TOLERANCE
end

local function sameValue(key: string, a: any, b: any): boolean
	if typeof(a) == "Vector3" and typeof(b) == "Vector3" then
		return near(a.X, b.X) and near(a.Y, b.Y) and near(a.Z, b.Z)
	elseif key == "Yaw" then
		local turn = ((a or 0) - (b or 0)) % 360
		return near(turn, 0) or near(turn, 360)
	elseif key == "Pitch" then
		return near(a or 0, b or 0)
	elseif key == "Scale" then
		return near(a or 1, b or 1)
	end
	return a == b
end

local KEYS = { "Name", "Shape", "Size", "Position", "Yaw", "Pitch", "Scale", "Tone", "Label" }

-- Kunci yang nilainya berbeda.
function PlanDiff.changed(old: Record, new: Record): { string }
	local keys = {}
	for _, key in KEYS do
		if not sameValue(key, old[key], new[key]) then
			table.insert(keys, key)
		end
	end
	return keys
end

-- Selisih satu kolam benda (Blocks / Decor). Benda hasil Duplicate membawa Index yang sama: yang paling mirip data
-- lama dianggap aslinya, sisanya benda baru.
function PlanDiff.list(old: { Record }, found: { { Index: number?, Record: Record } })
	local set: { [string]: Record }, add: { Record }, del: { number } = {}, {}, {}
	local owners: { [number]: Record } = {}
	for _, item in found do
		local index = item.Index
		local base = index and old[index]
		if not index or not base then
			table.insert(add, item.Record)
			continue
		end
		local owner = owners[index]
		if not owner then
			owners[index] = item.Record
			continue
		end
		local ownerDiff, itemDiff = #PlanDiff.changed(base, owner), #PlanDiff.changed(base, item.Record)
		local closer = (item.Record.Position - base.Position).Magnitude < (owner.Position - base.Position).Magnitude
		if itemDiff < ownerDiff or (itemDiff == ownerDiff and closer) then
			owners[index] = item.Record
			table.insert(add, owner)
		else
			table.insert(add, item.Record)
		end
	end
	for index, base in old do
		local owner = owners[index]
		if not owner then
			table.insert(del, index)
		elseif #PlanDiff.changed(base, owner) > 0 then
			set[tostring(index)] = owner
		end
	end
	return { Set = set, Add = add, Del = del }
end

return PlanDiff
