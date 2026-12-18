--!strict
-- Simulasi jumlah musuh: musuh darat (A7) + kapal Roaming (A8) + Multiplayer Scaling (B2), beserta HP, Gold, dan jatuhannya.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local LootRoller = require(script.Parent.Parent.World.LootRoller)
local ShipPlanner = require(script.Parent.Parent.World.ShipPlanner)
local MapSampler = require(script.Parent.MapSampler)
local SampleStats = require(script.Parent.SampleStats)
local SimTypes = require(script.Parent.SimTypes)

local LAND_HP, SHIP_HP, GOLD = "Land Enemy HP (total)", "Ship HP (total)", "Gold Reward (crew)"
local SHIP_ID = Config.Enemies.ShipSpawn.ShipId
local MIN_SHIP_LAYER = Config.Enemies.ShipSpawn.MinLayer

local function dropName(resource: string): string
	return `Dropped {resource}`
end

-- Baris hasil tiap kelompok.
local names: { string } = {}
for _, enemy in Config.Enemies.Land do
	table.insert(names, enemy.DisplayName)
end
table.sort(names)
for _, name in { LAND_HP, Config.Enemies.Ships[SHIP_ID].DisplayName, SHIP_HP, GOLD } do
	table.insert(names, name)
end
for _, resource in Config.Resources.Order do
	table.insert(names, dropName(resource))
end

-- Pengandaian: selalu ada tempat kosong untuk kapal di sel laut.
local function alwaysFits(): boolean
	return true
end

local function run(config: any, inputs: { [string]: any }): { SimTypes.Row }
	local stats = SampleStats.new(names)
	local groups = MapSampler.groups(inputs.Mode)
	local enemies = config.Enemies
	local crewMultiplier = CrewScaling.resources(inputs.Players, config.CrewScaling)
	local healthMultiplier = CrewScaling.enemyHealth(inputs.Players, config.CrewScaling)

	local function add(layer: number, name: string, amount: number)
		stats.add(groups[1], name, amount)
		stats.add(MapSampler.layerName(layer), name, amount)
	end
	local function drop(layer: number, random: Random, kind: string)
		for resource, amount in LootRoller.roll(random, config.Resources.Loot[kind], 1, crewMultiplier) do
			add(layer, dropName(resource), amount)
		end
	end

	local function addLandEnemies(island: MapSampler.Island)
		local kinds = config.IslandContent.Types[island.Type].EnemyKinds
		for _ = 1, island.Plan.Enemies do
			local enemy = enemies.Land[IslandPlanner.pick(island.Random, kinds)]
			local health = EnemyFactory.scaledHealth(enemy.Health, island.Layer, healthMultiplier, enemies.LayerHealth)
			add(island.Layer, enemy.DisplayName, 1)
			add(island.Layer, LAND_HP, health)
			add(island.Layer, GOLD, enemy.Gold)
			if island.Random:NextNumber() < enemy.LootChance then
				drop(island.Layer, island.Random, "EnemyDrop")
			end
		end
	end

	local function addShips(layer: number, cells: { any }, random: Random)
		local ship = enemies.Ships[SHIP_ID]
		local health = EnemyFactory.scaledHealth(ship.Health, layer, healthMultiplier, enemies.LayerHealth)
		local spawnRules = CrewScaling.shipSpawn(random, enemies.ShipSpawn, inputs.Players, config.CrewScaling)
		for _ = 1, ShipPlanner.populate(random, cells, layer, spawnRules, alwaysFits) do
			add(layer, ship.DisplayName, 1)
			add(layer, SHIP_HP, health)
			add(layer, GOLD, ship.Gold)
			drop(layer, random, "Wreckage")
		end
	end

	MapSampler.each(config, inputs.Mode, inputs.Players, inputs.Maps, function(sample)
		for _, island in sample.Islands do
			addLandEnemies(island)
		end
		for layer, cells in sample.EmptyCells do
			if layer >= MIN_SHIP_LAYER then
				addShips(layer, cells, Random.new(sample.Seed * 100 - layer))
			end
		end
		for _, group in groups do
			stats.commit(group)
		end
	end)
	return stats.rows(groups)
end

local sections: { SimTypes.Section } = {
	{
		Title = "Land Enemies per Island",
		Path = "IslandContent.Types",
		Min = 0,
		Max = 1000,
		NumberLabel = "%d enemies",
		Skip = { "Containers", "LootMultiplier", "Tools", "ToolLoot", "Marks" },
	},
	{
		Title = "Ship Chance per Sea Cell",
		Path = "Enemies.ShipSpawn.ChancePerCell",
		Min = 0,
		Max = 1,
		NumberLabel = "Layer %d",
	},
	{
		Title = "Max Ships",
		Path = "Enemies.ShipSpawn.MaxPerLayer",
		Min = 0,
		Max = 24,
		NumberLabel = "Layer %d",
	},
	{ Title = "HP Multiplier", Path = "Enemies.LayerHealth", Min = 0, Max = 100, NumberLabel = "Layer %d" },
	{
		Title = "Land Enemy Stats",
		Path = "Enemies.Land",
		Min = 0,
		Max = 100000,
		Only = { "Health", "Gold", "LootChance" },
	},
	{
		Title = "Ship Stats",
		Path = `Enemies.Ships.{SHIP_ID}`,
		Min = 0,
		Max = 100000,
		Only = { "Health", "Gold" },
	},
	{
		Title = "Per Extra Player",
		Path = "CrewScaling.PerExtraPlayer",
		Min = 0,
		Max = 10,
		Only = { "EnemyCount", "EnemyHealth", "Resources" },
	},
	{ Title = "Land Enemy Drop", Path = "Resources.Loot.EnemyDrop", Min = 0, Max = 1000 },
	{ Title = "Ship Wreckage", Path = "Resources.Loot.Wreckage", Min = 0, Max = 1000 },
}

return {
	Name = "Enemies",
	Note = "Average enemies on the map and what they give if all are defeated once, without respawns.",
	Inputs = { MapSampler.ModeInput, MapSampler.PlayersInput, MapSampler.MapsInput },
	Sections = table.move(sections, 1, #sections, #MapSampler.Sections + 1, table.clone(MapSampler.Sections)),
	Run = run,
} :: SimTypes.Simulation
