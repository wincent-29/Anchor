--!strict
-- Nilai Config per layer. Layer tanpa angka memakai layer di bawahnya.

local LayerValue = {}

function LayerValue.get(values: { [number]: number }, layer: number, default: number): number
	for current = layer, 1, -1 do
		local value = values[current]
		if value then
			return value
		end
	end
	return default
end

return LayerValue
