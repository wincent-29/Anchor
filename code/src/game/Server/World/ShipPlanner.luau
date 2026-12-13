--!strict
-- Undian kapal Roaming satu layer (hitungan murni): tiap sel laut kosong punya peluang, sampai batas layer tercapai.
-- Dipakai EnemyShipService dan simulasi balancing. Angka: EnemiesConfig.ShipSpawn.

local LayerValue = require(script.Parent.LayerValue)

export type Settings = { ChancePerCell: { [number]: number }, MaxPerLayer: { [number]: number } }

local ShipPlanner = {}

-- `place` menaruh kapal di sel itu; false = tidak ada tempat, jadi tidak dihitung. Hasil = jumlah kapal.
function ShipPlanner.populate<T>(
	random: Random,
	cells: { T },
	layer: number,
	settings: Settings,
	place: (cell: T) -> boolean
): number
	local chance = LayerValue.get(settings.ChancePerCell, layer, 0)
	local limit = LayerValue.get(settings.MaxPerLayer, layer, 0)
	random:Shuffle(cells)
	local count = 0
	for _, cell in cells do
		if count >= limit then
			break
		end
		if random:NextNumber() < chance and place(cell) then
			count += 1
		end
	end
	return count
end

return ShipPlanner
