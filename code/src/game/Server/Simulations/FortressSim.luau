--!strict
-- Simulasi pertahanan Titik Bangun Fortress (C8b): harga, waktu menenggelamkan Raider, dan daya tahan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local FortMath = require(script.Parent.Parent.Fort.FortMath)
local SimInput = require(script.Parent.SimInput)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs
local TARGET_LAND = "Skeleton"

local function secondsText(health: number, damagePerSecond: number): string
	return if damagePerSecond > 0 then string.format("%.1f s", health / damagePerSecond) else "Never"
end

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local builds = config.FortBuilds.Builds
	local level = values.Level
	local function stats(build: string): { [string]: number }
		return builds[build].Levels[level]
	end
	local function cost(build: string): number
		return FortMath.totalCost(builds[build].Levels, level)
	end

	local raider = config.Enemies.Ships[config.AggressiveWave.ShipId]
	local shipDamage = values.Cannons * FortMath.damagePerSecond(stats("Cannon"))
		+ values.ShooterPosts * FortMath.damagePerSecond(stats("ShooterPost"))
	local speed = raider.ChaseSpeed * (if values.ChainNets > 0 then FortMath.slowFactor(stats("ChainNet")) else 1)
	local landHealth = config.Enemies.Land[TARGET_LAND].Health
	local armor = stats("ThickWall").ArmorPercent / 100

	return {
		{ Label = "WALL DEFENCES", Header = true },
		{
			Label = "Gold for These Walls",
			Value = values.Cannons * cost("Cannon")
				+ values.ShooterPosts * cost("ShooterPost")
				+ values.ChainNets * cost("ChainNet"),
		},
		{ Label = "Damage per Second to Ships", Value = shipDamage },
		{ Label = "Time to Sink All Raiders", Text = secondsText(values.Raiders * raider.Health, shipDamage) },
		{ Label = "Raider Speed near the Fort", Value = speed },
		{ Label = "GATE AND YARD", Header = true },
		{ Label = "Spike Gate: Gold", Value = cost("SpikeGate") },
		{
			Label = `Spike Gate: Time to Defeat a {TARGET_LAND}`,
			Text = secondsText(landHealth, FortMath.damagePerSecond(stats("SpikeGate"))),
		},
		{ Label = "Barracks: Gold", Value = cost("Barracks") },
		{
			Label = `Barracks: Time to Defeat a {TARGET_LAND}`,
			Text = secondsText(landHealth, FortMath.damagePerSecond(stats("Barracks"))),
		},
		{ Label = "Thick Wall: Gold", Value = cost("ThickWall") },
		{ Label = "Thick Wall: Damage Taken per 100", Value = FortMath.damageTaken(100, armor) },
		{ Label = "Workshop: Gold", Value = cost("Workshop") },
		{ Label = "Workshop: Fortress HP per Minute", Value = stats("Workshop").HealPerSecond * 60 },
	}
end

return {
	Name = "Fortress",
	Note = "Assumes every shot hits and all Raiders stay in range. Real fights take longer.",
	Inputs = {
		SimInput.number("Level", "Building Level", Limits.FortLevel),
		SimInput.number("Cannons", "Cannons", Limits.FortWalls),
		SimInput.number("ShooterPosts", "Shooter Posts", Limits.FortWalls),
		SimInput.number("ChainNets", "Chain Nets", Limits.FortWalls),
		SimInput.number("Raiders", "Raider Ships", Limits.Raiders),
	},
	Sections = {
		{
			Title = "Cost (Gold)",
			Path = "FortBuilds.Builds",
			Min = 0,
			Max = 10000,
			NumberLabel = "Lv %d",
			Only = { "Cost" },
		},
		{
			Title = "Damage",
			Path = "FortBuilds.Builds",
			Min = 0,
			Max = 1000,
			NumberLabel = "Lv %d",
			Only = { "Damage" },
		},
		{ Title = "Guards", Path = "FortBuilds.Builds", Min = 0, Max = 20, NumberLabel = "Lv %d", Only = { "Guards" } },
		{
			Title = "Seconds Between Shots",
			Path = "FortBuilds.Builds",
			Min = 0.1,
			Max = 60,
			NumberLabel = "Lv %d",
			Only = { "Reload" },
		},
		{
			Title = "Slow and Armor (%)",
			Path = "FortBuilds.Builds",
			Min = 0,
			Max = 100,
			NumberLabel = "Lv %d",
			Only = { "SlowPercent", "ArmorPercent" },
		},
		{
			Title = "Healing per Second",
			Path = "FortBuilds.Builds",
			Min = 0,
			Max = 100,
			NumberLabel = "Lv %d",
			Only = { "HealPerSecond" },
		},
	},
	Run = run,
} :: SimTypes.Simulation
