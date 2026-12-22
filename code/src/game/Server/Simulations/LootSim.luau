--!strict
-- Simulasi isi pulau: peta hex (A6) + jumlah isi pulau (A7) + isi container + Multiplayer Scaling (B2)
-- + tier tool menurut urutan pulau (B4).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local LootRoller = require(script.Parent.Parent.World.LootRoller)
local ToolRoller = require(script.Parent.Parent.World.ToolRoller)
local MapSampler = require(script.Parent.MapSampler)
local SampleStats = require(script.Parent.SampleStats)
local SimTypes = require(script.Parent.SimTypes)

local VIEWS = { "Map & Layers", "One Island" }
local ISLAND_TYPES = { "Type1", "Type2", "Type3", "Final" }
local CONTAINERS, TOOLS, GOLD = "Containers", "All Tools", "Treasure Gold"

local Treasures = Config.Treasure.Treasures

-- Tool yang bisa ditemukan, urut jenis lalu tier.
local toolIds: { string } = {}
for _, toolId in Config.Tools.Order do
	local tool = Config.Tools.Tools[toolId]
	if tool.Tier >= ToolRoller.foundFrom(tool.Weapon) and tool.Tier < Config.Tools.MaxTier then
		table.insert(toolIds, toolId)
	end
end

local function toolName(toolId: string): string
	local tool = Config.Tools.Tools[toolId]
	return `{tool.DisplayName} (T{tool.Tier})`
end

-- Baris hasil tiap kelompok.
local names: { string } = { CONTAINERS }
for _, resource in Config.Resources.Order do
	table.insert(names, resource)
end
table.insert(names, TOOLS)
for _, toolId in toolIds do
	table.insert(names, toolName(toolId))
end
for _, treasureId in Config.Treasure.Order do
	table.insert(names, Treasures[treasureId].DisplayName)
end
table.insert(names, GOLD)

-- Isi satu pulau, dengan undian yang sama seperti IslandContentService & ContainerService.
local function lootOf(
	island: MapSampler.Island,
	islandCount: number,
	config: any,
	players: number
): { [string]: number }
	local content = config.IslandContent.Types[island.Type]
	local loot: { [string]: number } = { [CONTAINERS] = island.Plan.Containers }
	local function add(name: string, amount: number)
		loot[name] = (loot[name] or 0) + amount
	end
	local scaling = config.CrewScaling
	local crewMultiplier = CrewScaling.resources(players, scaling)
	for _ = 1, island.Plan.Containers do
		local kind = IslandPlanner.pick(island.Random, config.IslandContent.ContainerKinds)
		local rolled =
			LootRoller.roll(island.Random, config.Resources.Loot[kind], content.LootMultiplier, crewMultiplier)
		for resource, amount in rolled do
			add(resource, amount)
		end
	end
	local drops = config.IslandContent.ToolDrops
	local stage = ToolRoller.stage(island.Visit, islandCount, island.Type == "Final", drops)
	for _ = 1, island.Plan.Tools do
		local toolId = ToolRoller.roll(island.Random, content.ToolLoot, stage, drops)
		if toolId then
			add(TOOLS, 1)
			add(toolName(toolId), 1)
		end
	end
	local baseId = config.Treasure.ByIsland[island.Type]
	for _ = 1, island.Plan.Marks do
		local id = CrewScaling.treasure(island.Random, baseId, config.Treasure.Order, players, scaling)
		local treasure = config.Treasure.Treasures[id]
		add(treasure.DisplayName, 1)
		add(GOLD, treasure.Gold)
	end
	return loot
end

-- Rata-rata per peta, dengan rincian tiap layer.
local function runMap(config: any, mode: string, players: number, maps: number): { SimTypes.Row }
	local stats = SampleStats.new(names)
	local groups = MapSampler.groups(mode)
	MapSampler.each(config, mode, players, maps, function(sample)
		for _, island in sample.Islands do
			for name, amount in lootOf(island, #sample.Islands, config, players) do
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
local function runIsland(config: any, mode: string, players: number, maps: number): { SimTypes.Row }
	local stats = SampleStats.new(names)
	local function groupOf(islandType: string): string
		return `ONE {string.upper(islandType)} ISLAND`
	end
	MapSampler.each(config, mode, players, maps, function(sample)
		for _, island in sample.Islands do
			for name, amount in lootOf(island, #sample.Islands, config, players) do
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
table.insert(sections, {
	Title = "Tool Tiers",
	Path = "IslandContent.ToolDrops",
	Min = 0,
	Max = 1000,
	NumberLabel = "Tier %d",
	Skip = { "VisitDistance", "CheckInterval" },
})
table.insert(sections, { Title = "Container Kinds", Path = "IslandContent.ContainerKinds", Min = 0, Max = 1000 })
for _, kind in { "Barrel", "Crate", "FruitTree" } do
	table.insert(sections, { Title = `{kind} Loot`, Path = `Resources.Loot.{kind}`, Min = 0, Max = 1000 })
end
table.insert(sections, { Title = "Crew Size Scaling", Path = "CrewScaling", Min = 0, Max = 10 })
table.insert(sections, { Title = "Treasure Value", Path = "Treasure.Treasures", Min = 0, Max = 100000 })

return {
	Name = "Loot",
	Note = "Average loot if everything is taken once, without refills. Islands are visited layer by layer.",
	Inputs = {
		MapSampler.ModeInput,
		MapSampler.PlayersInput,
		{ Id = "View", Label = "Show", Options = VIEWS, Default = VIEWS[1] },
		MapSampler.MapsInput,
	},
	Sections = sections,
	Run = function(config, inputs)
		local runner = if inputs.View == VIEWS[2] then runIsland else runMap
		return runner(config, inputs.Mode, inputs.Players, inputs.Maps)
	end,
} :: SimTypes.Simulation
