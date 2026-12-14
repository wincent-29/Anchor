--!strict
-- Rumus skor peluang pulang 0..100 (hitungan murni). Skor = jumlah (nilai 0..1 x bobot).
-- Dipakai ReturnIntentService dan simulasi balancing. Angka: AggressiveWaveConfig.Score.
-- Homeward = meter 0..1 yang terisi pelan selama kapal pulang dan turun pelan selain itu (homewardPull -> advance).

export type Settings = {
	Weights: { [string]: number },
	TreasureFull: number,
	EnoughSupplies: { [string]: number },
	FillSeconds: number,
	DrainSeconds: number,
	HeadingMinDot: number,
	HeadingFullDot: number,
	ApproachMinSpeed: number,
	ApproachFullRatio: number,
}
export type Situation = {
	TreasureGold: number,
	Supplies: { [string]: number }, -- stok kapal + semua Backpack
	Homeward: number, -- 0..1, dari ReturnScore.advance
}

local MIN_SECONDS = 0.01 -- FillSeconds / DrainSeconds 0 = seketika

local ReturnScore = {}

ReturnScore.Order = { "Treasure", "Shortage", "Homeward" }

-- Seberapa jelas kapal sedang pulang saat ini (0..1). `facing` = kecocokan haluan dengan arah Fortress (1 = lurus),
-- `closingSpeed` = laju jarak ke Fortress mengecil (studs/dtk).
function ReturnScore.homewardPull(facing: number, closingSpeed: number, maxSpeed: number, settings: Settings): number
	if closingSpeed < settings.ApproachMinSpeed then
		return 0
	end
	local span = settings.HeadingFullDot - settings.HeadingMinDot
	local heading = math.clamp((facing - settings.HeadingMinDot) / span, 0, 1)
	return heading * math.clamp(closingSpeed / (maxSpeed * settings.ApproachFullRatio), 0, 1)
end

-- Meter Homeward setelah `dt` detik: terisi sebesar `pull`, atau turun bila kapal tidak sedang pulang.
function ReturnScore.advance(meter: number, pull: number, dt: number, settings: Settings): number
	local rate = if pull > 0
		then pull / math.max(settings.FillSeconds, MIN_SECONDS)
		else -1 / math.max(settings.DrainSeconds, MIN_SECONDS)
	return math.clamp(meter + rate * dt, 0, 1)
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
		Shortage = shortage(situation.Supplies, settings),
		Homeward = situation.Homeward,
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
