--!strict
-- Rata-rata dan rentang dari banyak sampel (satu sampel = satu peta atau satu pulau), per kelompok.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local SimTypes = require(script.Parent.SimTypes)

local SimConfig = Config.Sim

export type SampleStats = {
	add: (group: string, name: string, amount: number) -> (),
	commit: (group: string) -> (),
	rows: (groups: { string }) -> { SimTypes.Row },
}

local SampleStats = {}

local function at(sorted: { number }, percentile: number): number
	return sorted[math.clamp(math.round(percentile * (#sorted - 1)) + 1, 1, #sorted)]
end

local function summarize(name: string, values: { number }): SimTypes.Row
	if #values == 0 then
		return { Label = name, Value = 0, Low = 0, High = 0 }
	end
	table.sort(values)
	local total = 0
	for _, value in values do
		total += value
	end
	return {
		Label = name,
		Value = total / #values,
		Low = at(values, SimConfig.LowPercentile),
		High = at(values, SimConfig.HighPercentile),
	}
end

-- `names` = baris hasil tiap kelompok, berurutan.
function SampleStats.new(names: { string }): SampleStats
	local open: { [string]: { [string]: number } } = {} -- sampel yang sedang berjalan per kelompok
	local samples: { [string]: { [string]: { number } } } = {}

	local function samplesOf(group: string): { [string]: { number } }
		local stored = samples[group]
		if not stored then
			stored = {}
			for _, name in names do
				stored[name] = {}
			end
			samples[group] = stored
		end
		return stored
	end

	local stats = {}

	function stats.add(group: string, name: string, amount: number)
		local current = open[group] or {}
		open[group] = current
		current[name] = (current[name] or 0) + amount
	end

	-- Tutup sampel. Baris yang tidak disebut dihitung 0.
	function stats.commit(group: string)
		local current = open[group] or {}
		for name, values in samplesOf(group) do
			table.insert(values, current[name] or 0)
		end
		open[group] = nil
	end

	function stats.rows(groups: { string }): { SimTypes.Row }
		local rows: { SimTypes.Row } = {}
		for _, group in groups do
			table.insert(rows, { Label = group, Header = true })
			for _, name in names do
				table.insert(rows, summarize(name, samplesOf(group)[name]))
			end
		end
		return rows
	end

	return stats
end

return SampleStats
