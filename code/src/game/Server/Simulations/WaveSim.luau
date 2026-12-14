--!strict
-- Simulasi kekuatan Aggressive Wave (A4).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local WaveStrength = require(script.Parent.Parent.Waves.WaveStrength)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs
local SHIP_ID = Config.AggressiveWave.ShipId
local SHIP_HEALTH = Config.Ships.Stats[Config.Ships.DefaultShipId].MaxHealth

local function number(id: string, label: string, limits: { Default: number, Min: number, Max: number }): SimTypes.Input
	return { Id = id, Label = label, Default = limits.Default, Min = limits.Min, Max = limits.Max }
end

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local wave = config.AggressiveWave
	local ship = config.Enemies.Ships[SHIP_ID]
	local crew = {
		Cannonballs = values.Cannonballs,
		Wood = values.Wood,
		ShipHealth = values.ShipHealth,
		Players = values.Players,
	}
	local strength = CrewScaling.waveStrength(wave.Strength, values.Players, config.CrewScaling)
	local plan = WaveStrength.plan(values.Mode, values.Layer, crew, values.Chasing, strength)
	local capacity, attack, defense = WaveStrength.capacity(crew, strength)
	local health = math.round(ship.Health * plan.HealthScale)

	local rows: { SimTypes.Row } = {
		{ Label = "WAVE", Header = true },
		{ Label = "Ships", Value = plan.Ships },
		{ Label = "HP per Ship", Value = health },
		{ Label = "Total HP", Value = health * plan.Ships },
		{ Label = "Strength", Value = plan.Strength },
		{ Label = "Ships Hitting Fortress", Value = math.ceil(plan.Ships * wave.FortressShare) },
		{ Label = "Gold Reward (crew)", Value = ship.Gold * plan.Ships },
		{ Label = "CREW POWER (ships it can beat)", Header = true },
		{ Label = "From Cannonballs", Value = attack },
		{ Label = "From Ship HP + Wood", Value = defense },
		{ Label = "Lowest x Crew Size", Value = capacity },
		{ Label = "SHIPS IN EVERY MODE", Header = true },
	}
	for _, mode in Config.Modes.Order do
		local other = WaveStrength.plan(mode, values.Layer, crew, values.Chasing, strength)
		table.insert(rows, { Label = mode, Value = other.Ships })
	end
	return rows
end

return {
	Name = "Wave",
	Note = "Aggressive Wave at the moment it triggers. Strength 1 = one Raider Sloop.",
	Inputs = {
		{ Id = "Mode", Label = "Mode", Options = Config.Modes.Order, Default = "Easy" },
		number("Layer", "Ship Layer", Limits.Layer),
		number("Players", "Players", Limits.Players),
		{ Id = "ShipHealth", Label = "Ship HP", Default = SHIP_HEALTH, Min = 0, Max = SHIP_HEALTH },
		number("Cannonballs", "Cannonball (ship + bags)", Limits.Cannonballs),
		number("Wood", "Wood (ship + bags)", Limits.Supplies),
		number("Chasing", "Roaming Ships Chasing", Limits.Chasing),
	},
	Sections = {
		{
			Title = "Strength",
			Path = "AggressiveWave.Strength",
			Min = 0,
			Max = 10000,
			Skip = { "Modes", "CrewFactor" },
		},
		{
			Title = "Crew Size Factor",
			Path = "AggressiveWave.Strength.CrewFactor",
			Min = 0,
			Max = 10,
			NumberLabel = "%d players",
		},
		{
			Title = "Per Extra Player",
			Path = "CrewScaling.PerExtraPlayer",
			Min = 0,
			Max = 10,
			Only = { "Resources" },
		},
		{
			Title = "Mode Strength",
			Path = "AggressiveWave.Strength.Modes",
			Min = 0,
			Max = 50,
			NumberLabel = "Layer %d",
		},
		{ Title = "Fortress Attack", Path = "AggressiveWave", Min = 0, Max = 1, Only = { "FortressShare" } },
		{
			Title = "Raider Ship",
			Path = `Enemies.Ships.{SHIP_ID}`,
			Min = 0,
			Max = 100000,
			Only = { "Health", "Gold" },
		},
	},
	Run = run,
} :: SimTypes.Simulation
