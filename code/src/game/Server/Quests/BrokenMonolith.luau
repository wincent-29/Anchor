--!strict
-- Misi Beacon "Broken Monolith" (Shipbreaker Yard, Abandoned Harbor): nyalakan ulang monolith, lalu jaga selama dayanya terisi.
--   Broken -> Charging (musuh kabut datang, sebagian memukuli monolith) -> penuh = selesai
--   HP monolith habis -> Stalled: sebagian daya hilang, tidak bisa dirusak, tinggal dinyalakan ulang. Tidak ada kondisi gagal.
-- Tidak ada pemain di dekatnya = semuanya dijeda, bukan mundur.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local Targets = require(script.Parent.Parent.Enemies.Targets)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local BeaconMission = require(script.Parent.BeaconMission)
local FogSpawner = require(script.Parent.FogSpawner)
local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local BeaconConfig = Config.Beacon
local FULL = 100

local BrokenMonolith = {}

-- Titik di sekeliling kaki monolith yang dituju musuh; tengahnya sendiri tertutup batu, jadi tidak punya jalur.
local function buildPads(ctx: QuestContext.Context, settings: any): { BasePart }
	local pads: { BasePart } = {}
	local foot = ctx:Place("Beacon")
	for index = 1, settings.Pads do
		local angle = CFrame.Angles(0, 2 * math.pi * index / settings.Pads, 0)
		local at = foot * angle * CFrame.new(0, settings.PadHeight, -settings.PadRadius)
		local pad = QuestProps.block(ctx, "MonolithPad", at, Vector3.one, BeaconConfig.Color)
		pad.Transparency = 1
		table.insert(pads, pad)
	end
	return pads
end

function BrokenMonolith.start(ctx: QuestContext.Context, stage: BeaconMission.Stage): BeaconMission.Mission
	local settings, text = stage.Settings, stage.Text
	local maxHealth =
		math.round(settings.Health * CrewScaling.enemyHealth(GameSessionService:GetCrewSize(), Config.CrewScaling))
	local state: "Broken" | "Charging" | "Stalled" | "Ready" = "Broken"
	local health = maxHealth
	local power = 0
	local shown = -1
	local paused = false
	local center = ctx:Place("Beacon").Position
	local pads = buildPads(ctx, settings)
	local beaconAt = QuestProps.beaconSpot(ctx)
	local sign = QuestProps.block(ctx, "MonolithSign", beaconAt, Vector3.one, BeaconConfig.Color)
	sign.Transparency = 1
	local label = WorldLabel.create(sign, "", { Height = settings.LabelHeight, MaxDistance = 140, OnTop = true })
	local prompt: ProximityPrompt
	local fog = FogSpawner.new(ctx, {
		Settings = settings.Fog,
		Kinds = ctx.Config.FogKinds,
		Focus = function()
			return center
		end,
		Prey = ctx.Beacon,
	})

	local function refresh()
		if stage.IsFinished() then
			return
		end
		stage.SetPower(power / FULL)
		local integrity = math.ceil(health / maxHealth * FULL)
		label.Text = if state == "Charging" then text.Integrity:format(integrity) else ""
		local percent = math.floor(power)
		if state == "Charging" then
			stage.Card:Set({
				Step = 2,
				Objective = if paused then text.Paused else text.Defend:format(integrity),
				Progress = percent,
				Goal = FULL,
				Marker = ctx.Beacon.Position,
			})
		else
			local objective = if state == "Stalled" then text.Again else text.Restart
			stage.Card:Set({
				Step = if state == "Stalled" then 2 else 1,
				Objective = objective,
				Marker = ctx.Beacon.Position,
			})
		end
	end

	local function start()
		if state ~= "Broken" and state ~= "Stalled" then
			return
		end
		state = "Charging"
		health = maxHealth
		prompt.Enabled = false
		fog:SetActive(true)
		ctx:Banner(text.Started)
		refresh()
	end
	local function stop()
		state = "Ready"
		prompt.Enabled = false
		label.Text = ""
		fog:Clear()
	end
	local function finish()
		if state ~= "Ready" then
			stop()
			stage.Finish()
		end
	end
	local function damage(amount: number)
		if state ~= "Charging" then
			return
		end
		health -= amount
		if health <= 0 then
			state = "Stalled"
			power = math.max(power - settings.StallLoss, 0)
			fog:SetActive(false)
			prompt.Enabled = true
			ctx:Banner(text.Stalled)
		end
		refresh()
	end

	prompt = ctx:Prompt(beaconAt, {
		Action = text.Prompt,
		Object = text.Monolith,
		Hold = settings.RestartHold,
		Distance = BeaconConfig.ActivationDistance,
	}, start)
	ctx:Add(Targets.addSource(function()
		local list: { Targets.Candidate } = {}
		if state == "Charging" and not paused then
			for _, pad in pads do
				table.insert(list, { Key = ctx.Beacon, Root = pad, Bait = true, Damage = damage })
			end
		end
		return list
	end))
	ctx:Every(settings.Tick, function(dt)
		if state ~= "Charging" then
			return
		end
		local alone = #ctx:Nearby(center, settings.PauseDistance) == 0
		if alone ~= paused then
			paused = alone
			fog:SetActive(not alone)
			refresh()
		end
		if paused then
			return
		end
		power = math.min(power + dt * FULL / settings.ChargeSeconds, FULL)
		if power >= FULL then
			finish()
		elseif math.floor(power) ~= shown then
			shown = math.floor(power)
			refresh()
		end
	end)
	ctx:OnLit(stop)
	refresh()

	return {
		Skip = function(): boolean
			if state == "Ready" then
				return false
			elseif state == "Broken" then
				start()
			else
				finish()
			end
			return true
		end,
	}
end

return BrokenMonolith
