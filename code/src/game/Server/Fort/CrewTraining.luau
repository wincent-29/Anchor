--!strict
-- Bonus damage senjata kru dari Barracks (diisi FortBuildService, dibaca WeaponService & kru AI). Meriam tidak ikut.

local FortMath = require(script.Parent.FortMath)

local CrewTraining = {}

local bonusPercent = 0

function CrewTraining.setBonus(percent: number)
	bonusPercent = percent
end

function CrewTraining.apply(damage: number): number
	return FortMath.trainedDamage(damage, bonusPercent)
end

return CrewTraining
