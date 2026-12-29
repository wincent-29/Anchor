--!strict
-- Semua yang boleh diserang musuh darat: pemain, ditambah sumber lain (kru AI) yang mendaftar lewat addSource.
-- Musuh tidak perlu tahu jenis sasarannya; pemiliknya yang menentukan akibatnya lewat Damage.

local Players = game:GetService("Players")

local LifeService = require(script.Parent.Parent.Services.LifeService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)

export type Candidate = {
	Key: Instance, -- penanda sasaran (Player atau Model)
	Root: BasePart,
	Humanoid: Humanoid?, -- kosong = benda (mis. monolith yang harus dijaga)
	Bait: boolean?, -- hanya diserang musuh yang dimunculkan dengan opsi Prey = Key ini
	Damage: (amount: number, attacker: Model?) -> (),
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

function Targets.list(): { Candidate }
	local list: { Candidate } = {}
	for _, player in Players:GetPlayers() do
		local root, humanoid = CharacterCheck.aliveRoot(player)
		if root and humanoid then
			table.insert(list, {
				Key = player,
				Root = root,
				Humanoid = humanoid,
				Damage = function(amount)
					LifeService:Damage(player, amount)
				end,
			})
		end
	end
	for _, source in sources do
		for _, candidate in source() do
			table.insert(list, candidate)
		end
	end
	return list
end

return Targets
