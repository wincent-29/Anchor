--!strict
-- Membuat banyak peta acak beserta jumlah isi pulaunya, dengan generator & undian yang sama seperti di game.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local MapGenerator = require(script.Parent.Parent.Map.MapGenerator)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local SimTypes = require(script.Parent.SimTypes)

local SimConfig = Config.Sim
local MAPS = SimConfig.Inputs.Maps
local PLAYERS = SimConfig.Inputs.Players

export type Island = { Type: string, Layer: number, Plan: IslandPlanner.Plan, Random: Random }
export type Sample = {
	Islands: { Island },
	EmptyCells: { [number]: { any } }, -- sel laut kosong per layer
	Seed: number,
}

local MapSampler = {}

MapSampler.ModeInput = { Id = "Mode", Label = "Mode", Options = Config.Modes.Order, Default = "Easy" } :: SimTypes.Input
MapSampler.MapsInput =
	{ Id = "Maps", Label = "Maps Simulated", Default = MAPS.Default, Min = MAPS.Min, Max = MAPS.Max } :: SimTypes.Input

MapSampler.PlayersInput = {
	Id = "Players",
	Label = "Players",
	Default = PLAYERS.Default,
	Min = PLAYERS.Min,
	Max = PLAYERS.Max,
} :: SimTypes.Input

-- Angka yang menentukan jumlah pulau, jenis pulau, dan arah undian. Dipakai Loot & Enemies.
MapSampler.Sections = {
	{ Title = "Bias (mode, layer, luck)", Path = "IslandContent.Bias", Min = -10, Max = 10 },
	{
		Title = "Island Count",
		Path = "Modes.Modes",
		Min = 0,
		Max = 24,
		NumberLabel = "Layer %d",
		Skip = { "LayerCount", "GlobalTimerMinutes" },
	},
	{
		Title = "Island Type Weights",
		Path = "World.Map.TypeWeights",
		Min = 0,
		Max = 1000,
		NumberLabel = "Layer %d",
	},
} :: { SimTypes.Section }

-- Jumlah tidak boleh melebihi titik spawn prefab pulau itu; satu titik tool dipakai Treasure Map.
local function fit(plan: IslandPlanner.Plan, layout: any)
	local function spots(kind: string): number
		return if layout and layout[kind] then #layout[kind] else 0
	end
	plan.Containers = math.min(plan.Containers, spots("Container"))
	plan.Marks = if spots("Tool") > 0 then math.min(plan.Marks, spots("Mark")) else 0
	plan.Tools = math.min(plan.Tools, math.max(spots("Tool") - 1, 0))
	plan.Enemies = math.min(plan.Enemies, spots("Enemy"))
end

local function sampleMap(config: any, mode: string, players: number, seed: number): Sample
	local data = MapGenerator.generate(mode, seed, { Map = config.World.Map, Modes = config.Modes })
	local random = Random.new(seed)
	local cells = {}
	local emptyCells: { [number]: { any } } = {}
	for _, cell in data.Cells do
		if cell.Kind == "Island" then
			table.insert(cells, cell)
		elseif cell.Kind == "Empty" then
			emptyCells[cell.Layer] = emptyCells[cell.Layer] or {}
			table.insert(emptyCells[cell.Layer], cell)
		end
	end
	random:Shuffle(cells)

	local planner = IslandPlanner.new(random, mode, players, config.IslandContent, config.CrewScaling)
	local islands: { Island } = {}
	for order, cell in cells do
		local plan = planner.next(cell.IslandType :: string, cell.Layer)
		fit(plan, config.IslandLayouts[cell.PrefabId :: string])
		table.insert(islands, {
			Type = cell.IslandType :: string,
			Layer = cell.Layer,
			Plan = plan,
			-- Undian isi terpisah per pulau, supaya mengubah satu pulau tidak mengacak pulau lain.
			Random = Random.new(seed * 100 + order),
		})
	end
	return { Islands = islands, EmptyCells = emptyCells, Seed = seed }
end

-- Jalankan `visit` untuk tiap peta. Seed-nya sama di setiap pemanggilan.
function MapSampler.each(config: any, mode: string, players: number, count: number, visit: (Sample) -> ())
	for index = 1, count do
		visit(sampleMap(config, mode, players, SimConfig.Seed + index))
		if index % SimConfig.YieldEvery == 0 then
			task.wait()
		end
	end
end

function MapSampler.layerName(layer: number): string
	return `LAYER {layer}`
end

-- Nama kelompok hasil: total peta, lalu tiap layer.
function MapSampler.groups(mode: string): { string }
	local groups = { "WHOLE MAP" }
	for layer = 2, Config.Modes.Modes[mode].LayerCount do
		table.insert(groups, MapSampler.layerName(layer))
	end
	return groups
end

return MapSampler
