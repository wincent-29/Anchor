--!strict
-- Hitungan murni Fortress, tanpa membaca dunia.

local FortMath = {}

-- HP satu bagian Fortress setelah tambahan Workshop.
function FortMath.sectionHealth(base: number, bonusPercent: number): number
	return base * (1 + bonusPercent / 100)
end

-- Damage senjata kru setelah latihan di Barracks.
function FortMath.trainedDamage(damage: number, bonusPercent: number): number
	return damage * (1 + bonusPercent / 100)
end

return FortMath
