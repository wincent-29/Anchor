--!strict
-- Hitungan murni bangunan Titik Bangun, dipakai game dan simulasi (Simulations/FortressSim).
-- `stats` = satu baris Levels di FortBuildsConfig.

type Stats = { [string]: number }

local FortMath = {}

-- Damage rata-rata per detik bila semua tembakan kena.
function FortMath.damagePerSecond(stats: Stats): number
	return (stats.Guards or 1) * stats.Damage / stats.Reload
end

-- Pengali kecepatan kapal musuh di dalam jaring.
function FortMath.slowFactor(stats: Stats): number
	return 1 - stats.SlowPercent / 100
end

-- Damage yang masuk ke Fortress setelah ditahan bangunan gerbang (`armor` 0..1).
function FortMath.damageTaken(amount: number, armor: number): number
	return amount * (1 - math.clamp(armor, 0, 1))
end

-- Gold untuk membangun dari nol sampai `level`.
function FortMath.totalCost(levels: { Stats }, level: number): number
	local sum = 0
	for index = 1, level do
		sum += levels[index].Cost
	end
	return sum
end

return FortMath
