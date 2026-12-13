--!strict
-- Matematika grid hex POINTY-TOP dengan koordinat axial (q, r), dipakai BERSAMA server & klien
-- (Map Generator, Boundary Fog di ShipSimulation, dinding kabut & Hex Map UI nanti).
-- Layer N (Layer 1 = Fortress di (0, 0)) = cincin berjarak N - 1 dari pusat = 6 * (N - 1) sel.
-- Konversi dunia: x = R * sqrt(3) * (q + r / 2), z = R * 1.5 * r (R = jari-jari sel, pusat -> sudut).

local SQRT3 = math.sqrt(3)

local HexGrid = {}

export type Hex = { Q: number, R: number }

-- 6 arah axial berurutan (berlawanan jarum jam). Urutan tetap agar hasil generator deterministik.
HexGrid.Directions = table.freeze({
	{ Q = 1, R = 0 },
	{ Q = 1, R = -1 },
	{ Q = 0, R = -1 },
	{ Q = -1, R = 0 },
	{ Q = -1, R = 1 },
	{ Q = 0, R = 1 },
} :: { Hex })

function HexGrid.key(q: number, r: number): string
	return `{q},{r}`
end

-- Jarak sel ke pusat (jumlah langkah).
function HexGrid.distance(q: number, r: number): number
	return (math.abs(q) + math.abs(r) + math.abs(q + r)) // 2
end

function HexGrid.layerOf(q: number, r: number): number
	return HexGrid.distance(q, r) + 1
end

-- Semua sel cincin berjarak `radius` dari pusat, urutan tetap (radius 0 = hanya pusat).
function HexGrid.ring(radius: number): { Hex }
	if radius <= 0 then
		return { { Q = 0, R = 0 } }
	end
	local cells: { Hex } = {}
	-- Mulai dari arah ke-5 dikali radius, lalu jalan 6 sisi masing-masing `radius` langkah.
	local start = HexGrid.Directions[5]
	local q, r = start.Q * radius, start.R * radius
	for side = 1, 6 do
		local dir = HexGrid.Directions[side]
		for _ = 1, radius do
			table.insert(cells, { Q = q, R = r })
			q += dir.Q
			r += dir.R
		end
	end
	return cells
end

function HexGrid.neighbors(q: number, r: number): { Hex }
	local result: { Hex } = {}
	for _, dir in HexGrid.Directions do
		table.insert(result, { Q = q + dir.Q, R = r + dir.R })
	end
	return result
end

-- Pusat sel di dunia (Y = 0).
function HexGrid.toWorld(q: number, r: number, hexRadius: number): Vector3
	return Vector3.new(hexRadius * SQRT3 * (q + r / 2), 0, hexRadius * 1.5 * r)
end

-- Sel yang memuat titik dunia (x, z) dengan pembulatan kubik.
function HexGrid.fromWorld(x: number, z: number, hexRadius: number): (number, number)
	local fq = (SQRT3 / 3 * x - z / 3) / hexRadius
	local fr = (2 / 3 * z) / hexRadius
	local fs = -fq - fr
	local q, r, s = math.round(fq), math.round(fr), math.round(fs)
	local dq, dr, ds = math.abs(q - fq), math.abs(r - fr), math.abs(s - fs)
	if dq > dr and dq > ds then
		q = -r - s
	elseif dr > ds then
		r = -q - s
	end
	return q, r
end

-- Layer sel tempat titik dunia (x, z) berada.
function HexGrid.layerAt(x: number, z: number, hexRadius: number): number
	local q, r = HexGrid.fromWorld(x, z, hexRadius)
	return HexGrid.layerOf(q, r)
end

-- Jari-jari lingkaran dalam sel (pusat -> tengah sisi).
function HexGrid.innerRadius(hexRadius: number): number
	return hexRadius * SQRT3 / 2
end

-- Jarak terjauh tepi peta dari pusat untuk `layerCount` layer (dipakai ukuran Terrain Water).
function HexGrid.mapExtent(layerCount: number, hexRadius: number): number
	return (layerCount - 1) * SQRT3 * hexRadius + hexRadius
end

return HexGrid
