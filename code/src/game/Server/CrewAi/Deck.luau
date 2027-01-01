--!strict
-- Peta petak jalan di dek kapal sesi: dipindai sekali dari collider kapal, lalu dipakai mencari titik & jalur.
-- Semua titik bersifat lokal terhadap Hull, jadi tetap benar saat kapal bergerak. Angka: AICrewConfig.Deck.
-- API: hull(), contains(world), nearest(local), random(), path(fromLocal, toLocal).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipService = require(script.Parent.Parent.Services.ShipService)

local DeckConfig = Config.AICrew.Deck
local CELL = DeckConfig.CellSize
local FLOOR_SKIP = 0.05 -- studs
local MIN_FLOOR_NORMAL = 0.95 -- lantai kapal datar; yang lebih miring = dinding lambung dek bawah
local MIN_STAIR_NORMAL = 0.7 -- tangga yang lebih curam dari ini tidak dinaiki
local STAIR_NAME = "Collider_Stairs"
local INSIDE_MARGIN = 2.5 -- studs di luar petak terdekat yang masih dihitung di atas dek
local INSIDE_BELOW, INSIDE_ABOVE = 2, 14

type Cell = { X: number, Z: number, Point: Vector3, Quiet: boolean } -- Quiet = boleh jadi tempat berhenti

local Deck = {}

local random = Random.new()
local scannedHull: BasePart? = nil
local cells: { [number]: { [number]: { Cell } } } = {} -- satu kolom bisa punya beberapa lantai (kabin & atapnya)
local list: { Cell } = {}

local function addCell(cell: Cell)
	cells[cell.X] = cells[cell.X] or {}
	local column = cells[cell.X][cell.Z] or {}
	cells[cell.X][cell.Z] = column
	table.insert(column, cell)
end

-- Petak di kolom ini yang bisa dicapai dengan satu langkah dari ketinggian `y`.
local function cellAt(x: number, z: number, y: number): Cell?
	for _, cell in cells[x] and cells[x][z] or {} do
		if math.abs(cell.Point.Y - y) <= DeckConfig.MaxStep then
			return cell
		end
	end
	return nil
end

-- Petak tetangga yang bisa dilangkahi. Diagonal hanya bila kedua sisinya juga kosong (tidak memotong sudut).
local function neighbours(cell: Cell): { Cell }
	local result: { Cell } = {}
	local function open(dx: number, dz: number): Cell?
		return cellAt(cell.X + dx, cell.Z + dz, cell.Point.Y)
	end
	for dx = -1, 1 do
		for dz = -1, 1 do
			local other = if dx == 0 and dz == 0 then nil else open(dx, dz)
			if other and (dx == 0 or dz == 0 or (open(dx, 0) and open(0, dz))) then
				table.insert(result, other)
			end
		end
	end
	return result
end

local function nearestIn(from: { Cell }, point: Vector3): Cell?
	local best: Cell? = nil
	local bestDistance = math.huge
	for _, cell in from do
		local distance = (cell.Point - point).Magnitude
		if distance < bestDistance then
			best, bestDistance = cell, distance
		end
	end
	return best
end

-- Tangga (WedgePart, atau papan miring bernama Collider_Stairs) tidak menghalangi: kotak batasnya penuh, padahal
-- bidangnya miring dan dipijak.
local function isStair(part: Instance): boolean
	return part:IsA("WedgePart") or part.Name == STAIR_NAME
end

local function isClear(parts: { BasePart }): boolean
	for _, part in parts do
		if not isStair(part) then
			return false
		end
	end
	return true
end

local function scan(ship: Model, hull: BasePart)
	table.clear(cells)
	table.clear(list)
	local rayParams = RaycastParams.new()
	rayParams.FilterType = Enum.RaycastFilterType.Include
	rayParams.FilterDescendantsInstances = { ship }
	rayParams.RespectCanCollide = true
	local overlapParams = OverlapParams.new()
	overlapParams.FilterType = Enum.RaycastFilterType.Include
	overlapParams.FilterDescendantsInstances = { ship }
	overlapParams.RespectCanCollide = true

	local busy: { Vector3 } = {}
	for _, descendant in ship:GetDescendants() do
		if descendant:IsA("Seat") then
			table.insert(busy, hull.CFrame:PointToObjectSpace(descendant.Position))
		end
	end

	local body = DeckConfig.BodyClearance
	local found: { Cell } = {}
	local halfX, halfZ = math.floor(hull.Size.X / 2 / CELL), math.floor(hull.Size.Z / 2 / CELL)
	for x = -halfX, halfX do
		for z = -halfZ, halfZ do
			local top = Vector3.new(x * CELL, DeckConfig.RayTop, z * CELL)
			local down = -hull.CFrame.UpVector
			local origin = hull.CFrame:PointToWorldSpace(top)
			local left = DeckConfig.RayLength
			while left > 0 do
				local hit = Workspace:Raycast(origin, down * left, rayParams)
				if not hit then
					break
				end
				-- Lanjut dari dalam benda yang kena: lantai berikutnya di bawahnya (geladak di bawah atap kabin).
				left = if isStair(hit.Instance) then 0 else left - hit.Distance - FLOOR_SKIP -- kolong tangga: buntu
				origin = hit.Position + down * FLOOR_SKIP
				-- Terhadap kapal, bukan dunia: saat haluan menunduk kena ombak, tangganya jangan dianggap terlalu curam.
				local steepest = if isStair(hit.Instance) then MIN_STAIR_NORMAL else MIN_FLOOR_NORMAL
				if hit.Normal:Dot(hull.CFrame.UpVector) <= steepest then
					continue
				end
				local point = hull.CFrame:PointToObjectSpace(hit.Position)
				local box = hull.CFrame * CFrame.new(point + Vector3.new(0, body.Y / 2 + 0.6, 0))
				if isClear(Workspace:GetPartBoundsInBox(box, body, overlapParams)) then
					local quiet = true
					for _, seat in busy do
						quiet = quiet and (seat - point).Magnitude > DeckConfig.KeepClear
					end
					local cell: Cell = { X = x, Z = z, Point = point, Quiet = quiet }
					addCell(cell)
					table.insert(found, cell)
				end
			end
		end
	end

	-- Hanya daerah tersambung terbesar yang dipakai (membuang atap, tepi pagar, dsb.).
	local seen: { [Cell]: boolean } = {}
	for _, start in found do
		if not seen[start] then
			local group = { start }
			seen[start] = true
			local index = 1
			while index <= #group do
				for _, other in neighbours(group[index]) do
					if not seen[other] then
						seen[other] = true
						table.insert(group, other)
					end
				end
				index += 1
			end
			if #group > #list then
				list = group
			end
		end
	end
	table.clear(cells)
	for _, cell in list do
		addCell(cell)
	end
	if #list == 0 then
		warn("[CrewAi] Dek kapal tidak terbaca: tidak ada petak yang bisa dipijak")
	end
end

-- Hull kapal sesi; dek dipindai saat pertama dipakai atau bila kapalnya berganti.
function Deck.hull(): BasePart?
	local ship = ShipService:GetSessionShip()
	local hull = ship and ship.PrimaryPart
	if ship and hull and hull ~= scannedHull then
		scannedHull = hull
		scan(ship, hull)
	end
	return hull
end

function Deck.nearest(localPoint: Vector3): Vector3?
	local cell = nearestIn(list, localPoint)
	return if cell then cell.Point else nil
end

-- `position` (dunia) berada di atas dek.
function Deck.contains(position: Vector3): boolean
	local hull = Deck.hull()
	if not hull then
		return false
	end
	local point = hull.CFrame:PointToObjectSpace(position)
	local cell = Deck.nearest(point)
	if not cell then
		return false
	end
	local offset = point - cell
	return Vector2.new(offset.X, offset.Z).Magnitude <= INSIDE_MARGIN
		and offset.Y >= -INSIDE_BELOW
		and offset.Y <= INSIDE_ABOVE
end

-- Titik berhenti acak yang tidak menghalangi kemudi & meriam.
function Deck.random(): Vector3?
	local quiet: { Cell } = {}
	for _, cell in list do
		if cell.Quiet then
			table.insert(quiet, cell)
		end
	end
	local from = if #quiet > 0 then quiet else list
	return if #from > 0 then from[random:NextInteger(1, #from)].Point else nil
end

-- Titik-titik jalan dari `from` ke petak terdekat `to`.
function Deck.path(from: Vector3, to: Vector3): { Vector3 }
	local start, goal = nearestIn(list, from), nearestIn(list, to)
	if not start or not goal then
		return {}
	end
	local previous: { [Cell]: Cell } = { [goal] = goal }
	local queue = { goal }
	local index = 1
	while index <= #queue and not previous[start] do
		local cell = queue[index]
		for _, other in neighbours(cell) do
			if not previous[other] then
				previous[other] = cell
				table.insert(queue, other)
			end
		end
		index += 1
	end
	local result: { Vector3 } = {}
	local cell: Cell? = if previous[start] then start else nil
	while cell do
		table.insert(result, cell.Point)
		cell = if cell == goal then nil else previous[cell]
	end
	return result
end

return Deck
