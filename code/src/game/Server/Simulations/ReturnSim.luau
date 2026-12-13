--!strict
-- Simulasi skor peluang pulang (A3), pemicu Aggressive Wave.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ReturnScore = require(script.Parent.Parent.Waves.ReturnScore)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs

local PART_LABELS: { [string]: string } = {
	Treasure = "Treasure Carried",
	Damage = "Ship Damage",
	Shortage = "Low Supplies",
	Storage = "Full Storage",
	Heading = "Heading to Fortress",
	Approach = "Getting Closer",
}

local function number(id: string, label: string, limits: { Default: number, Min: number, Max: number }): SimTypes.Input
	return { Id = id, Label = label, Default = limits.Default, Min = limits.Min, Max = limits.Max }
end

local inputs: { SimTypes.Input } = {
	number("TreasureGold", "Treasure Gold Carried", Limits.TreasureGold),
	number("HealthPercent", "Ship HP %", Limits.HealthPercent),
}
for _, resource in Config.Resources.Order do
	if Config.AggressiveWave.Score.EnoughSupplies[resource] then
		table.insert(inputs, number(resource, `{resource} (ship + bags)`, Limits.Supplies))
	end
end
table.insert(inputs, number("StoragePercent", "Ship Storage Used %", Limits.StoragePercent))
table.insert(inputs, number("AngleDegrees", "Degrees Off Fortress", Limits.AngleDegrees))
table.insert(inputs, number("Speed", "Ship Speed", Limits.Speed))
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

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local wave = config.AggressiveWave
	local maxSpeed = config.Ships.Stats[config.Ships.DefaultShipId].MaxSpeed
	local dot = math.cos(math.rad(values.AngleDegrees))
	local heading, approach = ReturnScore.movement(values.Speed, dot, maxSpeed, wave.Score)
	local score, points = ReturnScore.calculate({
		TreasureGold = values.TreasureGold,
		HealthLost = 1 - values.HealthPercent / 100,
		Supplies = values,
		StorageRatio = values.StoragePercent / 100,
		Heading = heading,
		Approach = approach,
	}, wave.Score)

	local rows: { SimTypes.Row } = {
		{ Label = "RESULT", Header = true },
		{ Label = "Aggressive Wave", Text = outcome(score, values.Layer, wave) },
		{ Label = "Score", Value = score },
		{ Label = "Treasure Gold to Trigger", Text = goldToTrigger(score - points.Treasure, wave.Score) },
		{ Label = "POINTS", Header = true },
	}
	for _, name in ReturnScore.Order do
		table.insert(rows, { Label = PART_LABELS[name], Value = points[name] })
	end
	return rows
end

return {
	Name = "Return Score",
	Note = "How likely the crew is sailing home, on a steady course with everyone near the ship.",
	Inputs = inputs,
	Sections = {
		{ Title = "Weights", Path = "AggressiveWave.Score.Weights", Min = 0, Max = 100 },
		{
			Title = "Score Limits",
			Path = "AggressiveWave.Score",
			Min = 0,
			Max = 10000,
			Skip = { "Weights", "SmoothSeconds" },
		},
		{ Title = "Wave Start", Path = "AggressiveWave", Min = 0, Max = 10, Only = { "MinLayer" } },
	},
	Run = run,
} :: SimTypes.Simulation
