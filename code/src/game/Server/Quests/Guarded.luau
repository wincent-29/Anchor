--!strict
-- Quest semua pulau Tipe 1: monolith dijaga. Kalahkan penjaganya (kelompok "Beacon") -> Beacon bisa dinyalakan.
-- Kelompok lain di Config (mis. yang bersembunyi di teluk) tidak wajib dikalahkan. Tidak ada side quest di Tipe 1.
-- Susunan musuh: Config IslandQuests/Tier1.

local QuestContext = require(script.Parent.QuestContext)

local GUARDS = "Beacon"

local Guarded = {}

function Guarded.start(ctx: QuestContext.Context)
	local text = ctx.Text
	local card = ctx:Card("Main", ctx.Name, 2)
	local lit = false

	local function refresh()
		if lit then
			return
		end
		local dead, total = ctx:Count(GUARDS)
		local marker = ctx.Beacon.Position
		if dead < total then
			card:Set({ Step = 1, Objective = text.Defeat, Progress = dead, Goal = total, Marker = marker })
		else
			card:Set({ Step = 2, Objective = text.LightBeacon, Marker = marker })
		end
	end

	ctx:LockBeacon()
	ctx:OnProgress(GUARDS, function(dead, total)
		if dead >= total and not lit then
			ctx:UnlockBeacon()
			ctx:Banner(text.Cleared)
		end
		refresh()
	end)
	ctx:OnLit(function()
		lit = true
		card:Done()
	end)
	for name in ctx.Config.Groups do
		ctx:Release(name)
	end
	refresh()

	return {
		Skip = function(): boolean
			local dead, total = ctx:Count(GUARDS)
			if dead >= total then
				return false
			end
			ctx:DefeatGroup(GUARDS)
			return true
		end,
	}
end

return Guarded
