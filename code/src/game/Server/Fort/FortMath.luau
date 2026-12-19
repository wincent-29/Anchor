--!strict
-- Hitungan murni Fortress, dipakai game dan simulasi (Simulations/FortressSim).

local FortMath = {}

-- HP satu bagian Fortress setelah tambahan Workshop.
function FortMath.sectionHealth(base: number, bonusPercent: number): number
	return base * (1 + bonusPercent / 100)
end

-- Damage senjata kru setelah latihan di Barracks.
function FortMath.trainedDamage(damage: number, bonusPercent: number): number
	return damage * (1 + bonusPercent / 100)
end

-- Gold untuk membangun dari nol sampai `level`.
function FortMath.totalCost(levels: { { [string]: number } }, level: number): number
	local sum = 0
	for index = 1, level do
		sum += levels[index].Cost
	end
	return sum
end

-- Damage per detik dari `count` penembak bila semua tembakan kena.
function FortMath.damagePerSecond(damage: number, reload: number, count: number): number
	return count * damage / reload
end

return FortMath
