--!strict
-- Undian isi satu container atau jatuhan musuh (hitungan murni). Tabelnya: ResourcesConfig.Loot.
-- Dipakai ContainerService dan simulasi balancing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ResourcesTypes = require(ReplicatedStorage.Shared.Config.ResourcesConfig)

local LootRoller = {}

function LootRoller.roll(random: Random, loot: { ResourcesTypes.LootEntry }, multiplier: number): { [string]: number }
	local contents: { [string]: number } = {}
	for _, entry in loot do
		if random:NextNumber() <= entry.Chance then
			contents[entry.Resource] = math.round(random:NextInteger(entry.Min, entry.Max) * multiplier)
		end
	end
	-- Isi awal jangan pernah kosong.
	if next(contents) == nil then
		contents[loot[1].Resource] = loot[1].Min
	end
	return contents
end

return LootRoller
