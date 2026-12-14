--!strict
-- Simulasi skor peluang pulang (A3), pemicu Aggressive Wave.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local ReturnScore = require(script.Parent.Parent.Waves.ReturnScore)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs

local STEP_SECONDS = Config.AggressiveWave.UpdateInterval -- sama dengan jeda hitung di game
local MAX_SECONDS = 120 -- batas pencarian waktu sampai wave datang

local PART_LABELS: { [string]: string } = {
	Treasure = "Treasure Carried",
	Shortage = "Low Supplies",
	Homeward = "Sailing Home",
}

local function number(id: string, label: string, limits: { Default: number, Min: number, Max: number }): SimTypes.Input
	return { Id = id, Label = label, Default = limits.Default, Min = limits.Min, Max = limits.Max }
end

local inputs: { SimTypes.Input } = {
	number("Players", "Players", Limits.Players),
	number("TreasureGold", "Treasure Gold Carried", Limits.TreasureGold),
}
for _, resource in Config.Resources.Order do
	if Config.AggressiveWave.Score.EnoughSupplies[resource] then
		table.insert(inputs, number(resource, `{resource} (ship + bags)`, Limits.Supplies))
	end
end
table.insert(inputs, number("AngleDegrees", "Degrees Off Fortress", Limits.AngleDegrees))
table.insert(inputs, number("Speed", "Ship Speed", Limits.Speed))
table.insert(inputs, number("CourseSeconds", "Seconds on This Course", Limits.CourseSeconds))
table.insert(inputs, number("TurnAwaySeconds", "Then Seconds Turned Away", Limits.TurnAwaySeconds))
table.insert(inputs, number("Layer", "Ship Layer", Limits.Layer))

local function outcome(score: number, layer: number, wave: any): string
	if layer < wave.MinLayer then
		return "Safe Layer"
	elseif score >= wave.Score.Trigger then
		return "WAVE COMES"
	elseif score >= wave.Score.Omen then
		return "Omen Only"
	end
	return "Calm"
end

-- Harta minimum yang memicu wave bila keadaan lainnya tetap.
local function goldToTrigger(scoreWithoutTreasure: number, settings: any): string
	local missing = settings.Trigger - scoreWithoutTreasure
	if missing <= 0 then
		return "0"
	elseif missing > settings.Weights.Treasure then
		return "Never"
	end
	return tostring(math.ceil(missing / settings.Weights.Treasure * settings.TreasureFull))
end

-- Lama berlayar dari meter kosong sampai wave terpicu, dihitung langkah demi langkah seperti di game.
local function timeToTrigger(pull: number, situation: ReturnScore.Situation, settings: any): string
	local meter = 0
	for step = 0, math.ceil(MAX_SECONDS / STEP_SECONDS) do
		local score = ReturnScore.calculate({
			TreasureGold = situation.TreasureGold,
			Supplies = situation.Supplies,
			Homeward = meter,
		}, settings)
		if score >= settings.Trigger then
			return `{step * STEP_SECONDS}s`
		end
		meter = ReturnScore.advance(meter, pull, STEP_SECONDS, settings)
	end
	return "Never"
end

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local wave = config.AggressiveWave
	local settings = CrewScaling.waveScore(wave.Score, values.Players, config.CrewScaling)
	local maxSpeed = config.Ships.Stats[config.Ships.DefaultShipId].MaxSpeed
	local facing = math.cos(math.rad(values.AngleDegrees))
	local pull = ReturnScore.homewardPull(facing, values.Speed * facing, maxSpeed, wave.Score)
	local meter = ReturnScore.advance(0, pull, values.CourseSeconds, wave.Score)
	meter = ReturnScore.advance(meter, 0, values.TurnAwaySeconds, wave.Score)
	local situation = { TreasureGold = values.TreasureGold, Supplies = values, Homeward = meter }
	local score, points = ReturnScore.calculate(situation, settings)

	local rows: { SimTypes.Row } = {
		{ Label = "RESULT", Header = true },
		{ Label = "Aggressive Wave", Text = outcome(score, values.Layer, wave) },
		{ Label = "Score", Value = score },
		{ Label = "Time to Wave on This Course", Text = timeToTrigger(pull, situation, settings) },
		{ Label = "Treasure Gold to Trigger", Text = goldToTrigger(score - points.Treasure, settings) },
		{ Label = "Treasure Gold for Full Points", Value = settings.TreasureFull },
		{ Label = "POINTS", Header = true },
	}
	for _, name in ReturnScore.Order do
		table.insert(rows, { Label = PART_LABELS[name], Value = points[name] })
	end
	return rows
end

return {
	Name = "Return Score",
	Note = "How likely the crew is sailing home, starting from an empty Sailing Home meter with everyone near the ship.",
	Inputs = inputs,
	Sections = {
		{ Title = "Weights", Path = "AggressiveWave.Score.Weights", Min = 0, Max = 100 },
		{
			Title = "Score Limits",
			Path = "AggressiveWave.Score",
			Min = 0,
			Max = 10000,
			Skip = { "Weights" },
		},
		{
			Title = "Per Extra Player",
			Path = "CrewScaling.PerExtraPlayer",
			Min = 0,
			Max = 10,
			Only = { "TreasureTier", "Resources" },
		},
		{ Title = "Wave Start", Path = "AggressiveWave", Min = 0, Max = 10, Only = { "MinLayer" } },
	},
	Run = run,
} :: SimTypes.Simulation
