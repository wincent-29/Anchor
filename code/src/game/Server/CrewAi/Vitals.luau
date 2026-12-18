--!strict
-- HP, tumbang, revive, dan muncul lagi untuk kru AI (padanan LifeService untuk pemain). Angka: AICrewConfig.Life.
-- Alur: HP habis -> "Downed" (pemain menahan H, atau AI lain menolong) -> bangkit, atau "Dead" -> muncul lagi di dek.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local Bag = require(script.Parent.Bag)
local Body = require(script.Parent.Body)
local Crew = require(script.Parent.Crew)
local Deck = require(script.Parent.Deck)
local Strength = require(script.Parent.Strength)
local Types = require(script.Parent.Types)

local CrewConfig = Config.AICrew
local LifeConfig = CrewConfig.Life
local Stats = CrewConfig.Stats
local ReviveConfig = Config.Life.Revive -- cara menolong sama dengan menolong pemain
local DISTANCE_TOLERANCE = 6 -- toleransi latensi di atas jarak prompt (studs)

type Record = {
	EndsAt: number, -- waktu server: mati (Downed) atau muncul lagi (Dead)
	Helper: any, -- Player atau Crew yang sedang menolong
	HelpUntil: number,
	Prompt: ProximityPrompt?,
	ProtectedUntil: number,
}

local Vitals = {}

local records: { [Types.Crew]: Record } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function recordOf(crew: Types.Crew): Record
	local record = records[crew]
	if not record then
		record = { EndsAt = 0, Helper = nil, HelpUntil = 0, Prompt = nil, ProtectedUntil = 0 }
		records[crew] = record
	end
	return record
end

local function setHealth(crew: Types.Crew, health: number)
	crew.Health = health
	crew.Status:SetAttribute("Health", math.ceil(health))
end

local function setState(crew: Types.Crew, state: string?, endsAt: number?)
	crew.State = state
	crew.Status:SetAttribute("StateEndsAt", endsAt)
	crew.Status:SetAttribute("State", state)
end

local function removePrompt(record: Record)
	if record.Prompt then
		record.Prompt:Destroy()
		record.Prompt = nil
	end
	record.Helper = nil
end

local function addPrompt(crew: Types.Crew, record: Record)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "RevivePrompt"
	prompt.ActionText = "Revive"
	prompt.ObjectText = crew.DisplayName
	prompt.KeyboardKeyCode = ReviveConfig.Key
	prompt.HoldDuration = ReviveConfig.HoldDuration
	prompt.MaxActivationDistance = ReviveConfig.ActivationDistance
	prompt.RequiresLineOfSight = false
	local function canHelp(player: Player): boolean
		return GameSessionService:IsMember(player)
			and not CharacterCheck.isSeated(player)
			and CharacterCheck.isNear(
				player,
				crew.Body.Root.Position,
				ReviveConfig.ActivationDistance + DISTANCE_TOLERANCE
			)
	end
	prompt.PromptButtonHoldBegan:Connect(function(player)
		if canHelp(player) then
			record.Helper = nil -- pemain mengambil alih pertolongan AI
			Vitals.startHelp(crew, player)
		end
	end)
	prompt.PromptButtonHoldEnded:Connect(function(player)
		Vitals.stopHelp(crew, player)
	end)
	prompt.Triggered:Connect(function(player)
		if canHelp(player) then
			Vitals.revive(crew)
		end
	end)
	prompt.Parent = crew.Body.Root
	record.Prompt = prompt
end

-- ===== API =====

function Vitals.secondsLeft(crew: Types.Crew): number
	return math.max(recordOf(crew).EndsAt - now(), 0)
end

-- Selama ditolong, AI tidak mati walau waktunya habis.
function Vitals.startHelp(crew: Types.Crew, helper: any): boolean
	local record = recordOf(crew)
	if crew.State ~= "Downed" or (record.Helper ~= nil and record.Helper ~= helper) then
		return false
	end
	record.Helper = helper
	record.HelpUntil = now() + ReviveConfig.HoldDuration + ReviveConfig.HoldGrace
	return true
end

function Vitals.stopHelp(crew: Types.Crew, helper: any)
	local record = recordOf(crew)
	if record.Helper == helper then
		record.Helper = nil
	end
end

function Vitals.revive(crew: Types.Crew)
	if crew.State ~= "Downed" then
		return
	end
	local record = recordOf(crew)
	removePrompt(record)
	record.ProtectedUntil = now() + LifeConfig.ProtectSeconds
	setHealth(crew, Stats.MaxHealth * LifeConfig.ReviveHealthRatio)
	setState(crew, nil, nil)
	Body.setLook(crew.Body, "Normal")
	Crew.say(crew, "Thanks")
end

-- Pulihkan HP; false bila sudah penuh atau sedang tumbang.
function Vitals.heal(crew: Types.Crew, amount: number): boolean
	if crew.State or crew.Health >= Stats.MaxHealth then
		return false
	end
	setHealth(crew, math.min(crew.Health + amount, Stats.MaxHealth))
	return true
end

-- true bila AI tumbang karena serangan ini.
function Vitals.damage(crew: Types.Crew, amount: number): boolean
	local record = recordOf(crew)
	if crew.State or amount <= 0 or now() < record.ProtectedUntil then
		return false
	end
	crew.CombatAt = os.clock()
	setHealth(crew, math.max(crew.Health - amount, 0))
	if crew.Health > 0 then
		return false
	end
	Body.stop(crew.Body)
	Body.setLook(crew.Body, "Downed")
	record.EndsAt = now() + LifeConfig.DownedSeconds
	setState(crew, "Downed", record.EndsAt)
	addPrompt(crew, record)
	Crew.say(crew, "Down")
	return true
end

-- Dipanggil tiap putaran: waktu tumbang, muncul lagi, dan pemulihan HP.
function Vitals.step(crew: Types.Crew, dt: number)
	local record = recordOf(crew)
	local time = now()
	if crew.State == "Downed" then
		if record.Helper ~= nil and time >= record.HelpUntil then
			record.Helper = nil
		end
		if time >= record.EndsAt and record.Helper == nil then
			removePrompt(record)
			Bag.empty(crew)
			local spot = Deck.random()
			if spot then
				Body.placeOnDeck(crew.Body, spot)
			end
			Body.setLook(crew.Body, "Hidden")
			record.EndsAt = time + LifeConfig.RespawnSeconds
			setState(crew, "Dead", record.EndsAt)
		end
	elseif crew.State == "Dead" then
		if time >= record.EndsAt then
			setHealth(crew, Stats.MaxHealth)
			setState(crew, nil, nil)
			Body.setLook(crew.Body, "Normal")
		end
	elseif crew.Health < Stats.MaxHealth and os.clock() - crew.CombatAt >= LifeConfig.RegenDelay then
		Vitals.heal(crew, Strength.regenPerSecond(CrewConfig) * dt)
		if crew.Health < Stats.MaxHealth * LifeConfig.HungryHealthRatio then
			Crew.say(crew, "Hungry", LifeConfig.HungrySeconds)
		end
	end
end

function Vitals.forget(crew: Types.Crew)
	records[crew] = nil
end

return Vitals
