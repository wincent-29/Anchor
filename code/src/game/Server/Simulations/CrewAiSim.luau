--!strict
-- Simulasi keputusan kru AI (C7): aksi apa yang dipilih pada satu keadaan. Memakai CrewAi/Brain yang sama dengan game.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Brain = require(script.Parent.Parent.CrewAi.Brain)
local SimTypes = require(script.Parent.SimTypes)

local Limits = Config.Sim.Inputs
local NOBODY, PLAYER = "Nobody", "Player"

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
		WalkSpeed = config.AICrew.Roles[values.Role].WalkSpeed,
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

local function run(config: any, values: { [string]: any }): { SimTypes.Row }
	local action, scores = Brain.decide(situationOf(config, values), config.AICrew.Brain)
	local tool = config.Tools.Tools[config.AICrew.Roles[values.Role].Tool]
	local attack = tool.Ranged or tool.Melee
	local rows: { SimTypes.Row } = {
		{ Label = "RESULT", Header = true },
		{ Label = "Crew AI Will", Text = LABELS[action] },
		{ Label = "Starts Reviving At", Text = emergencyStart(config, values) },
		{ Label = "Damage per Second", Value = attack.Damage * config.AICrew.ToolDamageRatio / tool.UseCooldown },
		{ Label = "SCORES", Header = true },
	}
	for _, name in Brain.Order do
		table.insert(rows, { Label = LABELS[name], Value = scores[name] })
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
		{ Title = "Strength", Path = "AICrew", Min = 0, Max = 5, Only = { "ToolDamageRatio" } },
	},
	Run = run,
} :: SimTypes.Simulation
