--!strict
-- Raider Outpost, side quest "Clear the Watchtower": kalahkan penjaga bukit menara (kelompok "Tower") -> buka kurungan ->
-- Lookout ikut. Bicara dulu tidak wajib.

local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local TOWER = "Tower"

local OutpostLookout = {}

function OutpostLookout.start(ctx: QuestContext.Context)
	local config, text = ctx.Config.Lookout, ctx.Text.Lookout
	local card = ctx:Card("Lookout", text.Title, 2)
	local guard = ctx:Guard("Lookout")
	guard.Prompt.Enabled = false -- di balik jeruji; tombolnya di pintu kurungan
	local door = ctx:Place("CageDoor")
	local tower = ctx:Spot("Enemy", config.TowerSpot).Position
	local freed = false
	local prompt: ProximityPrompt

	local function isClear(): boolean
		local dead, total = ctx:Count(TOWER)
		return dead >= total
	end
	local function refresh()
		if freed then
			return
		end
		local dead, total = ctx:Count(TOWER)
		if dead < total then
			card:Set({ Step = 1, Objective = text.Clear, Progress = dead, Goal = total, Marker = tower })
		else
			prompt.ActionText = text.Free
			prompt.HoldDuration = config.OpenHold
			card:Set({ Step = 2, Objective = text.Open, Marker = door.Position })
		end
	end

	prompt = ctx:Prompt(door * CFrame.new(0, 3, 0), { Action = text.Talk, Object = text.Cage }, function()
		if freed then
			return
		elseif not isClear() then
			guard:Say(text.Ask)
			refresh()
			return
		end
		freed = true
		prompt.Enabled = false
		QuestProps.swing(ctx, "CageDoor", "CageDoor", ctx.Plan.Places.CageDoor.Position, config.Door)
		guard:Say(text.Join)
		guard:Recruit()
		card:Done()
	end)
	ctx:OnProgress(TOWER, refresh)
	ctx:OnSkip(function(player)
		if freed then
			return false
		elseif isClear() then
			ctx:Press(prompt, player)
		else
			ctx:DefeatGroup(TOWER)
		end
		return true
	end)
end

return OutpostLookout
