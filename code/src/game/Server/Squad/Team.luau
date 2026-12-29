--!strict
-- Kelompok tim kita: Crew AI dan guard Fortress berbagi satu otak, jadi batas penyerang per musuh berlaku untuk keduanya.
--   Team.submit("CrewAi", entries, wards) tiap putaran pemiliknya; daftar kosong = tidak ada yang bertarung.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CombatService = require(script.Parent.Parent.Services.CombatService)
local Squad = require(script.Parent)

local TeamConfig = Config.Squad.Team

type Submission = { Entries: { Squad.Entry }, Wards: { Squad.Ward } }

local Team = {}

local squad = Squad.new(TeamConfig)
local submissions: { [string]: Submission } = {}

function Team.submit(name: string, entries: { Squad.Entry }, wards: { Squad.Ward }?)
	submissions[name] = { Entries = entries, Wards = wards or {} }
	local allEntries: { Squad.Entry } = {}
	local allWards: { Squad.Ward } = {}
	for _, submission in submissions do
		table.move(submission.Entries, 1, #submission.Entries, #allEntries + 1, allEntries)
		table.move(submission.Wards, 1, #submission.Wards, #allWards + 1, allWards)
	end
	squad:Step(allEntries, os.clock(), allWards)
end

-- Musuh darat sebagai sasaran. Pemain yang sedang memukulnya memakai jatah penyerang.
function Team.foe(model: Model): Squad.Foe
	local players = CombatService:CountPlayersHitting(model, TeamConfig.PlayerHitSeconds)
	return {
		Key = model,
		Position = model:GetPivot().Position,
		Look = model:GetPivot().LookVector,
		Limit = math.max(TeamConfig.Attackers - players, 0),
	}
end

-- Boleh memukul sekarang? (kru AI & guard tidak punya ancang-ancang)
function Team.strike(member: Squad.Member, position: Vector3): boolean
	return Squad.strike(member, position, 0) ~= nil
end

-- Sesudah memukul; hasilnya waktu boleh memukul lagi.
function Team.finished(member: Squad.Member, cooldown: number, now: number): number
	return squad:Finished(member, cooldown, now)
end

return Team
