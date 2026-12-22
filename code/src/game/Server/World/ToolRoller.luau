--!strict
-- Undian tool di pulau (hitungan murni): tier menurut urutan pulau yang dikunjungi, lalu jenis tool-nya.
-- Angka: IslandContentConfig (ToolDrops & ToolLoot tiap tipe pulau). Dipakai ToolDropService & simulasi `Loot`.
-- `drops` = Config.IslandContent.ToolDrops, atau angka percobaan dari simulasi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local IslandPlanner = require(script.Parent.IslandPlanner)

local ToolsConfig = Config.Tools

export type Drops = typeof(Config.IslandContent.ToolDrops)

local ToolRoller = {}

-- Tahap pulau ke-`visit` dari `total` pulau (tanpa Fortress). Final Island selalu tahap akhir.
function ToolRoller.stage(visit: number, total: number, isFinal: boolean, drops: Drops): string
	if isFinal then
		return "Late"
	elseif visit <= math.round(total * drops.StageEnds.Early) then
		return "Early"
	elseif visit <= math.round(total * drops.StageEnds.Middle) then
		return "Middle"
	end
	return "Late"
end

-- Tier terendah tool ini yang bisa ditemukan.
function ToolRoller.foundFrom(name: string): number
	local weapon = ToolsConfig.Weapons[name]
	return weapon.FoundFrom or weapon.BaseTier
end

-- ToolId acak. `loot` = { [Weapon] = bobot }. Tool tidak pernah muncul di bawah tier dasarnya; yang tier dasarnya sama
-- dengan tier terundi lebih sering muncul. Tier tanpa calon = naik ke tier berikutnya.
function ToolRoller.roll(random: Random, loot: { [string]: number }, stage: string, drops: Drops): string?
	local rolled = IslandPlanner.pick(random, (drops.TierWeights :: any)[stage]) :: number
	for tier = rolled, ToolsConfig.MaxTier do
		local weights: { [string]: number } = {}
		for name, weight in loot do
			local from = ToolRoller.foundFrom(name)
			if weight > 0 and from <= tier then
				weights[name] = if from == tier then weight * drops.BaseTierBonus else weight
			end
		end
		if next(weights) then
			return `{IslandPlanner.pick(random, weights)}T{tier}`
		end
	end
	return nil
end

return ToolRoller
