--!strict
-- Undian isi satu container atau jatuhan musuh (hitungan murni). Tabelnya: ResourcesConfig.Loot.
-- Dipakai ContainerService dan simulasi balancing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CrewScaling = require(script.Parent.Parent.CrewScaling)
local ResourcesTypes = require(ReplicatedStorage.Shared.Config.ResourcesConfig)

local LootRoller = {}

-- `multiplier` = pengali tipe pulau, `crewMultiplier` = pengali ukuran kru (CrewScaling.resources).
function LootRoller.roll(
	random: Random,
	loot: { ResourcesTypes.LootEntry },
	multiplier: number,
	crewMultiplier: number
): { [string]: number }
	local contents: { [string]: number } = {}
	for _, entry in loot do
		if random:NextNumber() <= entry.Chance then
			local amount = math.round(random:NextInteger(entry.Min, entry.Max) * multiplier)
			contents[entry.Resource] = CrewScaling.amount(random, amount, crewMultiplier)
		end
	end
	-- Isi awal jangan pernah kosong.
	if next(contents) == nil then
		contents[loot[1].Resource] = CrewScaling.amount(random, loot[1].Min, crewMultiplier)
	end
	return contents
end

return LootRoller
