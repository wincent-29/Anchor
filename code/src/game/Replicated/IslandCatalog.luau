--!strict
-- Mencari prefab pulau dan tier-nya dari WorldConfig.Map (Prefabs, References, & Chain.Stories), jadi pulau baru otomatis terkelompok.
--   find(id)        : data prefab, nil bila tidak terdaftar
--   groupOf(prefab) : judul kelompoknya ("TIER 2", "TIER 3 (showcase only)", "CHAINED ISLAND", "OLD VERSIONS")
--   groups()        : semua pulau yang sudah punya Plan, per kelompok, urut tier

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

export type Prefab = {
	Id: string,
	Size: Vector3,
	Color: Color3,
	Type: string, -- "Type1", "Type2", ..., "Final"
	IsReference: boolean, -- hanya di showcase, tidak pernah diundi ke peta
	IsOld: boolean, -- versi lama untuk dibandingkan
	ChainIndex: number?, -- urutan di cerita Chained Island
}
export type Group = { Title: string, Ids: { string } }

local TEXT = {
	Tier = "TIER %s",
	Final = "FINAL",
	Reference = " (showcase only)",
	Chain = "CHAINED ISLAND",
	Old = "OLD VERSIONS",
}

local IslandCatalog = {}

local prefabs: { [string]: Prefab } = {}

local function register(pools: { [string]: { any } }, isReference: boolean)
	for islandType, pool in pools do
		for _, entry in pool do
			prefabs[entry.Id] = {
				Id = entry.Id,
				Size = entry.Size,
				Color = entry.Color,
				Type = islandType,
				IsReference = isReference,
				IsOld = entry.Old == true,
			}
		end
	end
end
register(Config.World.Map.Prefabs :: any, false)
register(Config.World.Map.References :: any, true)
for _, story in Config.World.Map.Chain.Stories do
	for index, entry in story.Islands do
		register({ [entry.Type] = { entry } }, false)
		prefabs[entry.Id].ChainIndex = index
	end
end

function IslandCatalog.find(prefabId: string): Prefab?
	return prefabs[prefabId]
end

function IslandCatalog.displayName(prefabId: string): string
	return Config.IslandPlans.Names[prefabId] or prefabId
end

function IslandCatalog.groupOf(prefab: Prefab): string
	if prefab.IsOld then
		return TEXT.Old
	end
	if prefab.ChainIndex then
		return TEXT.Chain
	end
	local tier = prefab.Type:match("^Type(%d+)$")
	local title = if tier then TEXT.Tier:format(tier) else TEXT.Final
	return if prefab.IsReference then title .. TEXT.Reference else title
end

-- Tier kecil dulu, lalu Final, Chained Island (urut cerita), lalu versi lama; di dalam tier, referensi sesudah pulau sungguhan.
local function rank(prefab: Prefab): number
	if prefab.IsOld then
		return math.huge
	end
	if prefab.ChainIndex then
		return 2000 + prefab.ChainIndex
	end
	local tier = tonumber(prefab.Type:match("^Type(%d+)$")) or 1000
	return tier + (if prefab.IsReference then 0.5 else 0)
end

function IslandCatalog.groups(): { Group }
	local found: { Prefab } = {}
	for id in Config.IslandPlans.Plans do
		local prefab = prefabs[id]
		if prefab then
			table.insert(found, prefab)
		end
	end
	table.sort(found, function(a, b)
		local first, second = rank(a), rank(b)
		if first ~= second then
			return first < second
		end
		return IslandCatalog.displayName(a.Id) < IslandCatalog.displayName(b.Id)
	end)
	local groups: { Group } = {}
	for _, prefab in found do
		local title = IslandCatalog.groupOf(prefab)
		local last = groups[#groups]
		if not last or last.Title ~= title then
			last = { Title = title, Ids = {} }
			table.insert(groups, last)
		end
		table.insert(last.Ids, prefab.Id)
	end
	return groups
end

return IslandCatalog
