--!strict
-- Simulasi Fortress (C8 & C8b): harga bangunan, HP per bagian, waktu menenggelamkan Raider, dan biaya tambal.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local FortMath = require(script.Parent.Parent.Fort.FortMath)
local SimInput = require(script.Parent.SimInput)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs

local function secondsText(health: number, damagePerSecond: number): string
	return if damagePerSecond > 0 then string.format("%.1f s", health / damagePerSecond) else "Never"
end

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local builds = config.FortBuilds.Builds
	local fortress = config.Fortress
	local cannon = builds.Cannon.Levels[values.CannonLevel]
	local workshop = builds.Workshop.Levels[values.WorkshopLevel]
	local barracks = builds.Barracks.Levels[values.BarracksLevel]
	local raider = config.Enemies.Ships[config.AggressiveWave.ShipId]

	local cannonDamage = if cannon then FortMath.damagePerSecond(cannon.Damage, cannon.Reload, values.Cannons) else 0
	local section = FortMath.sectionHealth(fortress.SectionHealth, if workshop then workshop.HealthPercent else 0)
	local total = section * #fortress.Sections
	local startLevels = FortMath.startLevels(fortress.Sections)
	local gates = config.FortGates
	local gateHealth = FortMath.sectionHealth(gates.Health, if workshop then workshop.HealthPercent else 0)
	local skeleton = config.Enemies.Land.Skeleton
	local skeletonDamage =
		FortMath.damagePerSecond(skeleton.Damage, skeleton.AttackWindup + skeleton.AttackCooldown, values.Skeletons)
	local raiderDamage = FortMath.damagePerSecond(raider.Damage, raider.ReloadTime, values.Raiders)

	local weapon = config.Tools.Tools[config.AICrew.Kit.Melee]
	local trained = FortMath.trainedDamage(weapon.Melee.Damage, if barracks then barracks.DamagePercent else 0)

	return {
		{ Label = "CANNONS", Header = true },
		{ Label = "Gold", Value = values.Cannons * FortMath.totalCost(builds.Cannon.Levels, values.CannonLevel) },
		{ Label = "Damage per Second (all manned)", Value = cannonDamage },
		{ Label = "Time to Sink All Raiders", Text = secondsText(values.Raiders * raider.Health, cannonDamage) },
		{ Label = "FORTRESS HEALTH", Header = true },
		{ Label = "Workshop: Gold", Value = FortMath.totalCost(builds.Workshop.Levels, values.WorkshopLevel) },
		{ Label = "HP per Wall", Value = section },
		{ Label = "Fortress HP", Value = total },
		{
			Label = "Raiders: Time to the Raid Floor",
			Text = secondsText(total * (1 - fortress.RaidHealthFloor), raiderDamage),
		},
		{ Label = "HP per Wood", Value = section / fortress.CrackLevels / fortress.Repair.WoodPerLevel },
		{
			Label = "Wood to Repair Everything",
			Value = #fortress.Sections * fortress.CrackLevels * fortress.Repair.WoodPerLevel,
		},
		{ Label = "Match Start: Fortress HP", Value = total - startLevels * section / fortress.CrackLevels },
		{ Label = "Match Start: Wood to Repair Walls", Value = startLevels * fortress.Repair.WoodPerLevel },
		{ Label = "CREW WEAPONS", Header = true },
		{ Label = "Barracks: Gold", Value = FortMath.totalCost(builds.Barracks.Levels, values.BarracksLevel) },
		{ Label = `{weapon.DisplayName}: Damage per Hit`, Value = trained },
		{ Label = "Hits to Defeat a Skeleton", Value = math.ceil(skeleton.Health / trained) },
		{ Label = "GATES", Header = true },
		{ Label = "HP per Gate", Value = gateHealth },
		{ Label = "Skeletons: Time to Break a Gate", Text = secondsText(gateHealth, skeletonDamage) },
		{ Label = "Wood to Rebuild a Gate", Value = gates.DamageLevels * gates.WoodPerLevel },
		{
			Label = "Match Start: Wood to Repair All Gates",
			Value = #gates.Gates * gates.StartLevel * gates.WoodPerLevel,
		},
	}
end

local function builds(title: string, min: number, max: number, key: string): any
	return { Title = title, Path = "FortBuilds.Builds", Min = min, Max = max, NumberLabel = "Lv %d", Only = { key } }
end

return {
	Name = "Fortress",
	Note = "Assumes every shot hits for normal damage. Real fights take longer.",
	Inputs = {
		SimInput.number("Cannons", "Cannons", Limits.FortCannons),
		SimInput.number("CannonLevel", "Cannon Level", Limits.FortLevel),
		SimInput.number("WorkshopLevel", "Workshop Level", Limits.FortLevel),
		SimInput.number("BarracksLevel", "Barracks Level", Limits.FortLevel),
		SimInput.number("Raiders", "Raider Ships", Limits.Raiders),
		SimInput.number("Skeletons", "Skeletons at a Gate", Limits.Skeletons),
	},
	Sections = {
		builds("Cost (Gold)", 0, 10000, "Cost"),
		builds("Damage", 0, 1000, "Damage"),
		builds("Seconds Between Shots", 0.1, 60, "Reload"),
		builds("Workshop Bonus (%)", 0, 500, "HealthPercent"),
		builds("Barracks Bonus (%)", 0, 500, "DamagePercent"),
		{ Title = "Health per Wall", Path = "Fortress", Min = 1, Max = 10000, Only = { "SectionHealth" } },
		{ Title = "Gate", Path = "FortGates", Min = 1, Max = 10000, Only = { "Health", "WoodPerLevel" } },
		{ Title = "Gate Damage at Match Start", Path = "FortGates", Min = 0, Max = 5, Only = { "StartLevel" } },
	},
	Run = run,
} :: SimTypes.Simulation
