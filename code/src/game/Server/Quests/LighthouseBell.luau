--!strict
-- Lighthouse Point, side quest "The Silent Bell" *(AI)*: cari pemukul lonceng di Oil House, pasang, lalu bunyikan.
-- Bisa dimulai tanpa bicara dulu.

local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local LighthouseBell = {}

local function swing(ctx: QuestContext.Context, bell: any)
	local info = TweenInfo.new(bell.Seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, bell.Swings, true)
	for _, part in ctx:Meshes(bell.Mesh) do
		local pivot = part.CFrame.Rotation + part.Position + Vector3.yAxis * part.Size.Y / 2
		local turned = pivot * CFrame.Angles(math.rad(bell.Degrees), 0, 0)
		ctx:Tween(part, info, { CFrame = turned * pivot:ToObjectSpace(part.CFrame) })
	end
end

function LighthouseBell.start(ctx: QuestContext.Context)
	local config, text = ctx.Config.Bell, ctx.Text.Bell
	local card = ctx:Card("Bell", text.Title, 3)
	local guard = ctx:Guard("BellRinger")
	local bellAt = ctx:Place("FogBell")
	local clapperAt: Vector3 = ctx.Plan.Places.BellClapper.Position
	local step = 1 -- 1 cari, 2 pasang, 3 bunyikan, 4 selesai
	local prompt: ProximityPrompt

	local function refresh()
		if step == 1 then
			card:Set({ Step = 1, Objective = text.Find, Marker = ctx:At(clapperAt).Position })
		elseif step == 2 then
			card:Set({ Step = 2, Objective = text.Repair, Marker = bellAt.Position })
		elseif step == 3 then
			card:Set({ Step = 3, Objective = text.Ring, Marker = bellAt.Position })
		end
	end

	local take = QuestProps.pickup(
		ctx,
		"BellClapper",
		clapperAt,
		config.ClapperSize,
		config.ClapperColor,
		text.ClapperLabel,
		text.Take,
		function()
			step = 2
			prompt.Enabled = true
			refresh()
		end
	)
	prompt = ctx:Prompt(bellAt * CFrame.new(0, 3, 0), {
		Action = text.RepairPrompt,
		Object = text.BellLabel,
		Hold = config.RepairHold,
	}, function()
		if step == 2 then
			step = 3
			prompt.ActionText = text.RingPrompt
			prompt.HoldDuration = 0
			refresh()
		elseif step == 3 then
			step = 4
			prompt.Enabled = false
			swing(ctx, config.Swing)
			ctx:Banner(text.Rung)
			guard:Say(text.Join)
			guard:Recruit()
			card:Done()
		end
	end)
	prompt.Enabled = false

	guard:OnTalk(function()
		if step < 4 then
			guard:Say(text.Ask)
			refresh()
		end
	end)
	ctx:OnSkip(function(player)
		if step >= 4 then
			return false
		end
		ctx:Press(if step == 1 then take else prompt, player)
		return true
	end)
end

return LighthouseBell
