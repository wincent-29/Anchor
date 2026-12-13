--!strict
-- Ringkasan PlayerStats (semua mode digabung) untuk Quick Stats di Play Menu.

local Types = require(script.Parent.Parent.Types)

local StatsSummary = {}

function StatsSummary.of(stats: Types.PlayerStats): Types.MemberStats
	local played, won, bestStreak = 0, 0, 0
	for _, mode in stats.Modes do
		played += mode.Played
		won += mode.Won
		bestStreak = math.max(bestStreak, mode.BestWinStreak)
	end
	return {
		Played = played,
		Won = won,
		BestWinStreak = bestStreak,
		EnemiesKilled = stats.Totals.EnemiesKilled,
		Repairs = stats.Totals.Repairs,
	}
end

return StatsSummary
