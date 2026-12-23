--!strict
-- Menentukan JUMLAH isi tiap pulau (container, tool, tanda X, musuh darat) secara berbobot. Angka: IslandContentConfig.
-- Hanya menghitung; yang menaruh benda di titik spawn adalah IslandContentService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local ContentTypes = require(ReplicatedStorage.Shared.Config.IslandContentConfig)

local ContentConfig = Config.IslandContent

local FIRST_ISLAND_LAYER = Config.World.Map.FirstIslandLayer

export type Plan = { Containers: number, Tools: number, Marks: number, Enemies: number }
export type Planner = { next: (islandType: string, layer: number, prefabId: string) -> Plan }

local IslandPlanner = {}

-- Isi khusus satu prefab pulau (kosong bila mengikuti tipenya).
function IslandPlanner.override(prefabId: string): ContentTypes.IslandOverride
	return ContentConfig.Islands[prefabId] or {}
end

-- Undi satu kunci dari { [kunci] = bobot }.
function IslandPlanner.pick<K>(random: Random, weights: { [K]: number }): K
	local total = 0
	for _, weight in weights :: any do
		total += weight
	end
	local roll = random:NextNumber() * total
	local last: any = nil
	for key, weight in weights :: any do
		if weight > 0 then
			last = key
			roll -= weight
			if roll <= 0 then
				break
			end
		end
	end
	return last
end

-- Jenis musuh di titik ke-`index`: susunan tetap pulau itu (EnemyOrder), sisanya diundi dari `kinds`.
function IslandPlanner.enemyAt(random: Random, prefabId: string, kinds: { [string]: number }, index: number): string
	local order = IslandPlanner.override(prefabId).EnemyOrder
	return order and order[index] or IslandPlanner.pick(random, kinds)
end

-- Tool terbanyak yang muat di `spots` titik (di luar titik Treasure Map).
function IslandPlanner.toolRoom(spots: number): number
	return spots * ContentConfig.ToolDrops.ToolsPerSpot
end

-- Undi jumlah. `bias` > 0 condong ke jumlah banyak. Hasil kedua = keberuntungan (-1 pelit .. 1 murah hati),
-- ketiga = jumlah rata-rata dengan bias itu.
local function rollCount(random: Random, counts: ContentTypes.Counts, bias: number): (number, number, number)
	local low, high = math.huge, -math.huge
	for count in counts do
		low, high = math.min(low, count), math.max(high, count)
	end
	local function position(count: number): number
		return if high > low then (count - low) / (high - low) else 0.5
	end

	local weights: ContentTypes.Counts = {}
	local total, average = 0, 0
	local biasedTotal, expected = 0, 0
	for count, weight in counts do
		local biased = weight * math.exp(bias * position(count))
		weights[count] = biased
		biasedTotal += biased
		expected += biased * count
		total += weight
		average += weight * position(count)
	end
	local picked = IslandPlanner.pick(random, weights)
	return picked, math.clamp((position(picked) - average / total) * 2, -1, 1), expected / biasedTotal
end

-- Satu planner untuk satu kali pembagian seluruh peta; ia mengingat seberapa murah hati pulau sebelumnya.
-- `players` = ukuran kru.
function IslandPlanner.new(random: Random, mode: string?, players: number): Planner
	local biasConfig = ContentConfig.Bias
	local sessionLuck = 0
	local modeBias = if mode then biasConfig.Mode[mode] or 0 else 0

	local planner = {}
	function planner.next(islandType: string, layer: number, prefabId: string): Plan
		local content = ContentConfig.Types[islandType]
		local base = modeBias + (layer - FIRST_ISLAND_LAYER) * biasConfig.PerLayer - sessionLuck * biasConfig.Session
		local containers, containerLuck = rollCount(random, content.Containers, base)
		local rewardBias = base - containerLuck * biasConfig.Island
		local tools, toolLuck, averageTools = rollCount(random, content.Tools, rewardBias)
		local marks, markLuck = rollCount(random, content.Marks, rewardBias)
		sessionLuck = math.clamp(sessionLuck + (containerLuck + toolLuck + markLuck) / 3, -1, 1)
		-- Musuh: mode sulit & layer luar condong banyak; tidak dipengaruhi keberuntungan sesi.
		local override = IslandPlanner.override(prefabId)
		local enemyCounts = if override.EnemyOrder
			then { [#override.EnemyOrder] = 1 }
			else override.Enemies or content.Enemies
		local enemies, _, averageEnemies =
			rollCount(random, enemyCounts, (layer - FIRST_ISLAND_LAYER) * biasConfig.PerLayer - modeBias)
		-- Setelah keberuntungan sesi dihitung, supaya tambahan karena ukuran kru tidak dianggap beruntung.
		tools += CrewScaling.extraTools(random, averageTools, players, Config.CrewScaling)
		enemies += CrewScaling.extraEnemies(random, averageEnemies, players, Config.CrewScaling)
		return { Containers = containers, Tools = tools, Marks = marks, Enemies = enemies }
	end
	return planner
end

return IslandPlanner
