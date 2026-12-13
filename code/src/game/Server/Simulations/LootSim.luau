--!strict
-- Simulasi isi pulau: peta hex (A6) + jumlah isi pulau (A7) + isi container.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local LootRoller = require(script.Parent.Parent.World.LootRoller)
local MapSampler = require(script.Parent.MapSampler)
local SampleStats = require(script.Parent.SampleStats)
local SimTypes = require(script.Parent.SimTypes)

local VIEWS = { "Map & Layers", "One Island" }
local ISLAND_TYPES = { "Type1", "Type2", "Type3", "Final" }
local CONTAINERS, GOLD = "Containers", "Treasure Gold"

local Treasures = Config.Treasure.Treasures

local toolIds: { string } = {}
for _, content in Config.IslandContent.Types do
	for toolId in content.ToolLoot do
		if not table.find(toolIds, toolId) then
			table.insert(toolIds, toolId)
		end
	end
end
table.sort(toolIds)

local treasureIds: { string } = {}
for treasureId in Treasures do
	table.insert(treasureIds, treasureId)
end
table.sort(treasureIds, function(a, b)
	return Treasures[a].Gold < Treasures[b].Gold
end)

-- Baris hasil tiap kelompok.
local names: { string } = { CONTAINERS }
for _, resource in Config.Resources.Order do
	table.insert(names, resource)
end
for _, toolId in toolIds do
	table.insert(names, Config.Tools.Tools[toolId].DisplayName)
end
for _, treasureId in treasureIds do
	table.insert(names, Treasures[treasureId].DisplayName)
end
table.insert(names, GOLD)

-- Isi satu pulau, dengan undian yang sama seperti IslandContentService & ContainerService.
local function lootOf(island: MapSampler.Island, config: any): { [string]: number }
	local content = config.IslandContent.Types[island.Type]
	local loot: { [string]: number } = { [CONTAINERS] = island.Plan.Containers }
	local function add(name: string, amount: number)
		loot[name] = (loot[name] or 0) + amount
	end
	for _ = 1, island.Plan.Containers do
		local kind = IslandPlanner.pick(island.Random, config.IslandContent.ContainerKinds)
		for resource, amount in LootRoller.roll(island.Random, config.Resources.Loot[kind], content.LootMultiplier) do
			add(resource, amount)
		end
	end
	for _ = 1, island.Plan.Tools do
		add(Config.Tools.Tools[IslandPlanner.pick(island.Random, content.ToolLoot)].DisplayName, 1)
	end
	local treasure = config.Treasure.Treasures[config.Treasure.ByIsland[island.Type]]
	add(treasure.DisplayName, island.Plan.Marks)
	add(GOLD, island.Plan.Marks * treasure.Gold)
	return loot
end

-- Rata-rata per peta, dengan rincian tiap layer.
local function runMap(config: any, mode: string, maps: number): { SimTypes.Row }
	local stats = SampleStats.new(names)
	local groups = MapSampler.groups(mode)
	MapSampler.each(config, mode, maps, function(sample)
		for _, island in sample.Islands do
			for name, amount in lootOf(island, config) do
				stats.add(groups[1], name, amount)
				stats.add(MapSampler.layerName(island.Layer), name, amount)
			end
		end
		for _, group in groups do
			stats.commit(group)
		end
	end)
	return stats.rows(groups)
end

-- Rata-rata satu pulau dari tiap tipe.
local function runIsland(config: any, mode: string, maps: number): { SimTypes.Row }
	local stats = SampleStats.new(names)
	local function groupOf(islandType: string): string
		return `ONE {string.upper(islandType)} ISLAND`
	end
	MapSampler.each(config, mode, maps, function(sample)
		for _, island in sample.Islands do
			for name, amount in lootOf(island, config) do
				stats.add(groupOf(island.Type), name, amount)
			end
			stats.commit(groupOf(island.Type))
		end
	end)
	local groups: { string } = {}
	for _, islandType in ISLAND_TYPES do
		table.insert(groups, groupOf(islandType))
	end
	return stats.rows(groups)
end

local sections: { SimTypes.Section } = table.clone(MapSampler.Sections)
for _, islandType in ISLAND_TYPES do
	table.insert(sections, {
		Title = `{islandType} Contents`,
		Path = `IslandContent.Types.{islandType}`,
		Min = 0,
		Max = 1000,
		NumberLabel = "%d pcs",
		Skip = { "Enemies", "EnemyKinds" },
	})
end
table.insert(sections, { Title = "Container Kinds", Path = "IslandContent.ContainerKinds", Min = 0, Max = 1000 })
for _, kind in { "Barrel", "Crate", "FruitTree" } do
	table.insert(sections, { Title = `{kind} Loot`, Path = `Resources.Loot.{kind}`, Min = 0, Max = 1000 })
end
table.insert(sections, { Title = "Treasure Value", Path = "Treasure.Treasures", Min = 0, Max = 100000 })

return {
	Name = "Loot",
	Note = "Average loot if everything is taken once, without refills.",
	Inputs = {
		MapSampler.ModeInput,
		{ Id = "View", Label = "Show", Options = VIEWS, Default = VIEWS[1] },
		MapSampler.MapsInput,
	},
	Sections = sections,
	Run = function(config, inputs)
		local runner = if inputs.View == VIEWS[2] then runIsland else runMap
		return runner(config, inputs.Mode, inputs.Maps)
	end,
} :: SimTypes.Simulation
