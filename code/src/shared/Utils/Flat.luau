--!strict
-- Hitungan arah & jarak di bidang datar (Y diabaikan).

local Flat = {}

function Flat.vector(vector: Vector3): Vector3
	return Vector3.new(vector.X, 0, vector.Z)
end

function Flat.distance(a: Vector3, b: Vector3): number
	return Flat.vector(a - b).Magnitude
end

-- Arah datar sepanjang 1; `fallback` (bawaan -Z) bila vektornya hampir tegak.
function Flat.unit(vector: Vector3, fallback: Vector3?): Vector3
	local result = Flat.vector(vector)
	return if result.Magnitude > 1e-3 then result.Unit else fallback or -Vector3.zAxis
end

-- Sudah di titik jalur: cukup dekat mendatar dan di ketinggian yang sama (jalur bisa lewat di atas / bawahnya).
function Flat.reached(point: Vector3, position: Vector3, reach: number, height: number): boolean
	return Flat.distance(point, position) <= reach and math.abs(point.Y - position.Y) <= height
end

return Flat
