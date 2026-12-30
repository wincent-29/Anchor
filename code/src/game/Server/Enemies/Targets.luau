--!strict
-- Semua yang boleh diserang musuh darat: pemain, ditambah sumber lain (kru AI) yang mendaftar lewat addSource.
-- Musuh tidak perlu tahu jenis sasarannya; pemiliknya yang menentukan akibatnya lewat Damage.
-- Tiap sasaran bernyawa yang terluka disiarkan: Remote "CombatEvent" { Type = "Hurt", Root, From, Share (bagian MaxHealth) }.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local LifeService = require(script.Parent.Parent.Services.LifeService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)

export type Candidate = {
	Key: Instance, -- penanda sasaran (Player atau Model)
	Root: BasePart,
	Humanoid: Humanoid?, -- kosong = benda (mis. monolith yang harus dijaga)
	Bait: boolean?, -- hanya diserang musuh yang dimunculkan dengan opsi Prey = Key ini
	Damage: (amount: number, attacker: Model?) -> ...any, -- false = diabaikan
}

local Targets = {}

local sources: { () -> { Candidate } } = {}

-- Hasilnya fungsi untuk mencabut sumber itu lagi.
function Targets.addSource(source: () -> { Candidate }): () -> ()
	table.insert(sources, source)
	return function()
		local index = table.find(sources, source)
		if index then
			table.remove(sources, index)
		end
	end
end

local function announced(candidate: Candidate): Candidate
	local humanoid, damage = candidate.Humanoid, candidate.Damage
	if humanoid then
		candidate.Damage = function(amount, attacker)
			if damage(amount, attacker) == false then
				return
			end
			Net.event("CombatEvent"):FireAllClients({
				Type = "Hurt",
				Root = candidate.Root,
				From = if attacker then attacker:GetPivot().Position else nil,
				Share = amount / math.max(humanoid.MaxHealth, 1),
			})
		end
	end
	return candidate
end

function Targets.list(): { Candidate }
	local list: { Candidate } = {}
	for _, player in Players:GetPlayers() do
		local root, humanoid = CharacterCheck.aliveRoot(player)
		if root and humanoid then
			local candidate: Candidate = {
				Key = player,
				Root = root,
				Humanoid = humanoid,
				Damage = function(amount)
					return LifeService:Damage(player, amount)
				end,
			}
			table.insert(list, announced(candidate))
		end
	end
	for _, source in sources do
		for _, candidate in source() do
			table.insert(list, announced(candidate))
		end
	end
	return list
end

return Targets
