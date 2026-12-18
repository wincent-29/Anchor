--!strict
-- Penentu aksi kru AI (hitungan murni, tanpa membaca dunia). Dipakai CrewAiService dan simulasi CrewAiSim.
-- Masukan: Situation (dibuat Perception). Keluaran: nama aksi dengan skor tertinggi + semua skornya.
-- Angka: AICrewConfig.Brain. Aksi baru = 1 nama di Order + skornya di `scores` + 1 entri ACTIONS di CrewAiService.

export type Downed = {
	Distance: number, -- dari AI
	SecondsLeft: number,
	EnemyDistance: number, -- musuh terdekat dari teman yang tumbang
	IsPlayer: boolean,
}
export type Situation = {
	HealthRatio: number,
	WalkSpeed: number,
	EnemyDistance: number, -- math.huge bila tidak ada musuh yang boleh dilawan
	Downed: Downed?,
	Current: string?, -- aksi yang sedang berjalan
}

local MIN_SPEED = 0.1

local Brain = {}

-- Urutan = pemenang bila skornya sama.
Brain.Order = { "Survive", "Revive", "Protect", "Fight", "Order" }

-- Sisa waktu teman yang tumbang setelah AI sampai di sana.
function Brain.spareSeconds(downed: Downed, walkSpeed: number): number
	return downed.SecondsLeft - downed.Distance / math.max(walkSpeed, MIN_SPEED)
end

function Brain.decide(situation: Situation, settings: any): (string, { [string]: number })
	local weights = settings.Weights
	local scores: { [string]: number } = { Survive = 0, Revive = 0, Protect = 0, Fight = 0, Order = weights.Order }

	if situation.HealthRatio < settings.LowHealthRatio and situation.EnemyDistance <= settings.DangerRadius then
		scores.Survive = weights.Survive
	end
	if situation.EnemyDistance <= settings.FightRange then
		scores.Fight = weights.Fight
	end

	local downed = situation.Downed
	if downed then
		local factor = if downed.IsPlayer then 1 else settings.CrewAiFactor
		if downed.EnemyDistance > settings.ReviveSafeRadius then
			scores.Revive = weights.Revive * factor
		else
			local emergency = Brain.spareSeconds(downed, situation.WalkSpeed) <= settings.EmergencySeconds
			scores.Revive = (if emergency then weights.EmergencyRevive else weights.UnsafeRevive) * factor
			scores.Protect = weights.Protect * factor
		end
	end

	local current = situation.Current
	if current and (scores[current] or 0) > 0 then
		scores[current] += settings.StickyBonus
	end

	local best = Brain.Order[1]
	for _, name in Brain.Order do
		if scores[name] > scores[best] then
			best = name
		end
	end
	return best, scores
end

return Brain
