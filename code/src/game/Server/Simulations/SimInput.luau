--!strict
-- Kotak angka di bagian Situation panel SIM. `limits` dari SimConfig.Inputs.

local SimTypes = require(script.Parent.SimTypes)

local SimInput = {}

function SimInput.number(
	id: string,
	label: string,
	limits: { Default: number, Min: number, Max: number }
): SimTypes.Input
	return { Id = id, Label = label, Default = limits.Default, Min = limits.Min, Max = limits.Max }
end

return SimInput
