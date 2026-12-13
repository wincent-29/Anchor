--!strict
-- Rumus skor peluang pulang 0..100 (hitungan murni). Skor = jumlah (nilai 0..1 x bobot).
-- Dipakai ReturnIntentService dan simulasi balancing. Angka: AggressiveWaveConfig.Score.

export type Settings = {
	Weights: { [string]: number },
	TreasureFull: number,
	DamageFull: number,
	EnoughSupplies: { [string]: number },
	HeadingMinDot: number,
	HeadingFullDot: number,
	HeadingMinSpeed: number,
	ApproachFullRatio: number,
}
export type Situation = {
	TreasureGold: number,
	HealthLost: number, -- 0..1 bagian HP kapal yang hilang
	Supplies: { [string]: number }, -- stok kapal + semua Backpack
	StorageRatio: number, -- 0..1 slot stok kapal yang terpakai
	Heading: number, -- 0..1, dari ReturnScore.movement
	Approach: number,
}

local ReturnScore = {}

ReturnScore.Order = { "Treasure", "Damage", "Shortage", "Storage", "Heading", "Approach" }

-- Nilai haluan & laju mendekat (0..1). `dot` = kecocokan arah gerak dengan arah Fortress (1 = lurus ke sana).
function ReturnScore.movement(speed: number, dot: number, maxSpeed: number, settings: Settings): (number, number)
	if speed < settings.HeadingMinSpeed then
		return 0, 0
	end
	local span = settings.HeadingFullDot - settings.HeadingMinDot
	local closing = speed * dot / (maxSpeed * settings.ApproachFullRatio)
	return math.clamp((dot - settings.HeadingMinDot) / span, 0, 1), math.clamp(closing, 0, 1)
end

-- Persediaan yang paling kurang yang dihitung.
local function shortage(supplies: { [string]: number }, settings: Settings): number
	local worst = 0
	for resource, enough in settings.EnoughSupplies do
		worst = math.max(worst, 1 - math.clamp((supplies[resource] or 0) / enough, 0, 1))
	end
	return worst
end

-- Skor total dan poin tiap bagian.
function ReturnScore.calculate(situation: Situation, settings: Settings): (number, { [string]: number })
	local values: { [string]: number } = {
		Treasure = math.clamp(situation.TreasureGold / settings.TreasureFull, 0, 1),
		Damage = math.clamp(situation.HealthLost / settings.DamageFull, 0, 1),
		Shortage = shortage(situation.Supplies, settings),
		Storage = situation.StorageRatio,
		Heading = situation.Heading,
		Approach = situation.Approach,
	}
	local score = 0
	local points: { [string]: number } = {}
	for _, name in ReturnScore.Order do
		points[name] = values[name] * settings.Weights[name]
		score += points[name]
	end
	return score, points
end

return ReturnScore
