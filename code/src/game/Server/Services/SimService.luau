--!strict
-- SimService: pelaksana panel simulasi balancing (SimPanelController). Hanya untuk pemain yang lolos DevAccess.
-- Murni hitungan: angka percobaan hanya hidup di salinan Config (Simulations/Sandbox), game tidak terpengaruh.
-- Simulasi baru = 1 modul di Simulations/ + 1 baris di TABS.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local DevAccess = require(script.Parent.Parent.DevAccess)
local Simulations = script.Parent.Parent.Simulations
local CrewAiSim = require(Simulations.CrewAiSim)
local EnemiesSim = require(Simulations.EnemiesSim)
local FortressSim = require(Simulations.FortressSim)
local LootSim = require(Simulations.LootSim)
local Sandbox = require(Simulations.Sandbox)
local SimTypes = require(Simulations.SimTypes)
local WaveSim = require(Simulations.WaveSim)
local WaveTimingSim = require(Simulations.WaveTimingSim)

local TABS: { SimTypes.Simulation } = { LootSim, EnemiesSim, WaveTimingSim, WaveSim, FortressSim, CrewAiSim }

-- Satu baris untuk panel: hasil Config sekarang (Default) berdampingan dengan hasil percobaan (Trial).
type Compared = { Label: string, Header: boolean?, Default: any, Trial: any, Low: number?, High: number? }

local SimService = {}

local function describe(): { any }
	local tabs = {}
	for _, simulation in TABS do
		local sections = {}
		for _, section in simulation.Sections do
			table.insert(sections, { Title = section.Title, Fields = Sandbox.fields(section) })
		end
		table.insert(tabs, {
			Name = simulation.Name,
			Note = simulation.Note,
			Inputs = simulation.Inputs,
			Sections = sections,
		})
	end
	return tabs
end

local function readInputs(simulation: SimTypes.Simulation, given: any): { [string]: any }
	local values: { [string]: any } = {}
	for _, input in simulation.Inputs do
		local value = given[input.Id]
		if input.Options then
			values[input.Id] = if Guard.isOneOf(value, input.Options) then value else input.Default
		else
			local number = if Guard.isFiniteNumber(value) then value else input.Default
			values[input.Id] = math.clamp(math.round(number), input.Min :: number, input.Max :: number)
		end
	end
	return values
end

local function readChanges(given: any): { [string]: number }
	local changes: { [string]: number } = {}
	for path, value in given do
		if type(path) == "string" and Guard.isFiniteNumber(value) then
			changes[path] = value
		end
	end
	return changes
end

local function compare(defaults: { SimTypes.Row }, trials: { SimTypes.Row }): { Compared }
	assert(#defaults == #trials, "Susunan baris simulasi berubah")
	local rows: { Compared } = {}
	for index, trial in trials do
		assert(trial.Value == nil or Guard.isFiniteNumber(trial.Value), `{trial.Label} tidak terhingga`)
		table.insert(rows, {
			Label = trial.Label,
			Header = trial.Header,
			Default = defaults[index].Text or defaults[index].Value,
			Trial = trial.Text or trial.Value,
			Low = trial.Low,
			High = trial.High,
		})
	end
	return rows
end

local function run(request: any): { Ok: boolean, Rows: { Compared }?, Error: string? }
	local simulation = if type(request) == "table" then TABS[request.Tab] else nil
	if not simulation or type(request.Inputs) ~= "table" or type(request.Changes) ~= "table" then
		return { Ok = false, Error = "Invalid" }
	end
	local inputs = readInputs(simulation, request.Inputs)
	local changes = readChanges(request.Changes)
	-- Angka percobaan bisa mustahil (mis. semua bobot 0, atau pembagi 0).
	local ok, result = pcall(function()
		local defaults = simulation.Run(Sandbox.create({}), inputs)
		local trials = if next(changes) then simulation.Run(Sandbox.create(changes), inputs) else defaults
		return compare(defaults, trials)
	end)
	if not ok then
		warn(`[Sim] {simulation.Name}: {result}`)
		return { Ok = false, Error = "Impossible" }
	end
	return { Ok = true, Rows = result }
end

function SimService:Start()
	local tabs = describe()
	Net.func("SimAction").OnServerInvoke = function(player: Player, action: unknown, request: unknown)
		if not DevAccess.isAllowed(player) then
			return { Ok = false, Error = "NoAccess" }
		end
		if action == "Describe" then
			return { Ok = true, Tabs = tabs }
		elseif action == "Run" then
			return run(request)
		end
		return { Ok = false, Error = "Invalid" }
	end
end

return SimService
