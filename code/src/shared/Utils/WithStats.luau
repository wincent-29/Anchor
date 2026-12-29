--!strict
-- Menyatukan tampilan tiap entri Config (nama, warna, ukuran) dengan angkanya di Config/Balancing.
-- Keduanya wajib punya entri yang sama; kalau tidak, game berhenti saat dimuat dengan pesan jelas.

local function withStats(label: string, looks: { [string]: any }, stats: { [string]: any }): { [string]: any }
	for id in stats do
		assert(looks[id], `[Config] {label}: "{id}" ada di Balancing tetapi belum punya tampilan`)
	end
	local merged = {}
	for id, look in looks do
		local numbers = stats[id]
		assert(numbers, `[Config] {label}: "{id}" belum punya angka di Balancing`)
		local entry = table.clone(look)
		for key, value in numbers do
			entry[key] = value
		end
		merged[id] = entry
	end
	return merged
end

return withStats
