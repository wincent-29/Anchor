--!strict
-- CombatService: daftar semua yang bisa diserang (kapal pemain, musuh darat, kapal musuh). Senjata tidak perlu tahu
-- jenis sasarannya; pemilik sasaran yang menentukan akibatnya lewat fungsi Damage.
-- Umpan balik ke penyerang: Remote "CombatEvent" { Type = "Hit", Position, Amount, Killed, Styled }.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local Knock = require(script.Parent.Parent.Enemies.Knock)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)

export type Team = "Crew" | "Enemy"
export type Kind = "Land" | "Ship"
export type Hit = {
	Position: Vector3,
	Attacker: Player?,
	Source: Model?, -- NPC yang memukul (kru AI, guard); dibaca otak kelompok musuh
	Styled: boolean?, -- titik kenanya digambar HitFeedbackController, jadi tanpa percikan umum
	ByCrewAi: boolean?, -- serangan kru AI: Gold tetap dibagi, statistik pemain tidak bertambah
}
export type Target = {
	Team: Team,
	Kind: Kind?, -- jenis musuh; menentukan damage meriam & apakah bisa dipukul (kosong untuk milik kru)
	-- Terapkan damage; kembalikan true bila sasaran mati / tenggelam karena serangan ini, dan HP yang benar-benar
	-- hilang (kosong = sebesar damage).
	Damage: (amount: number, hit: Hit) -> (boolean, number?),
	Push: ((push: Knock.Push) -> ())?, -- dorong / sentakkan sasaran (kosong = tidak bisa didorong)
	DamageStat: Types.TotalStatName?, -- statistik penyerang yang bertambah sebesar HP yang hilang
}

local CombatService = {}

local targets: { [Model]: Target } = {}
local playerHits: { [Model]: { [Player]: number } } = {} -- os.clock pukulan terakhir tiap pemain

function CombatService:Register(model: Model, target: Target)
	targets[model] = target
end

function CombatService:Unregister(model: Model)
	targets[model] = nil
	playerHits[model] = nil
end

-- Banyaknya pemain yang memukul `model` dalam `seconds` terakhir.
function CombatService:CountPlayersHitting(model: Model, seconds: number): number
	local count = 0
	for _, at in playerHits[model] or {} do
		if os.clock() - at <= seconds then
			count += 1
		end
	end
	return count
end

-- Semua sasaran hidup milik satu tim (mis. filter Include untuk raycast).
function CombatService:GetModels(team: Team): { Model }
	local models: { Model } = {}
	for model, target in targets do
		if target.Team == team and model.Parent then
			table.insert(models, model)
		end
	end
	return models
end

-- Sasaran pemilik `instance` (bagian tubuh, papan kapal, ...).
function CombatService:FindModel(instance: Instance?): Model?
	local current = instance
	while current do
		if current:IsA("Model") and targets[current] then
			return current
		end
		current = current.Parent
	end
	return nil
end

function CombatService:IsTarget(model: Instance, team: Team): boolean
	local target = targets[model :: Model]
	return target ~= nil and target.Team == team and model.Parent ~= nil
end

function CombatService:IsKind(model: Model, kind: Kind): boolean
	local target = targets[model]
	return target ~= nil and target.Kind == kind
end

function CombatService:Push(model: Model, push: Knock.Push)
	local target = targets[model]
	if target and target.Push then
		target.Push(push)
	end
end

-- (false bila `model` bukan sasaran lagi, true bila mati karena serangan ini).
function CombatService:Damage(model: Model, amount: number, hit: Hit): (boolean, boolean)
	local target = targets[model]
	if not target or amount <= 0 then
		return false, false
	end
	local killed, dealt = target.Damage(amount, hit)
	local attacker = hit.Attacker
	if attacker then
		if targets[model] then
			local hits = playerHits[model] or {}
			hits[attacker] = os.clock()
			playerHits[model] = hits
		end
		if target.DamageStat then
			PlayerDataService:IncrementStat(attacker, target.DamageStat, math.ceil(dealt or amount))
		end
		if killed then
			PlayerDataService:IncrementStat(attacker, "EnemiesKilled", 1)
		end
		Net.event("CombatEvent"):FireClient(attacker, {
			Type = "Hit",
			Position = hit.Position,
			Amount = math.round(amount),
			Killed = killed,
			Styled = hit.Styled,
		})
	end
	return true, killed
end

return CombatService
