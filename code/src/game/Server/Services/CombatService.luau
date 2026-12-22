--!strict
-- CombatService: daftar semua yang bisa diserang (kapal pemain, musuh darat, kapal musuh). Senjata tidak perlu tahu
-- jenis sasarannya; pemilik sasaran yang menentukan akibatnya lewat fungsi Damage.
-- Umpan balik ke penyerang: Remote "CombatEvent" { Type = "Hit", Position, Amount, Killed }.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)

export type Team = "Crew" | "Enemy"
export type Kind = "Land" | "Ship"
export type Hit = {
	Position: Vector3,
	Attacker: Player?,
	ByCrewAi: boolean?, -- serangan kru AI: Gold tetap dibagi, statistik pemain tidak bertambah
}
export type Target = {
	Team: Team,
	Kind: Kind?, -- jenis musuh; menentukan damage meriam & apakah bisa dipukul (kosong untuk milik kru)
	-- Terapkan damage; kembalikan true bila sasaran mati / tenggelam karena serangan ini, dan HP yang benar-benar
	-- hilang (kosong = sebesar damage).
	Damage: (amount: number, hit: Hit) -> (boolean, number?),
	DamageStat: Types.TotalStatName?, -- statistik penyerang yang bertambah sebesar HP yang hilang
}

local CombatService = {}

local targets: { [Model]: Target } = {}

function CombatService:Register(model: Model, target: Target)
	targets[model] = target
end

function CombatService:Unregister(model: Model)
	targets[model] = nil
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

-- false bila `model` bukan sasaran lagi.
function CombatService:Damage(model: Model, amount: number, hit: Hit): boolean
	local target = targets[model]
	if not target or amount <= 0 then
		return false
	end
	local killed, dealt = target.Damage(amount, hit)
	local attacker = hit.Attacker
	if attacker then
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
		})
	end
	return true
end

return CombatService
