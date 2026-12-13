--!strict
-- Map Generator hex (vault Design/Map_and_Exploration bagian 1-4). DATA MURNI: tidak membuat Instance,
-- deterministik untuk (mode, seed) yang sama sehingga peta bisa diulang saat debugging.
--
-- Langkah:
--   1. Layer 1 = Fortress di (0, 0).
--   2. Layer terluar: pilih Final Island acak; 2 tetangga cincinnya dipaksa laut kosong (ruang vessel penjaga).
--   3. Tiap layer: pilih sel pulau sesuai kuota dengan acak berbobot + penalti tetangga pulau (menyebar rata).
--   4. Tipe pulau dari bobot per layer (makin luar makin bagus).
--   5. Chained Island: maks. 1 rantai, minimal 1 Tipe 3 (Tipe 3 dijamin ada bila rantai aktif).
--   6. Smart Prefab: tidak sama dengan tetangga, prioritas prefab yang paling jarang dipakai.
--   7. Geser acak pusat pulau di dalam sel + rotasi acak agar tidak tampak kaku.
-- PENTING: semua keputusan acak hanya mengiterasi ARRAY berurutan (bukan dictionary) agar deterministik.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)

local MapConfig = Config.World.Map

export type CellKind = "Fortress" | "Island" | "Empty"
export type IslandType = "Type1" | "Type2" | "Type3" | "Final"

export type HexCell = {
	Key: string,
	Q: number,
	R: number,
	Layer: number,
	Kind: CellKind,
	IslandType: IslandType?,
	PrefabId: string?,
	ChainIndex: number?, -- urutan di Chained Island (1..n), nil bila bukan bagian rantai
	Offset: Vector3, -- geser pusat pulau dari pusat sel (XZ)
	Yaw: number, -- rotasi pulau (radian)
}

export type MapData = {
	Seed: number,
	Mode: string,
	LayerCount: number,
	HexRadius: number,
	Cells: { HexCell }, -- urut layer lalu urutan cincin
	ByKey: { [string]: HexCell },
	FinalKey: string?,
	Chain: { string }, -- key sel rantai berurutan
}

type MapSettings = typeof(MapConfig)
export type Settings = { Map: MapSettings, Modes: typeof(Config.Modes) }

local ISLAND_TYPES: { IslandType } = { "Type1", "Type2", "Type3" }

local MapGenerator = {}

local function newCell(q: number, r: number, kind: CellKind): HexCell
	return {
		Key = HexGrid.key(q, r),
		Q = q,
		R = r,
		Layer = HexGrid.layerOf(q, r),
		Kind = kind,
		Offset = Vector3.zero,
		Yaw = 0,
	}
end

local function isIsland(cell: HexCell?): boolean
	return cell ~= nil and cell.Kind == "Island"
end

-- Bobot pilih sel: makin banyak tetangga pulau, makin kecil peluangnya.
local function placementWeight(cell: HexCell, byKey: { [string]: HexCell }, map: MapSettings): number
	local crowd = 0
	for _, n in HexGrid.neighbors(cell.Q, cell.R) do
		local neighbor = byKey[HexGrid.key(n.Q, n.R)]
		if isIsland(neighbor) then
			local neighborCell = neighbor :: HexCell
			crowd += if neighborCell.Layer < cell.Layer then map.InnerNeighborWeight else 1
		end
	end
	return 1 / (1 + crowd * map.NeighborPenalty)
end

local function weightedIndex(rng: Random, weights: { number }): number
	local total = 0
	for _, w in weights do
		total += w
	end
	if total <= 0 then
		return rng:NextInteger(1, #weights)
	end
	local roll = rng:NextNumber() * total
	for index, w in weights do
		roll -= w
		if roll <= 0 then
			return index
		end
	end
	return #weights
end

local function typeWeightsFor(layer: number, map: MapSettings): { [string]: number }
	local best: { [string]: number }? = nil
	local bestLayer = -math.huge
	for weightLayer, weights in map.TypeWeights do
		if weightLayer <= layer and weightLayer > bestLayer then
			best, bestLayer = weights, weightLayer
		end
	end
	return best or { Type1 = 1 }
end

local function pickIslandType(rng: Random, layer: number, map: MapSettings): IslandType
	local weights = typeWeightsFor(layer, map)
	local list: { number } = {}
	for _, islandType in ISLAND_TYPES do
		table.insert(list, weights[islandType] or 0)
	end
	return ISLAND_TYPES[weightedIndex(rng, list)]
end

local function shuffle<T>(rng: Random, list: { T })
	for i = #list, 2, -1 do
		local j = rng:NextInteger(1, i)
		list[i], list[j] = list[j], list[i]
	end
end

-- Smart Prefab: hindari prefab yang sama dengan tetangga, utamakan yang paling jarang dipakai.
local function assignPrefab(rng: Random, cell: HexCell, byKey: { [string]: HexCell }, usage: { [string]: number })
	local pool = MapConfig.Prefabs[cell.IslandType :: string]
	if not pool or #pool == 0 then
		return
	end
	local neighborPrefabs: { [string]: boolean } = {}
	for _, n in HexGrid.neighbors(cell.Q, cell.R) do
		local neighbor = byKey[HexGrid.key(n.Q, n.R)]
		if neighbor and neighbor.PrefabId then
			neighborPrefabs[neighbor.PrefabId] = true
		end
	end

	local function leastUsed(allowNeighborDupes: boolean): { string }
		local best: { string } = {}
		local bestCount = math.huge
		for _, prefab in pool do
			if allowNeighborDupes or not neighborPrefabs[prefab.Id] then
				local count = usage[prefab.Id] or 0
				if count < bestCount then
					best, bestCount = { prefab.Id }, count
				elseif count == bestCount then
					table.insert(best, prefab.Id)
				end
			end
		end
		return best
	end

	local candidates = leastUsed(false)
	if #candidates == 0 then
		candidates = leastUsed(true)
	end
	local id = candidates[rng:NextInteger(1, #candidates)]
	cell.PrefabId = id
	usage[id] = (usage[id] or 0) + 1
end

function MapGenerator.prefabFor(cell: HexCell): any?
	local pool = MapConfig.Prefabs[cell.IslandType :: string]
	if not pool then
		return nil
	end
	for _, prefab in pool do
		if prefab.Id == cell.PrefabId then
			return prefab
		end
	end
	return nil
end

-- Geser acak pusat pulau tetap di dalam sel (memperhitungkan ukuran pulau + beting).
local function assignPlacement(rng: Random, cell: HexCell, hexRadius: number)
	local prefab = MapGenerator.prefabFor(cell)
	local footprint = 0
	if prefab then
		local size: Vector3 = prefab.Size
		local shoal = Config.World.ShoalWidth * 2
		footprint = math.sqrt((size.X + shoal) ^ 2 + (size.Z + shoal) ^ 2) / 2
	end
	local room = HexGrid.innerRadius(hexRadius) - footprint - MapConfig.IslandMargin
	local maxJitter = math.clamp(room, 0, hexRadius * MapConfig.MaxJitterRatio)
	local angle = rng:NextNumber(0, 2 * math.pi)
	local dist = math.sqrt(rng:NextNumber()) * maxJitter
	cell.Offset = Vector3.new(math.cos(angle) * dist, 0, math.sin(angle) * dist)
	cell.Yaw = rng:NextNumber(0, 2 * math.pi)
end

local function buildChain(rng: Random, islands: { HexCell }, chain: { string })
	local chainCfg = MapConfig.Chain
	if not chainCfg.Enabled or #islands < chainCfg.MinLength then
		return
	end

	-- Jamin ada Tipe 3: bila tidak ada, naikkan satu pulau dari layer terluar yang tersedia.
	local type3: { HexCell } = {}
	for _, cell in islands do
		if cell.IslandType == "Type3" then
			table.insert(type3, cell)
		end
	end
	if #type3 == 0 then
		local outer = 0
		for _, cell in islands do
			outer = math.max(outer, cell.Layer)
		end
		local outerCells: { HexCell } = {}
		for _, cell in islands do
			if cell.Layer == outer then
				table.insert(outerCells, cell)
			end
		end
		local upgraded = outerCells[rng:NextInteger(1, #outerCells)]
		upgraded.IslandType = "Type3"
		table.insert(type3, upgraded)
	end

	local anchor = type3[rng:NextInteger(1, #type3)]
	local others: { HexCell } = {}
	for _, cell in islands do
		if cell ~= anchor then
			table.insert(others, cell)
		end
	end
	shuffle(rng, others)

	local length = math.min(rng:NextInteger(chainCfg.MinLength, chainCfg.MaxLength), #islands)
	local members: { HexCell } = { anchor }
	for i = 1, length - 1 do
		table.insert(members, others[i])
	end
	-- Urutan bebas (misal 1 -> 3 -> 2), asalkan memuat minimal 1 Tipe 3.
	shuffle(rng, members)
	for index, cell in members do
		cell.ChainIndex = index
		table.insert(chain, cell.Key)
	end
end

local sizeWarned = false

-- Peringatkan bila ada prefab yang lebih besar dari sel (HexRadius terlalu kecil untuk ukuran pulau).
local function validateCellSize(hexRadius: number)
	if sizeWarned then
		return
	end
	local inner = HexGrid.innerRadius(hexRadius)
	for islandType, pool in MapConfig.Prefabs do
		for _, prefab in pool do
			local size: Vector3 = prefab.Size
			local shoal = Config.World.ShoalWidth * 2
			local footprint = math.sqrt((size.X + shoal) ^ 2 + (size.Z + shoal) ^ 2) / 2 + MapConfig.IslandMargin
			if footprint > inner then
				sizeWarned = true
				warn(
					`[MapGenerator] Prefab {islandType}/{prefab.Id} (radius ~{math.ceil(footprint)}) lebih besar dari sel`
						.. ` (radius dalam {math.floor(inner)}). Naikkan Config.World.Map.HexRadius`
						.. ` minimal ke {math.ceil(footprint / (math.sqrt(3) / 2))}.`
				)
			end
		end
	end
end

-- `settings` hanya diisi simulasi balancing (angka percobaan).
function MapGenerator.generate(mode: string, seed: number, settings: Settings?): MapData
	local map = if settings then settings.Map else MapConfig
	local modeCfg = (if settings then settings.Modes else Config.Modes).Modes[mode]
	assert(modeCfg, `[MapGenerator] Mode tidak dikenal: {mode}`)
	local layerCount: number = modeCfg.LayerCount
	local hexRadius: number = MapConfig.HexRadius
	validateCellSize(hexRadius)
	local rng = Random.new(seed)

	local cells: { HexCell } = {}
	local byKey: { [string]: HexCell } = {}
	local islands: { HexCell } = {}
	local finalKey: string? = nil

	local function add(cell: HexCell)
		table.insert(cells, cell)
		byKey[cell.Key] = cell
	end

	add(newCell(0, 0, "Fortress"))

	for layer = 2, layerCount do
		local ring = HexGrid.ring(layer - 1)
		local ringCells: { HexCell } = {}
		for _, hex in ring do
			local cell = newCell(hex.Q, hex.R, "Empty")
			table.insert(ringCells, cell)
			add(cell)
		end

		local quota = math.clamp((modeCfg.IslandQuota[layer] or 0) :: number, 0, #ringCells)
		local blocked: { [HexCell]: boolean } = {}

		-- Final Island di layer terluar + 2 tetangga cincin dikosongkan.
		if layer == layerCount and quota > 0 then
			local index = rng:NextInteger(1, #ringCells)
			local final = ringCells[index]
			final.Kind = "Island"
			final.IslandType = "Final"
			finalKey = final.Key
			blocked[final] = true
			blocked[ringCells[(index - 2) % #ringCells + 1]] = true
			blocked[ringCells[index % #ringCells + 1]] = true
			quota -= 1
		end

		local candidates: { HexCell } = {}
		for _, cell in ringCells do
			if not blocked[cell] then
				table.insert(candidates, cell)
			end
		end

		for _ = 1, math.min(quota, #candidates) do
			local weights: { number } = {}
			for _, cell in candidates do
				table.insert(weights, placementWeight(cell, byKey, map))
			end
			local picked = table.remove(candidates, weightedIndex(rng, weights)) :: HexCell
			picked.Kind = "Island"
			picked.IslandType = pickIslandType(rng, layer, map)
			table.insert(islands, picked)
		end
	end

	local chain: { string } = {}
	buildChain(rng, islands, chain)

	local usage: { [string]: number } = {}
	for _, cell in cells do
		if cell.Kind == "Island" then
			assignPrefab(rng, cell, byKey, usage)
			assignPlacement(rng, cell, hexRadius)
		end
	end

	return {
		Seed = seed,
		Mode = mode,
		LayerCount = layerCount,
		HexRadius = hexRadius,
		Cells = cells,
		ByKey = byKey,
		FinalKey = finalKey,
		Chain = chain,
	}
end

return MapGenerator
