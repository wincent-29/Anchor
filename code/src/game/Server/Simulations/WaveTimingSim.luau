--!strict
-- Simulasi waktu datangnya Aggressive Wave (A3): waktu aman, lalu undian berkala.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local WaveChance = require(script.Parent.Parent.Waves.WaveChance)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs

local SHOWN_ROLLS = 5
local MAX_ROLLS = 1000 -- batas hitungan
local LIKELY = 0.9
local NEVER_LEFT = 0.01 -- masih tersisa sebanyak ini setelah MAX_ROLLS = dianggap tidak pernah datang

local function clock(seconds: number): string
	local rounded = math.round(seconds)
	return `{rounded // 60}m {rounded % 60}s`
end

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local trigger = config.AggressiveWave.Trigger
	local safeSeconds = trigger.SafeMinutes[values.Mode] * 60
	local chance = WaveChance.initial(trigger)
	for _ = 1, values.Beacons do
		chance = WaveChance.afterBeacon(chance, trigger)
	end

	local rolls: { SimTypes.Row } = {}
	local left = 1 -- peluang wave belum datang
	local averageRolls = 0
	local likelyRolls: number? = nil
	for roll = 1, MAX_ROLLS do
		averageRolls += left
		left *= 1 - chance
		if roll <= SHOWN_ROLLS then
			table.insert(rolls, { Label = `Roll {roll}: Chance %`, Value = chance * 100 })
			table.insert(rolls, { Label = `Roll {roll}: Arrived by Now %`, Value = (1 - left) * 100 })
		end
		if not likelyRolls and 1 - left >= LIKELY then
			likelyRolls = roll
		end
		chance = WaveChance.afterMiss(chance, trigger)
	end
	local comes = left < NEVER_LEFT
	local average = averageRolls * trigger.RollSeconds

	local rows: { SimTypes.Row } = {
		{ Label = "RESULT", Header = true },
		{ Label = "Safe Time", Text = clock(safeSeconds) },
		{ Label = "Average Wait After Safe Time", Text = if comes then clock(average) else "Never" },
		{
			Label = "90% Arrive Within",
			Text = if likelyRolls then clock(likelyRolls * trigger.RollSeconds) else "Never",
		},
		{ Label = "Average Time Between Waves", Text = if comes then clock(safeSeconds + average) else "Never" },
		{ Label = "ROLLS", Header = true },
	}
	return table.move(rolls, 1, #rolls, #rows + 1, rows)
end

return {
	Name = "Wave Timing",
	Note = "When the Aggressive Wave arrives if everyone stays near the ship outside Layer 1. Fight time is not included.",
	Inputs = {
		{ Id = "Mode", Label = "Mode", Options = Config.Modes.Order, Default = "Easy" },
		{
			Id = "Beacons",
			Label = "Beacons Lit After Safe Time",
			Default = Limits.Beacons.Default,
			Min = Limits.Beacons.Min,
			Max = Limits.Beacons.Max,
		},
	},
	Sections = {
		{ Title = "Safe Minutes", Path = "AggressiveWave.Trigger.SafeMinutes", Min = 0, Max = 60 },
		{ Title = "Roll Timing", Path = "AggressiveWave.Trigger", Min = 1, Max = 600, Only = { "RollSeconds" } },
		{
			Title = "Roll Chance (0.1 = 10%)",
			Path = "AggressiveWave.Trigger",
			Min = 0,
			Max = 1,
			Only = { "BaseChance", "ChancePerMiss", "ChancePerBeacon" },
		},
	},
	Run = run,
} :: SimTypes.Simulation
