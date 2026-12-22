--!strict
-- Outline: garis tepi luar dari gabungan beberapa persegi (sejajar sumbu dunia), sebagai dinding siap pasang.
-- Persegi yang menyentuh atau bertumpuk dianggap satu area, jadi tidak ada dinding di sambungannya.

export type Rect = { MinX: number, MaxX: number, MinZ: number, MaxZ: number }

local SNAP = 100 -- pembulatan 1/100 stud, supaya tepi yang seharusnya sama benar-benar sama

local Outline = {}

local function snap(value: number): number
	return math.round(value * SNAP) / SNAP
end

function Outline.rect(a: Vector3, b: Vector3): Rect
	return {
		MinX = snap(math.min(a.X, b.X)),
		MaxX = snap(math.max(a.X, b.X)),
		MinZ = snap(math.min(a.Z, b.Z)),
		MaxZ = snap(math.max(a.Z, b.Z)),
	}
end

function Outline.contains(rects: { Rect }, x: number, z: number): boolean
	for _, rect in rects do
		if x > rect.MinX and x < rect.MaxX and z > rect.MinZ and z < rect.MaxZ then
			return true
		end
	end
	return false
end

local function cuts(rects: { Rect }, low: string, high: string): { number }
	local seen: { [number]: boolean } = {}
	local list = {}
	for _, rect in rects do
		for _, value in { (rect :: any)[low], (rect :: any)[high] } do
			if not seen[value] then
				seen[value] = true
				table.insert(list, value)
			end
		end
	end
	table.sort(list)
	return list
end

-- `openings`: area di luar tepi yang tidak diberi dinding (tempat pintu).
-- Dinding berdiri di luar area setebal `thickness`; sisi dalamnya tepat di garis tepi.
function Outline.walls(area: { Rect }, openings: { Rect }, thickness: number): { Rect }
	local all = table.clone(area)
	table.move(openings, 1, #openings, #all + 1, all)
	local xs = cuts(all, "MinX", "MaxX")
	local zs = cuts(all, "MinZ", "MaxZ")
	local walls: { Rect } = {}

	-- `lines` = garis yang ditelusuri, `steps` = potongan sepanjang garis itu.
	local function trace(lines: { number }, steps: { number }, isX: boolean)
		local function state(across: number, along: number): (boolean, boolean)
			local x = if isX then across else along
			local z = if isX then along else across
			return Outline.contains(area, x, z), Outline.contains(openings, x, z)
		end
		for i, line in lines do
			local before = if i > 1 then (lines[i - 1] + line) / 2 else line - 1
			local after = if i < #lines then (lines[i + 1] + line) / 2 else line + 1
			local side, start = 0, 0
			local function close(finish: number)
				if side == 0 then
					return
				end
				local outer = line + side * thickness
				table.insert(
					walls,
					if isX
						then Outline.rect(Vector3.new(line, 0, start), Vector3.new(outer, 0, finish))
						else Outline.rect(Vector3.new(start, 0, line), Vector3.new(finish, 0, outer))
				)
			end
			for j = 1, #steps - 1 do
				local middle = (steps[j] + steps[j + 1]) / 2
				local inBefore, openBefore = state(before, middle)
				local inAfter, openAfter = state(after, middle)
				local current = 0 -- arah ke luar area: -1, 1, atau 0 bila bukan tepi
				if inBefore and not inAfter and not openAfter then
					current = 1
				elseif inAfter and not inBefore and not openBefore then
					current = -1
				end
				if current ~= side then
					close(steps[j])
					side, start = current, steps[j]
				end
			end
			close(steps[#steps])
		end
	end
	trace(xs, zs, true)
	trace(zs, xs, false)
	return walls
end

return Outline
