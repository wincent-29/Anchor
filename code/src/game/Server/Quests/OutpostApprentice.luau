--!strict
-- Raider Outpost, side quest "Tools of the Trade" (disetujui user): kunci dari musuh bertanda -> buka gudang senjata ->
-- ambil palu -> antar ke Blacksmith's Apprentice. Urutan bebas dimulai kapan saja; bicara dulu tidak wajib.
-- Gudangnya juga berisi satu tool, tidak pernah tier 3.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ToolPickupService = require(script.Parent.Parent.Services.ToolPickupService)
local ToolRoller = require(script.Parent.Parent.World.ToolRoller)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local KEY = "ArmoryKey"

local OutpostApprentice = {}

function OutpostApprentice.start(ctx: QuestContext.Context)
	local config, text = ctx.Config.Apprentice, ctx.Text.Apprentice
	local card = ctx:Card("Apprentice", text.Title, 4)
	local guard = ctx:Guard("SmithApprentice")
	local door = ctx:Place("ArmoryDoor")
	local hammerAt: Vector3 = ctx.Plan.Places.ArmoryHammer.Position
	local step = 1 -- 1 kunci, 2 pintu, 3 palu, 4 antar, 5 selesai
	local prompt: ProximityPrompt
	local hammer: ProximityPrompt

	local function keeperAt(): Vector3
		local model = ctx:Enemy(config.KeySpot)
		return if model then model:GetPivot().Position else ctx:Spot("Enemy", config.KeySpot).Position
	end
	local function refresh()
		if step == 1 then
			card:Set({ Step = 1, Objective = text.Key, Marker = keeperAt() })
		elseif step == 2 then
			card:Set({ Step = 2, Objective = text.Open, Marker = door.Position })
		elseif step == 3 then
			card:Set({ Step = 3, Objective = text.Hammer, Marker = ctx:At(hammerAt).Position })
		elseif step == 4 then
			card:Set({ Step = 4, Objective = text.Return, Marker = guard.Model:GetPivot().Position })
		end
	end

	local function spawnTool()
		local content = Config.IslandContent
		local toolId = ToolRoller.roll(ctx.Random, content.Types.Type2.ToolLoot, config.ToolStage, content.ToolDrops)
		if toolId then
			ctx:Add(ToolPickupService:Spawn(toolId, ctx:Place("ArmoryTool")))
		end
	end

	prompt = ctx:Prompt(door * CFrame.new(0, 3, 0), {
		Action = text.Unlock,
		Object = text.Armory,
		Hold = config.OpenHold,
	}, function(player)
		if step < 2 then
			ctx:Tell(player, text.Locked)
			refresh()
			return
		end
		prompt.Enabled = false
		step = 3
		QuestProps.swing(ctx, "ArmoryDoor", "ArmoryDoor", ctx.Plan.Places.ArmoryDoor.Position, config.Door)
		hammer.Enabled = true
		spawnTool()
		refresh()
	end)
	hammer = QuestProps.pickup(
		ctx,
		"SmithHammer",
		hammerAt,
		config.HammerSize,
		config.HammerColor,
		text.HammerLabel,
		text.Take,
		function()
			step = 4
			refresh()
		end
	)
	hammer.Enabled = false -- tidak bisa diambil menembus dinding sebelum pintunya terbuka

	guard:OnTalk(function()
		if step >= 5 then
			return
		elseif step == 4 then
			step = 5
			guard:Say(text.Thanks)
			guard:Recruit()
			card:Done()
			return
		end
		guard:Say(text.Ask)
		refresh()
	end)
	ctx:OnProgress(KEY, function(dead, total)
		if dead >= total and step == 1 then
			step = 2
			for _, player in ctx:Visitors() do
				ctx:Tell(player, text.KeyFound)
			end
			refresh()
		end
	end)
	-- Tanda di atas kepala pembawa kunci; musuhnya baru dibuat saat ada pemain yang mendekat.
	local marked: Model? = nil
	ctx:Every(1, function()
		local model = ctx:Enemy(config.KeySpot)
		if model and model ~= marked and model.PrimaryPart then
			marked = model
			WorldLabel.create(model.PrimaryPart, text.KeyLabel, { Height = config.KeyLabelHeight, MaxDistance = 60 })
		end
	end)
	ctx:OnSkip(function(player)
		if step >= 5 then
			return false
		elseif step == 1 then
			ctx:DefeatGroup(KEY)
		elseif step == 2 then
			ctx:Press(prompt, player)
		elseif step == 3 then
			ctx:Press(hammer, player)
		else
			guard:Talk(player)
		end
		return true
	end)
end

return OutpostApprentice
