--!strict
-- Sailor's Rest, side quest "Restless Captains": dua dari enam makam menyala (diundi). Bangunkan & kalahkan penghuninya, petinya
-- langsung keluar; lalu Fog Captain bangkit di Captain's Ground. Gravekeeper langsung ikut & menunjukkan questnya.

local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)
local SideRecruit = require(script.Parent.SideRecruit)

local CAPTAIN = "Captain"

type Tomb = { Name: string, Spot: CFrame, Prompt: ProximityPrompt, Woken: boolean, Done: boolean }

local SailorCaptains = {}

function SailorCaptains.start(ctx: QuestContext.Context)
	local config, text = ctx.Config.Captains, ctx.Text.Captains
	local card = ctx:Card("Captains", text.Title, 2)
	local tombs: { Tomb } = {}
	local cleared = 0
	local shown, finished = false, false
	local ground = ctx:Place("FogCaptain")

	local function refresh()
		if not shown or finished then
			return
		end
		-- Makam yang penghuninya sudah bangkit didahulukan.
		table.sort(tombs, function(a, b)
			return a.Woken and not b.Woken
		end)
		for _, tomb in tombs do
			if not tomb.Done then
				card:Set({
					Step = 1,
					Objective = if tomb.Woken then text.Fight else text.Wake,
					Progress = cleared,
					Goal = #tombs,
					Marker = tomb.Spot.Position,
				})
				return
			end
		end
		card:Set({ Step = 2, Objective = text.Captain, Marker = ground.Position })
	end
	local function reveal()
		shown = true
		refresh()
	end

	local function onTombDone(tomb: Tomb)
		if tomb.Done then
			return
		end
		tomb.Done = true
		cleared += 1
		ctx:Chest(config.TombChest, tomb.Spot)
		if cleared == #tombs then
			ctx:Banner(text.CaptainRises)
			ctx:Release(CAPTAIN)
		end
		refresh()
	end

	local function addTomb(name: string)
		local spot = ctx:Place(name)
		local glow =
			QuestProps.block(ctx, "TombGlow", spot * CFrame.new(0, 0.15, 0), config.GlowSize, config.Glow.Color)
		glow.Material = Enum.Material.Neon
		glow.Transparency = config.GlowTransparency
		QuestProps.glow(glow, config.Glow)
		local guards = {}
		for index, offset in config.GuardOffsets do
			table.insert(
				guards,
				{ Id = `{name}_{index}`, EnemyId = config.GuardId, CFrame = spot * CFrame.new(offset) }
			)
		end
		ctx:AddGroup(name, guards)
		local tomb: Tomb
		local prompt = ctx:Prompt(
			spot * CFrame.new(0, 2, 0),
			{ Action = text.Prompt, Object = text.Tomb, Hold = config.WakeHold },
			function()
				tomb.Woken = true
				tomb.Prompt.Enabled = false
				glow.Transparency = 1
				ctx:Release(name)
				reveal()
			end
		)
		tomb = { Name = name, Spot = spot, Prompt = prompt, Woken = false, Done = false }
		table.insert(tombs, tomb)
		ctx:OnProgress(name, function(dead, total)
			if dead >= total then
				onTombDone(tomb)
			end
		end)
	end

	local names = table.clone(config.Tombs)
	ctx.Random:Shuffle(names)
	for index = 1, config.LitTombs do
		addTomb(names[index])
	end
	ctx:AddGroup(CAPTAIN, { { Id = CAPTAIN, EnemyId = config.CaptainId, CFrame = ground } })
	ctx:OnProgress(CAPTAIN, function(dead, total)
		if dead >= total and not finished then
			finished = true
			ctx:Chest(config.CaptainChest, ground)
			ctx:Banner(text.Finished)
			card:Done()
		end
	end)
	SideRecruit.start(ctx, nil, reveal)
	ctx:OnSkip(function(player)
		if finished then
			return false
		end
		for _, tomb in tombs do
			if not tomb.Woken then
				ctx:Press(tomb.Prompt, player)
				return true
			elseif not tomb.Done then
				ctx:DefeatGroup(tomb.Name)
				return true
			end
		end
		ctx:DefeatGroup(CAPTAIN)
		return true
	end)
end

return SailorCaptains
