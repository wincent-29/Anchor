--!strict
-- Lighthouse Point, side quest "Relight the Lighthouse" (ide user): bawa lentera Eternal Flame ke puncak mercusuar dan
-- nyalakan lampunya. Lenteranya tidak habis. Bisa sebelum maupun sesudah Beacon menyala.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local BeaconMission = require(script.Parent.BeaconMission)
local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local LighthouseKeeper = {}

-- Api abadi yang sama dengan di kuil (Part "Fire1" di model pulau), dengan cahaya lebih jauh.
local function ignite(ctx: QuestContext.Context, at: CFrame, look: any)
	local visual = ctx.Island:FindFirstChild("Model")
	local source = visual and visual:FindFirstChild("Fire1")
	local fire = if source and source:IsA("BasePart")
		then source:Clone()
		else QuestProps.block(ctx, "LighthouseFire", at, Vector3.new(2.6, 0.2, 2.6), Config.Beacon.Color)
	fire.Name = "LighthouseFire"
	fire.CFrame = at
	local light = fire:FindFirstChildOfClass("PointLight") or Instance.new("PointLight")
	light.Color = Config.Beacon.Color
	light.Range = look.Range
	light.Brightness = look.Brightness
	light.Parent = fire
	fire.Parent = ctx:Folder()
end

function LighthouseKeeper.start(ctx: QuestContext.Context, mission: BeaconMission.Mission)
	local config, text = ctx.Config.Keeper, ctx.Text.Keeper
	local lantern = mission.Lantern
	assert(lantern, "[Quest] Relight the Lighthouse butuh misi Flame Carrier")
	local card = ctx:Card("Keeper", text.Title, 3)
	local guard = ctx:Guard("LighthouseKeeper")
	local lamp = ctx:Place("LighthouseLamp")
	local talked, lit, joined = false, false, false
	local prompt: ProximityPrompt

	local function refresh()
		if joined or not (talked or lit) then
			return
		elseif lit then
			card:Set({ Step = 3, Objective = text.Return, Marker = guard.Model:GetPivot().Position })
		elseif lantern:State() == "Carried" then
			card:Set({ Step = 2, Objective = text.Light, Marker = lamp.Position })
		else
			card:Set({ Step = 1, Objective = text.Fetch, Marker = lantern:Position() })
		end
	end
	local function light()
		if lit then
			return
		end
		lit = true
		prompt.Enabled = false
		ignite(ctx, lamp * CFrame.new(config.FireOffset), config.Fire)
		ctx:Banner(text.Lit)
		refresh()
	end

	prompt = ctx:Prompt(lamp, {
		Action = text.Prompt,
		Object = text.Lamp,
		Hold = config.LightHold,
		Distance = config.LampDistance,
	}, function(player)
		if lantern:Holder() == player then
			light()
		else
			ctx:Tell(player, text.NeedFlame)
		end
	end)
	lantern:AddDropoff(lamp.Position, config.LampDistance + 4, function()
		if lit then
			return false
		end
		light()
		return true
	end)
	lantern:OnChanged(refresh)
	guard:OnTalk(function()
		if joined then
			return
		elseif lit then
			joined = true
			guard:Say(text.Thanks)
			guard:Recruit()
			card:Done()
			return
		end
		talked = true
		guard:Say(text.Ask)
		refresh()
	end)
	ctx:OnSkip(function(player)
		if joined then
			return false
		elseif lit then
			guard:Talk(player)
		else
			light()
		end
		return true
	end)
end

return LighthouseKeeper
