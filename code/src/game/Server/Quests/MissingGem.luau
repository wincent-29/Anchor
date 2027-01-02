--!strict
-- Misi Beacon "Missing Gem" (Raider Outpost, Smuggler's Den): Beacon Gem disimpan di markas musuh. Ambil, bawa dengan dua
-- tangan, pasang di monolith. Musuhnya padat, jadi tidak ada musuh tambahan. Kapten tidak wajib dikalahkan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local BeaconMission = require(script.Parent.BeaconMission)
local QuestCarry = require(script.Parent.QuestCarry)
local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local BeaconConfig = Config.Beacon

local MissingGem = {}

local function buildGem(look: any): Model
	local model = Instance.new("Model")
	model.Name = "BeaconGem"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(1, 0.2, 1)
	root.Transparency = 1
	root.Parent = model
	local crystal = Instance.new("Part")
	crystal.Name = "Crystal"
	crystal.Material = Enum.Material.Neon
	crystal.Color = BeaconConfig.Color
	crystal.Size = Vector3.one * look.Size
	-- Kubus berdiri di sudutnya = kristal.
	crystal.CFrame = CFrame.new(0, look.Size * 0.87, 0)
		* CFrame.Angles(math.atan(1 / math.sqrt(2)), 0, 0)
		* CFrame.Angles(0, 0, math.rad(45))
	crystal.Parent = model
	QuestProps.glow(
		crystal,
		{ Color = BeaconConfig.Color, Range = look.Range, Brightness = look.Brightness, SparkleRate = look.SparkleRate }
	)
	model.PrimaryPart = root
	return model
end

function MissingGem.start(ctx: QuestContext.Context, stage: BeaconMission.Stage): BeaconMission.Mission
	local settings, text = stage.Settings, stage.Text
	local gem = QuestCarry.new(ctx, {
		Model = buildGem(settings.Gem),
		Home = ctx:At(ctx.Config.GemHome),
		Key = "BeaconGem",
		Label = text.Label,
		Prompt = { Action = text.Take, Object = text.Label, Hold = settings.TakeHold },
		Settings = settings.Carry,
	})
	local beaconAt = QuestProps.beaconSpot(ctx)
	local prompt: ProximityPrompt

	local function refresh()
		if stage.IsFinished() then
			return
		end
		local state = gem:State()
		prompt.ActionText = if state == "Carried" then text.Place else text.Inspect
		prompt.HoldDuration = if state == "Carried" then settings.PlaceHold else 0
		if state == "Carried" then
			stage.Card:Set({ Step = 2, Objective = text.Carry, Marker = ctx.Beacon.Position })
		elseif state == "Dropped" then
			stage.Card:Set({ Step = 2, Objective = text.PickUp, Marker = gem:Position() })
		else
			stage.Card:Set({ Step = 1, Objective = text.Find, Marker = gem:Position() })
		end
	end
	local function install()
		if stage.IsFinished() then
			return
		end
		prompt.Enabled = false
		gem:Consume()
		stage.Finish()
	end

	prompt = ctx:Prompt(beaconAt, {
		Action = text.Inspect,
		Object = text.Monolith,
		Distance = BeaconConfig.ActivationDistance,
	}, function(player)
		if gem:Holder() == player then
			install()
		else
			ctx:Tell(player, text.Hint)
		end
	end)
	gem:AddDropoff(beaconAt.Position, BeaconConfig.ActivationDistance + 4, function()
		if stage.IsFinished() then
			return false
		end
		install()
		return true
	end)
	gem:OnChanged(function()
		if gem:State() == "Carried" then
			ctx:Banner(text.Taken)
		end
		refresh()
	end)
	ctx:OnLit(function()
		prompt.Enabled = false
		gem:Consume()
	end)
	refresh()

	return {
		Skip = function(): boolean
			if stage.IsFinished() then
				return false
			end
			install()
			return true
		end,
	}
end

return MissingGem
