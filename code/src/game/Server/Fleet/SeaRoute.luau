--!strict
-- Pencari rute laut (A* di petak + pelurusan garis) yang memutari pulau dan tidak masuk layer terkunci. Hitungan murni.
--   find(from, goal, sea)     : titik-titik belok sampai `goal`; nil bila tidak ada jalan
--   isClear(a, b, sea, from, goal) : garis lurus a -> b aman; `from` & `goal` = ujung rutenya
--   nearLand(point, clearance, sea) : sedekat itu dari pulau, pantai, atau karang
--   approach(center, toward, sea) : titik laut aman di luar daratan, searah `toward` dari pusatnya
-- Angka: ShipOrdersConfig.Route.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local ShallowMap = require(script.Parent.ShallowMap)

local RouteConfig = Config.ShipOrders.Route
local HexRadius = Config.World.Map.HexRadius
local CELL = RouteConfig.CellSize
local STRIDE = 4096 -- kunci petak = x * STRIDE + z
local APPROACH_STEP = 10
local APPROACH_MAX = 900
local APPROACH_ANGLES = { 0, 20, -20, 45, -45, 75, -75, 110, -110, 145, -145, 180 }
local SQRT2 = math.sqrt(2)

export type Sea = { Rects: { ShipBrain.Rect }, MaxLayer: number }

local SeaRoute = {}

local flat = Flat.vector

local function locked(point: Vector3, sea: Sea): boolean
	return HexGrid.layerAt(point.X, point.Z, HexRadius) > sea.MaxLayer
end

local function nearFog(point: Vector3, sea: Sea): boolean
	local out = flat(point)
	return out.Magnitude > 1 and locked(point + out.Unit * RouteConfig.FogMargin, sea)
end

-- Sedekat `clearance` dari pantai & karang aslinya. Kotak pulau hanya dipakai sebelum peta dangkal selesai diukur:
-- ukurannya bisa jauh lebih besar atau lebih kecil dari pantainya.
function SeaRoute.nearLand(point: Vector3, clearance: number, sea: Sea): boolean
	if ShallowMap.isReady() then
		return ShallowMap.distance(point) <= clearance
	end
	return ShipBrain.onLand(sea.Rects, point, clearance)
end

-- Terlarang dilewati. Di sekitar `from` & `goal` kapal boleh lebih dekat ke daratan (keluar dermaga, merapat).
local function blocked(point: Vector3, from: Vector3, goal: Vector3, clearance: number, sea: Sea): boolean
	if locked(point, sea) then
		return true
	end
	local free = RouteConfig.FreeRadius
	local nearEnd = Flat.distance(point, from) < free or Flat.distance(point, goal) < free
	return SeaRoute.nearLand(point, if nearEnd then RouteConfig.LandMargin else clearance, sea)
end

function SeaRoute.isClear(a: Vector3, b: Vector3, sea: Sea, from: Vector3, goal: Vector3): boolean
	local offset = flat(b - a)
	local steps = math.max(math.ceil(offset.Magnitude / RouteConfig.SampleStep), 1)
	for index = 1, steps do
		if blocked(a + offset * (index / steps), from, goal, RouteConfig.HardClearance, sea) then
			return false
		end
	end
	return true
end

-- ===== Tumpukan biner (nilai terkecil di atas) =====

type Heap = { Keys: { number }, Scores: { number } }

local function push(heap: Heap, key: number, score: number)
	local keys, scores = heap.Keys, heap.Scores
	local index = #keys + 1
	keys[index], scores[index] = key, score
	while index > 1 do
		local parent = index // 2
		if scores[parent] <= scores[index] then
			break
		end
		keys[parent], keys[index] = keys[index], keys[parent]
		scores[parent], scores[index] = scores[index], scores[parent]
		index = parent
	end
end

local function pop(heap: Heap): number
	local keys, scores = heap.Keys, heap.Scores
	local top = keys[1]
	local last = #keys
	keys[1], scores[1] = keys[last], scores[last]
	keys[last], scores[last] = nil, nil
	last -= 1
	local index = 1
	while true do
		local child = index * 2
		if child > last then
			break
		end
		if child < last and scores[child + 1] < scores[child] then
			child += 1
		end
		if scores[index] <= scores[child] then
			break
		end
		keys[child], keys[index] = keys[index], keys[child]
		scores[child], scores[index] = scores[index], scores[child]
		index = child
	end
	return top
end

-- ===== Rute =====

-- Buang titik yang bisa dipotong garis lurus.
local function straighten(points: { Vector3 }, sea: Sea): { Vector3 }
	local result: { Vector3 } = {}
	local index = 1
	while index < #points do
		local nextIndex = index + 1
		for candidate = #points, index + 2, -1 do
			if SeaRoute.isClear(points[index], points[candidate], sea, points[1], points[#points]) then
				nextIndex = candidate
				break
			end
		end
		table.insert(result, points[nextIndex])
		index = nextIndex
	end
	return result
end

function SeaRoute.find(from: Vector3, goal: Vector3, sea: Sea): { Vector3 }?
	local start, finish = flat(from), flat(goal)
	if SeaRoute.isClear(start, finish, sea, start, finish) then
		return { finish }
	end
	local half = STRIDE // 2
	-- Petak dihitung dari titik mulai, jadi titik mulai selalu tepat di tengah petak (0, 0).
	local function pointOf(key: number): Vector3
		return start + Vector3.new(key // STRIDE - half, 0, key % STRIDE - half) * CELL
	end
	local function keyOf(point: Vector3): number
		local offset = point - start
		return (math.round(offset.X / CELL) + half) * STRIDE + math.round(offset.Z / CELL) + half
	end

	local costs: { [number]: number } = {} -- pengali ongkos petak; 0 = terlarang
	local function costOf(key: number): number
		local known = costs[key]
		if known then
			return known
		end
		local point = pointOf(key)
		local cost = 1
		if blocked(point, start, finish, RouteConfig.HardClearance, sea) then
			cost = 0
		elseif SeaRoute.nearLand(point, RouteConfig.SoftClearance, sea) or nearFog(point, sea) then
			cost = RouteConfig.SoftCost
		end
		costs[key] = cost
		return cost
	end

	local first, last = keyOf(start), keyOf(finish)
	local heap: Heap = { Keys = {}, Scores = {} }
	local best: { [number]: number } = { [first] = 0 }
	local previous: { [number]: number } = {}
	local done: { [number]: boolean } = {}
	local visited = 0
	push(heap, first, 0)
	while #heap.Keys > 0 and visited < RouteConfig.MaxNodes do
		local key = pop(heap)
		if done[key] then
			continue
		end
		done[key] = true
		visited += 1
		if key == last then
			break
		end
		for dx = -1, 1 do
			for dz = -1, 1 do
				local other = key + dx * STRIDE + dz
				if (dx == 0 and dz == 0) or done[other] then
					continue
				end
				local cost = costOf(other)
				if cost == 0 then
					if other ~= last then
						continue
					end
					cost = 1
				end
				-- Diagonal tidak memotong sudut daratan.
				if dx ~= 0 and dz ~= 0 and (costOf(key + dx * STRIDE) == 0 or costOf(key + dz) == 0) then
					continue
				end
				local total = best[key] + cost * CELL * (if dx ~= 0 and dz ~= 0 then SQRT2 else 1)
				if total < (best[other] or math.huge) then
					best[other] = total
					previous[other] = key
					push(heap, other, total + (pointOf(other) - finish).Magnitude)
				end
			end
		end
	end
	if not done[last] then
		return nil
	end
	local points: { Vector3 } = { finish }
	local key: number? = previous[last]
	while key do
		table.insert(points, 1, pointOf(key))
		key = previous[key]
	end
	if first == last then
		return { finish }
	end
	return straighten(points, sea)
end

function SeaRoute.approach(center: Vector3, toward: Vector3, sea: Sea): Vector3?
	local direction = Flat.unit(toward)
	for _, degrees in APPROACH_ANGLES do
		local ray = CFrame.Angles(0, math.rad(degrees), 0):VectorToWorldSpace(direction)
		for distance = 0, APPROACH_MAX, APPROACH_STEP do
			local point = flat(center) + ray * distance
			if locked(point, sea) then
				break
			elseif not SeaRoute.nearLand(point, RouteConfig.HardClearance + APPROACH_STEP, sea) then
				return point
			end
		end
	end
	return nil
end

return SeaRoute
