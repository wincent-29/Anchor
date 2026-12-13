--!strict
-- BERAPA BANYAK isi tiap pulau (letak titiknya: IslandLayoutsConfig). Semua angka awal *(AI)*.
-- Alur: jumlah container, tool, dan X diundi berbobot -> dibagi acak ke titik spawn milik prefab pulau itu.
--
-- Cara baca tabel jumlah: { [jumlah] = bobot }. Bobot 3 muncul 3x lebih sering daripada bobot 1.
--   Contoh Tools = { [0] = 6, [1] = 3, [2] = 1 } -> 60% zonk semua, 30% satu tool, 10% dua tool.
-- Jumlah yang melebihi titik tersedia dipotong (ada peringatan di Output).

export type Counts = { [number]: number }
export type IslandContent = {
	Containers: Counts,
	LootMultiplier: number, -- pengali isi tiap container
	Tools: Counts, -- di luar Treasure Map, yang selalu 1 dan memakai titik tool juga
	ToolLoot: { [string]: number }, -- { [ToolId] = bobot }
	Marks: Counts, -- jumlah X yang dibuka satu Treasure Map
}

return {
	-- Aturan Kumulatif: makin tinggi tipenya, makin banyak isinya.
	Types = {
		Type1 = {
			Containers = { [5] = 1, [6] = 2, [7] = 3, [8] = 2, [9] = 1 },
			LootMultiplier = 1,
			Tools = { [0] = 6, [1] = 3, [2] = 1 },
			ToolLoot = { ShovelT2 = 1 },
			Marks = { [1] = 5, [2] = 1 },
		},
		Type2 = {
			Containers = { [9] = 1, [10] = 2, [11] = 3, [12] = 2, [13] = 1 },
			LootMultiplier = 1.25,
			Tools = { [0] = 2, [1] = 5, [2] = 3, [3] = 1 },
			ToolLoot = { ShovelT2 = 1 },
			Marks = { [1] = 3, [2] = 2 },
		},
		Type3 = {
			Containers = { [13] = 1, [15] = 2, [16] = 3, [17] = 2, [19] = 1 },
			LootMultiplier = 1.5,
			Tools = { [1] = 3, [2] = 4, [3] = 2, [4] = 1 },
			ToolLoot = { ShovelT2 = 1 },
			Marks = { [1] = 2, [2] = 4, [3] = 1 },
		},
		Final = {
			Containers = { [18] = 1, [20] = 3, [22] = 1 },
			LootMultiplier = 2,
			Tools = { [3] = 2, [4] = 3, [5] = 2 },
			ToolLoot = { ShovelT2 = 1 },
			Marks = { [2] = 3, [3] = 2 },
		},
	} :: { [string]: IslandContent },

	-- Jenis container untuk tiap titik (bobot).
	ContainerKinds = { Barrel = 4, Crate = 4, FruitTree = 2 } :: { [string]: number },

	-- Penggeser bobot supaya kesulitan terasa dinamis. Positif = condong ke jumlah banyak, negatif = sedikit,
	-- 0 = matikan. Nilai 1 membuat jumlah terbanyak +-2,7x lebih mungkin dibanding jumlah tersedikit.
	Bias = {
		PerLayer = 0.4, -- tiap layer setelah Layer 2
		Mode = { Easy = 0.4, Medium = 0, Hard = -0.4, Extreme = -0.8 } :: { [string]: number },
		Session = 1, -- pulau-pulau sebelumnya pelit -> pulau berikutnya condong banyak (dan sebaliknya)
		Island = 0.8, -- container di pulau ini sedikit -> tool & X condong banyak (dan sebaliknya)
	},
}
