--!strict
-- Menentukan JUMLAH isi tiap pulau (container, tool, tanda X, musuh darat) secara berbobot. Angka: IslandContentConfig.
-- Hanya menghitung; yang menaruh benda di titik spawn adalah IslandContentService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ContentTypes = require(ReplicatedStorage.Shared.Config.IslandContentConfig)

local ContentConfig = Config.IslandContent
local BiasConfig = ContentConfig.Bias

local FIRST_ISLAND_LAYER = 2

export type Plan = { Containers: number, Tools: number, Marks: number, Enemies: number }
export type Planner = { next: (islandType: string, layer: number) -> Plan }

local IslandPlanner = {}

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

-- Undi jumlah. `bias` > 0 condong ke jumlah banyak. Hasil kedua = keberuntungan (-1 pelit .. 1 murah hati).
local function rollCount(random: Random, counts: ContentTypes.Counts, bias: number): (number, number)
	local low, high = math.huge, -math.huge
	for count in counts do
		low, high = math.min(low, count), math.max(high, count)
	end
	local function position(count: number): number
		return if high > low then (count - low) / (high - low) else 0.5
	end

	local weights: ContentTypes.Counts = {}
	local total, average = 0, 0
	for count, weight in counts do
		weights[count] = weight * math.exp(bias * position(count))
		total += weight
		average += weight * position(count)
	end
	local picked = IslandPlanner.pick(random, weights)
	return picked, math.clamp((position(picked) - average / total) * 2, -1, 1)
end

-- Satu planner untuk satu kali pembagian seluruh peta; ia mengingat seberapa murah hati pulau sebelumnya.
function IslandPlanner.new(random: Random, mode: string?): Planner
	local sessionLuck = 0
	local modeBias = if mode then BiasConfig.Mode[mode] or 0 else 0

	local planner = {}
	function planner.next(islandType: string, layer: number): Plan
		local content = ContentConfig.Types[islandType]
		local base = modeBias + (layer - FIRST_ISLAND_LAYER) * BiasConfig.PerLayer - sessionLuck * BiasConfig.Session
		local containers, containerLuck = rollCount(random, content.Containers, base)
		local rewardBias = base - containerLuck * BiasConfig.Island
		local tools, toolLuck = rollCount(random, content.Tools, rewardBias)
		local marks, markLuck = rollCount(random, content.Marks, rewardBias)
		sessionLuck = math.clamp(sessionLuck + (containerLuck + toolLuck + markLuck) / 3, -1, 1)
		-- Musuh: mode sulit & layer luar condong banyak; tidak dipengaruhi keberuntungan sesi.
		local enemies =
			rollCount(random, content.Enemies, (layer - FIRST_ISLAND_LAYER) * BiasConfig.PerLayer - modeBias)
		return { Containers = containers, Tools = tools, Marks = marks, Enemies = enemies }
	end
	return planner
end

return IslandPlanner
