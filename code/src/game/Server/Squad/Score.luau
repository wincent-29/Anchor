--!strict
-- Hitungan murni: tekanan dan skor state satu AI. `config` = Config.Squad.

export type Situation = {
	Pressure: number, -- 0..1
	Wait: number, -- 0..1, lama menunggu giliran
	Flank: number, -- 0..1, sudut dari penyerang lain
	CanAttack: boolean,
	CanRecover: boolean,
	Covered: boolean, -- temannya sedang menyergap yang memukulinya
	CoverDuty: boolean,
	Current: string,
}

local Score = {}

Score.Order = { "Cover", "Recover", "Attack", "Circle" } -- pemenang bila skornya sama

-- `ratio` = damage / HP maks.
function Score.hit(config: any, pressure: number, ratio: number): number
	return math.clamp(pressure + ratio + config.Pressure.PerHit, 0, 1)
end

function Score.calm(config: any, pressure: number, sinceHit: number, dt: number): number
	if sinceHit < config.Pressure.CalmDelay then
		return pressure
	end
	return math.max(pressure - config.Pressure.CalmPerSecond * dt, 0)
end

function Score.all(config: any, situation: Situation): { [string]: number }
	local weights = config.Score
	local pressure = situation.Pressure
	local scores: { [string]: number } = {
		Circle = weights.Circle,
		Attack = 0,
		Recover = 0,
		Cover = 0,
	}
	if situation.CanAttack then
		scores.Attack = math.max(
			weights.Attack
				+ weights.AttackWait * situation.Wait
				+ weights.AttackFlank * situation.Flank
				+ weights.AttackPressure * pressure,
			0
		)
	end
	if situation.CanRecover then
		scores.Recover = weights.Recover * pressure * pressure
			+ (if situation.Covered then config.Ambush.RetreatBonus else 0)
	end
	if situation.CoverDuty then
		scores.Cover = weights.Cover
	end
	local current = situation.Current
	if (scores[current] or 0) > 0 then
		scores[current] += weights.Sticky
	end
	return scores
end

function Score.best(scores: { [string]: number }): string
	local best = "Circle"
	for _, name in Score.Order do
		if scores[name] > scores[best] then
			best = name
		end
	end
	return best
end

return Score
