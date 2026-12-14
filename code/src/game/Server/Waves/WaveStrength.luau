--!strict
-- Kekuatan Aggressive Wave (hitungan murni, tanpa efek samping). Satuan: 1 = satu Raider Sloop.
-- kemampuan kru = min(peluru, daya tahan kapal) x faktor jumlah pemain
-- kekuatan      = campuran kekuatan dasar mode & (kemampuan x FairRatio) sebesar SupplyInfluence, lalu dijepit Min..Max.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local WaveTypes = require(ReplicatedStorage.Shared.Config.AggressiveWaveConfig)

local StrengthConfig = Config.AggressiveWave.Strength

export type Crew = { Cannonballs: number, Wood: number, ShipHealth: number, Players: number }
export type Settings = typeof(StrengthConfig)
export type Plan = { Strength: number, Ships: number, HealthScale: number }

local WaveStrength = {}

-- Hasil: kemampuan kru, lalu bagian serang dan bertahan (belum dikali faktor jumlah pemain).
function WaveStrength.capacity(crew: Crew, settings: Settings?): (number, number, number)
	local rules = settings or StrengthConfig
	local factors = rules.CrewFactor
	local attack = crew.Cannonballs / rules.CannonballsPerShip
	local defense = (crew.ShipHealth + crew.Wood * rules.HealthPerWood) / rules.HealthPerShip
	return math.min(attack, defense) * factors[math.clamp(crew.Players, 1, #factors)], attack, defense
end

-- `settings` = angka yang sudah disesuaikan ukuran kru (CrewScaling.waveStrength) atau angka percobaan simulasi.
-- `chasing` = kapal Roaming yang sudah mengejar kru; mengurangi wave supaya musuh tidak menumpuk.
function WaveStrength.plan(mode: string, layer: number, crew: Crew, chasing: number, settings: Settings?): Plan
	local all = settings or StrengthConfig
	local rules: WaveTypes.ModeStrength = all.Modes[mode] or all.Modes.Easy
	local baseline = rules.Baseline[math.clamp(layer, 1, #rules.Baseline)]
	local fair = WaveStrength.capacity(crew, all) * all.FairRatio
	local blended = baseline + (fair - baseline) * rules.SupplyInfluence
	local strength = math.clamp(blended - chasing, rules.Min, rules.Max)
	local ships = math.max(math.round(strength), 1)
	local scale = all.HealthScale
	return { Strength = strength, Ships = ships, HealthScale = math.clamp(strength / ships, scale.Min, scale.Max) }
end

return WaveStrength
