--!strict
-- Rumus Multiplayer Scaling (hitungan murni). Angka: CrewScalingConfig.
-- Dipakai pengisi pulau, container, Treasure, musuh, Aggressive Wave, dan simulasi balancing.
-- `settings` = Config.CrewScaling, atau angka percobaan dari simulasi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local FIRST_ISLAND_LAYER = 2

export type ShipSpawn = { ChancePerCell: { [number]: number }, MaxPerLayer: { [number]: number } }

export type Settings = typeof(Config.CrewScaling)

local CrewScaling = {}

local function bonus(players: number, perPlayer: number): number
	return math.max(players - 1, 0) * perPlayer
end

-- Bulatkan acak sesuai pecahannya (1,3 = 30% jadi 2), supaya tambahan kecil tetap terasa pada jumlah kecil.
local function roundRandom(random: Random, value: number): number
	local whole = math.floor(value)
	local fraction = value - whole
	return if fraction > 0 and random:NextNumber() < fraction then whole + 1 else whole
end

-- Tool tambahan di satu pulau. `average` = jumlah tool rata-rata pulau itu untuk 1 pemain.
function CrewScaling.extraTools(random: Random, average: number, players: number, settings: Settings): number
	return roundRandom(random, average * bonus(players, settings.PerExtraPlayer.Tools))
end

-- Musuh darat tambahan di satu pulau. `average` = jumlah musuh rata-rata pulau itu untuk 1 pemain.
function CrewScaling.extraEnemies(random: Random, average: number, players: number, settings: Settings): number
	return roundRandom(random, average * bonus(players, settings.PerExtraPlayer.EnemyCount))
end

-- EnemiesConfig.ShipSpawn untuk satu undian layer: peluang per sel dan batas kapal sama-sama naik.
function CrewScaling.shipSpawn(random: Random, spawn: ShipSpawn, players: number, settings: Settings): ShipSpawn
	local multiplier = 1 + bonus(players, settings.PerExtraPlayer.EnemyCount)
	local scaled: ShipSpawn = { ChancePerCell = {}, MaxPerLayer = {} }
	for layer, chance in spawn.ChancePerCell do
		scaled.ChancePerCell[layer] = math.min(chance * multiplier, 1)
	end
	for layer, limit in spawn.MaxPerLayer do
		scaled.MaxPerLayer[layer] = roundRandom(random, limit * multiplier)
	end
	return scaled
end

-- Pengali HP musuh darat & kapal Roaming (kapal wave tidak memakainya).
function CrewScaling.enemyHealth(players: number, settings: Settings): number
	return 1 + bonus(players, settings.PerExtraPlayer.EnemyHealth)
end

-- Pengali isi container & jatuhan.
function CrewScaling.resources(players: number, settings: Settings): number
	return 1 + bonus(players, settings.PerExtraPlayer.Resources)
end

-- Terapkan pengali di atas pada satu tumpukan resource.
function CrewScaling.amount(random: Random, amount: number, multiplier: number): number
	return roundRandom(random, amount * multiplier)
end

-- Tier peti setelah dinaikkan. `order` = TreasureConfig.Order (rendah ke tinggi).
function CrewScaling.treasure(
	random: Random,
	baseId: string,
	order: { string },
	players: number,
	settings: Settings
): string
	local base = table.find(order, baseId) or 1
	local tiers = roundRandom(random, bonus(players, settings.PerExtraPlayer.TreasureTier))
	return order[math.min(base + tiers, #order)]
end

-- Bobot jenis tool: makin dalam layernya (dan sedikit dari jumlah pemain), makin condong ke tier tinggi.
function CrewScaling.toolWeights(
	loot: { [string]: number },
	layer: number,
	players: number,
	settings: Settings
): { [string]: number }
	local push = math.max(layer - FIRST_ISLAND_LAYER, 0) * settings.ToolTierPerLayer
		+ bonus(players, settings.PerExtraPlayer.ToolTier)
	local weights: { [string]: number } = {}
	for toolId, weight in loot do
		weights[toolId] = weight * math.exp((Config.Tools.Tools[toolId].Tier - 1) * push)
	end
	return weights
end

-- AggressiveWaveConfig.Score dengan ambang yang mengikuti loot kru.
-- Satu tier peti bernilai +-2x tier sebelumnya, jadi peluang naik tier = kenaikan nilai harta rata-rata.
function CrewScaling.waveScore(score: any, players: number, settings: Settings): any
	local supplies = CrewScaling.resources(players, settings)
	local scaled = table.clone(score)
	scaled.TreasureFull = score.TreasureFull * (1 + bonus(players, settings.PerExtraPlayer.TreasureTier))
	scaled.EnoughSupplies = {}
	for resource, enough in score.EnoughSupplies do
		scaled.EnoughSupplies[resource] = enough * supplies
	end
	return scaled
end

-- AggressiveWaveConfig.Strength: persediaan yang lebih banyak karena ukuran kru tidak dihitung sebagai kekuatan tambahan.
function CrewScaling.waveStrength(strength: any, players: number, settings: Settings): any
	local supplies = CrewScaling.resources(players, settings)
	local scaled = table.clone(strength)
	scaled.CannonballsPerShip = strength.CannonballsPerShip * supplies
	scaled.HealthPerWood = strength.HealthPerWood / supplies
	return scaled
end

return CrewScaling
