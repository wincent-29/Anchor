--!strict
-- Peluang datangnya Aggressive Wave per undian (hitungan murni).
-- Dipakai AggressiveWaveService dan simulasi balancing. Angka: AggressiveWaveConfig.Trigger.

export type Settings = {
	BaseChance: number,
	ChancePerMiss: number,
	ChancePerBeacon: number,
}

local WaveChance = {}

local function clamp(chance: number): number
	return math.clamp(chance, 0, 1)
end

-- Peluang undian pertama setelah waktu aman habis.
function WaveChance.initial(settings: Settings): number
	return clamp(settings.BaseChance)
end

-- Peluang berikutnya setelah satu undian gagal.
function WaveChance.afterMiss(chance: number, settings: Settings): number
	return clamp(chance + settings.ChancePerMiss)
end

-- Peluang setelah kru menyalakan satu Beacon.
function WaveChance.afterBeacon(chance: number, settings: Settings): number
	return clamp(chance + settings.ChancePerBeacon)
end

return WaveChance
