--!strict
-- Semua yang boleh diserang musuh darat: pemain, ditambah sumber lain (kru AI) yang mendaftar lewat addSource.
-- Musuh tidak perlu tahu jenis sasarannya; pemiliknya yang menentukan akibatnya lewat Damage.

local Players = game:GetService("Players")

local LifeService = require(script.Parent.Parent.Services.LifeService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)

export type Candidate = {
	Key: Instance, -- penanda sasaran (Player atau Model)
	Root: BasePart,
	Humanoid: Humanoid,
	Damage: (amount: number) -> (),
}

local Targets = {}

local sources: { () -> { Candidate } } = {}

function Targets.addSource(source: () -> { Candidate })
	table.insert(sources, source)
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
