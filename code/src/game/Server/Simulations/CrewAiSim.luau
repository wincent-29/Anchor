--!strict
-- Simulasi keputusan kru AI (C7): aksi apa yang dipilih pada satu keadaan. Memakai CrewAi/Brain yang sama dengan game.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Brain = require(script.Parent.Parent.CrewAi.Brain)
local Strength = require(script.Parent.Parent.CrewAi.Strength)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs
local NOBODY, PLAYER = "Nobody", "Player"
local SAMPLES = 1000 -- undian merata 0..1 untuk menghitung rata-rata

local LABELS: { [string]: string } = {
	Survive = "Retreat",
	Revive = "Revive",
	Protect = "Guard Downed Crewmate",
	Fight = "Fight",
	Order = "Follow Order",
}

local function number(id: string, label: string, limits: { Default: number, Min: number, Max: number }): SimTypes.Input
	return { Id = id, Label = label, Default = limits.Default, Min = limits.Min, Max = limits.Max }
end

local function situationOf(config: any, values: { [string]: any }): Brain.Situation
	return {
		HealthRatio = values.HealthPercent / 100,
		WalkSpeed = config.AICrew.Stats.WalkSpeed,
		EnemyDistance = values.EnemyDistance,
		Downed = if values.Downed == NOBODY
			then nil
			else {
				Distance = values.DownedDistance,
				SecondsLeft = values.DownedSeconds,
				EnemyDistance = values.DownedEnemyDistance,
				IsPlayer = values.Downed == PLAYER,
			},
		Current = nil,
	}
end

-- Sisa waktu tumbang terbesar yang membuat AI menolong walau ada musuh di dekatnya.
local function emergencyStart(config: any, values: { [string]: any }): string
	if values.Downed == NOBODY then
		return "-"
	end
	for seconds = Config.Life.DownedDuration, 0, -1 do
		local situation = situationOf(config, values);
		(situation.Downed :: Brain.Downed).SecondsLeft = seconds
		if Brain.decide(situation, config.AICrew.Brain) == "Revive" then
			return `{seconds}s left`
		end
	end
	return "Never"
end

local function average(sample: (roll: number) -> number): number
	local total = 0
	for index = 1, SAMPLES do
		total += sample((index - 0.5) / SAMPLES)
	end
	return total / SAMPLES
end

-- Kekuatan Role ini; rata-rata dari semua kemungkinan undian ability.
local function strengthRows(config: any, ability: Strength.Ability): { SimTypes.Row }
	local crew = config.AICrew
	local melee, ranged = config.Tools.Tools[crew.Kit.Melee], config.Tools.Tools[crew.Kit.Ranged]
	local cannon = config.Combat.Cannon
	local shot = cannon.Damage * crew.Cannon.DamageRatio
	local hit = average(function(roll)
		return Strength.meleeDamage(crew, ability, melee.Melee.Damage, roll)
	end)
	local used = average(function(roll)
		return if Strength.savesCannonball(ability, roll) then 0 else cannon.AmmoPerShot
	end)
	return {
		{ Label = "STRENGTH (AVERAGE)", Header = true },
		{ Label = "Shovel Damage per Second", Value = hit / melee.UseCooldown },
		{
			Label = "Flintlock Damage per Second",
			Value = ranged.Ranged.Damage * crew.ToolDamageRatio / ranged.UseCooldown,
		},
		{ Label = "Cannon Damage per Shot", Value = shot },
		{ Label = "Seconds per Cannon Shot", Value = cannon.ReloadTime + crew.Cannon.AimSeconds },
		{ Label = "Damage per Cannonball", Text = if used > 0 then ("%.1f"):format(shot / used) else "Free" },
		{ Label = "Seconds to Patch 1 Hole Level", Value = Strength.repairSeconds(crew, ability) },
		{ Label = "Bag Slots", Value = Strength.bagSlots(crew, ability) },
		{ Label = "Minutes to Regen 0-100%", Value = crew.Stats.MaxHealth / Strength.regenPerSecond(crew) / 60 },
	}
end

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local action, scores = Brain.decide(situationOf(config, values), config.AICrew.Brain)
	local crew = config.AICrew
	local ability = Strength.ability(crew, crew.Roles[values.Role])
	local rows: { SimTypes.Row } = {
		{ Label = "RESULT", Header = true },
		{ Label = "Crew AI Will", Text = LABELS[action] },
		{ Label = "Starts Reviving At", Text = emergencyStart(config, values) },
		{ Label = "SCORES", Header = true },
	}
	for _, name in Brain.Order do
		table.insert(rows, { Label = LABELS[name], Value = scores[name] })
	end
	for _, row in strengthRows(config, ability) do
		table.insert(rows, row)
	end
	return rows
end

return {
	Name = "Crew AI",
	Note = "What one Crew AI decides to do in this situation. Highest score wins.",
	Inputs = {
		{ Id = "Role", Label = "Role", Options = Config.AICrew.RoleOrder :: any, Default = Config.AICrew.RoleOrder[1] },
		number("HealthPercent", "Crew AI Health %", Limits.HealthPercent),
		number("EnemyDistance", "Enemy Distance", Limits.EnemyDistance),
		{ Id = "Downed", Label = "Who Is Down", Options = { PLAYER, "Crew AI", NOBODY }, Default = PLAYER },
		number("DownedDistance", "Distance to Them", Limits.DownedDistance),
		number("DownedSeconds", "Their Seconds Left", Limits.DownedSeconds),
		number("DownedEnemyDistance", "Enemy Distance to Them", Limits.DownedEnemyDistance),
	},
	Sections = {
		{ Title = "Weights", Path = "AICrew.Brain.Weights", Min = 0, Max = 200 },
		{ Title = "Limits", Path = "AICrew.Brain", Min = 0, Max = 200, Skip = { "Weights" } },
		{ Title = "Strength", Path = "AICrew", Min = 0, Max = 5, Only = { "ToolDamageRatio", "HeavyHitMultiplier" } },
		{ Title = "Abilities", Path = "AICrew.Roles", Min = 0, Max = 10 },
		{ Title = "Cannon", Path = "AICrew.Cannon", Min = 0, Max = 10, Only = { "AimSeconds", "DamageRatio" } },
		{ Title = "Repair", Path = "AICrew.Stats", Min = 0.1, Max = 10, Only = { "RepairSeconds" } },
		{ Title = "Regen", Path = "AICrew.Life", Min = 10, Max = 1200, Only = { "FullRegenSeconds" } },
	},
	Run = run,
} :: SimTypes.Simulation
