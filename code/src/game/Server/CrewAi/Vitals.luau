--!strict
-- HP, tumbang, revive, dan muncul lagi untuk NPC tim kita: kru AI dan guard (padanan LifeService untuk pemain).
-- Angka & bedanya: Patient.Rules. Alur: HP habis -> "Downed" (ditolong pemain atau kru AI) -> bangkit, atau "Dead" ->
-- muncul lagi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)
local Body = require(script.Parent.Body)
local Types = require(script.Parent.Types)

local ReviveConfig = Config.Life.Revive -- cara menolong sama dengan menolong pemain

type Record = {
	EndsAt: number, -- waktu server: mati (Downed) atau muncul lagi (Dead)
	Helper: any, -- Player atau Crew yang sedang menolong
	HelpUntil: number,
	Prompt: ProximityPrompt?,
	ProtectedUntil: number,
}

local Vitals = {}

local records: { [Types.Patient]: Record } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function recordOf(patient: Types.Patient): Record
	local record = records[patient]
	if not record then
		record = { EndsAt = 0, Helper = nil, HelpUntil = 0, Prompt = nil, ProtectedUntil = 0 }
		records[patient] = record
	end
	return record
end

local function setHealth(patient: Types.Patient, health: number)
	patient.Health = health
	patient.Status:SetAttribute("Health", math.ceil(health))
end

local function setState(patient: Types.Patient, state: string?, endsAt: number?)
	patient.State = state
	patient.Status:SetAttribute("StateEndsAt", endsAt)
	patient.Status:SetAttribute("State", state)
end

local function removePrompt(record: Record)
	if record.Prompt then
		record.Prompt:Destroy()
		record.Prompt = nil
	end
	record.Helper = nil
end

local function addPrompt(patient: Types.Patient, record: Record)
	local prompt = Prompts.create(patient.Body.Root, {
		Name = "RevivePrompt",
		ActionText = "Revive",
		ObjectText = patient.DisplayName,
		HoldDuration = ReviveConfig.HoldDuration,
		MaxActivationDistance = ReviveConfig.ActivationDistance,
	})
	local function canHelp(player: Player): boolean
		return Interaction.canUse(player, patient.Body.Root.Position, ReviveConfig.ActivationDistance)
	end
	prompt.PromptButtonHoldBegan:Connect(function(player)
		if canHelp(player) then
			record.Helper = nil -- pemain mengambil alih pertolongan AI
			Vitals.startHelp(patient, player)
		end
	end)
	prompt.PromptButtonHoldEnded:Connect(function(player)
		Vitals.stopHelp(patient, player)
	end)
	prompt.Triggered:Connect(function(player)
		if canHelp(player) then
			Vitals.revive(patient)
		end
	end)
	record.Prompt = prompt
end

-- ===== API =====

function Vitals.secondsLeft(patient: Types.Patient): number
	return math.max(recordOf(patient).EndsAt - now(), 0)
end

-- Selama ditolong, AI tidak mati walau waktunya habis.
function Vitals.startHelp(patient: Types.Patient, helper: any): boolean
	local record = recordOf(patient)
	if patient.State ~= "Downed" or (record.Helper ~= nil and record.Helper ~= helper) then
		return false
	end
	record.Helper = helper
	record.HelpUntil = now() + ReviveConfig.HoldDuration + ReviveConfig.HoldGrace
	return true
end

function Vitals.stopHelp(patient: Types.Patient, helper: any)
	local record = recordOf(patient)
	if record.Helper == helper then
		record.Helper = nil
	end
end

function Vitals.revive(patient: Types.Patient)
	if patient.State ~= "Downed" then
		return
	end
	local record = recordOf(patient)
	removePrompt(record)
	record.ProtectedUntil = now() + patient.Rules.Life.ProtectSeconds
	setHealth(patient, patient.Rules.MaxHealth * patient.Rules.Life.ReviveHealthRatio)
	setState(patient, nil, nil)
	Body.setLook(patient.Body, "Normal")
	patient.Rules.Say("Thanks")
end

-- Pulihkan HP; false bila sudah penuh atau sedang tumbang.
function Vitals.heal(patient: Types.Patient, amount: number): boolean
	if patient.State or patient.Health >= patient.Rules.MaxHealth then
		return false
	end
	setHealth(patient, math.min(patient.Health + amount, patient.Rules.MaxHealth))
	return true
end

-- true bila tumbang karena serangan ini.
function Vitals.damage(patient: Types.Patient, amount: number): boolean
	local record = recordOf(patient)
	if patient.State or amount <= 0 or now() < record.ProtectedUntil then
		return false
	end
	patient.CombatAt = os.clock()
	setHealth(patient, math.max(patient.Health - amount, 0))
	if patient.Health > 0 then
		return false
	end
	Body.stop(patient.Body)
	Body.setLook(patient.Body, "Downed")
	record.EndsAt = now() + patient.Rules.Life.DownedSeconds
	setState(patient, "Downed", record.EndsAt)
	addPrompt(patient, record)
	patient.Rules.Say("Down")
	return true
end

-- Dipanggil tiap putaran: waktu tumbang, muncul lagi, dan pemulihan HP.
function Vitals.step(patient: Types.Patient, dt: number)
	local record = recordOf(patient)
	local time = now()
	if patient.State == "Downed" then
		if record.Helper ~= nil and time >= record.HelpUntil then
			record.Helper = nil
		end
		if time >= record.EndsAt and record.Helper == nil then
			removePrompt(record)
			patient.Rules.Leave()
			Body.setLook(patient.Body, "Hidden")
			record.EndsAt = time + patient.Rules.Life.RespawnSeconds
			setState(patient, "Dead", record.EndsAt)
		end
	elseif patient.State == "Dead" then
		if time >= record.EndsAt then
			setHealth(patient, patient.Rules.MaxHealth)
			setState(patient, nil, nil)
			Body.setLook(patient.Body, "Normal")
			if patient.Rules.Return then
				patient.Rules.Return()
			end
		end
	elseif
		patient.Health < patient.Rules.MaxHealth and os.clock() - patient.CombatAt >= patient.Rules.Life.RegenDelay
	then
		Vitals.heal(patient, patient.Rules.MaxHealth / patient.Rules.Life.FullRegenSeconds * dt)
		local life = patient.Rules.Life
		if life.HungryHealthRatio and patient.Health < patient.Rules.MaxHealth * life.HungryHealthRatio then
			patient.Rules.Say("Hungry", life.HungrySeconds)
		end
	end
end

-- Semua yang sedang tumbang.
function Vitals.downed(): { Types.Patient }
	local list: { Types.Patient } = {}
	for patient in records do
		if patient.State == "Downed" then
			table.insert(list, patient)
		end
	end
	return list
end

function Vitals.forget(patient: Types.Patient)
	records[patient] = nil
end

return Vitals
