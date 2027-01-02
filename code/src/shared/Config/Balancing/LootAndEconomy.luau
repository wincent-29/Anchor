--!strict
-- LOOT & EKONOMI: isi pulau (termasuk jumlah musuh), jatuhan, harga, dan Gold. Tambahan menurut ukuran kru: Balancing/Modes.
--
-- Cara baca tabel jumlah: { [jumlah] = bobot }. Bobot 3 muncul 3x lebih sering daripada bobot 1.
--   Contoh Tools = { [0] = 6, [1] = 3, [2] = 1 } -> 60% zonk semua, 30% satu tool, 10% dua tool.

return {
	-- ===== Isi pulau per tipe =====
	-- Enemies hanya untuk pulau tanpa quest; musuh pulau ber-quest: Config/IslandQuests/<Pulau>.Groups.
	Islands = {
		Type1 = {
			Containers = { [5] = 1, [6] = 2, [7] = 3, [8] = 2, [9] = 1 },
			LootMultiplier = 1,
			Tools = { [0] = 6, [1] = 3, [2] = 1 },
			ToolLoot = {
				Flintlock = 3,
				Cutlass = 3,
				Shovel = 1,
				BoardingAxe = 2,
				BoardingPike = 2,
				DualDagger = 2,
				Blunderbuss = 2,
			},
			Marks = { [1] = 5, [2] = 1 },
			Enemies = { [1] = 2, [2] = 3, [3] = 1 },
			EnemyKinds = { Skeleton = 1 },
		},
		Type2 = {
			Containers = { [9] = 1, [10] = 2, [11] = 3, [12] = 2, [13] = 1 },
			LootMultiplier = 1.25,
			Tools = { [0] = 2, [1] = 5, [2] = 3, [3] = 1 },
			ToolLoot = {
				Flintlock = 2,
				Cutlass = 2,
				Shovel = 1,
				BoardingAxe = 2,
				BoardingPike = 2,
				DualDagger = 2,
				Blunderbuss = 2,
			},
			Marks = { [1] = 3, [2] = 2 },
			Enemies = { [2] = 1, [3] = 3, [4] = 2 },
			EnemyKinds = { Skeleton = 1 },
		},
		Type3 = {
			Containers = { [13] = 1, [15] = 2, [16] = 3, [17] = 2, [19] = 1 },
			LootMultiplier = 1.5,
			Tools = { [1] = 3, [2] = 4, [3] = 2, [4] = 1 },
			ToolLoot = {
				Flintlock = 2,
				Cutlass = 2,
				Shovel = 1,
				BoardingAxe = 2,
				BoardingPike = 2,
				DualDagger = 2,
				Blunderbuss = 2,
			},
			Marks = { [1] = 2, [2] = 4, [3] = 1 },
			Enemies = { [4] = 2, [5] = 3, [6] = 2 },
			EnemyKinds = { Skeleton = 1 },
		},
		Final = {
			Containers = { [18] = 1, [20] = 3, [22] = 1 },
			LootMultiplier = 2,
			Tools = { [3] = 2, [4] = 3, [5] = 2 },
			ToolLoot = {
				Flintlock = 2,
				Cutlass = 2,
				Shovel = 1,
				BoardingAxe = 2,
				BoardingPike = 2,
				DualDagger = 2,
				Blunderbuss = 2,
			},
			Marks = { [2] = 3, [3] = 2 },
			Enemies = { [7] = 2, [8] = 3, [9] = 2 },
			EnemyKinds = { Skeleton = 1 },
		},
	},

	-- Penggeser bobot supaya kesulitan terasa dinamis. Positif = condong ke jumlah banyak, negatif = sedikit,
	-- 0 = matikan. Nilai 1 membuat jumlah terbanyak +-2,7x lebih mungkin dibanding jumlah tersedikit.
	Bias = {
		PerLayer = 0.4, -- tiap layer setelah Layer 2
		Mode = { Easy = 0.4, Medium = 0, Hard = -0.4, Extreme = -0.8 } :: { [string]: number },
		Session = 1, -- pulau-pulau sebelumnya pelit -> pulau berikutnya condong banyak (dan sebaliknya)
		-- Musuh memakai arah sebaliknya dari Mode: mode sulit = lebih banyak musuh.
		Island = 0.8, -- container di pulau ini sedikit -> tool & X condong banyak (dan sebaliknya)
	},

	-- Bobot. Legendary (tier 3) hanya di Final Island; di pulau biasa dari quest Tipe 3 (keputusan user 2026-12-24).
	TierWeights = {
		Early = { [1] = 65, [2] = 25, [3] = 0 },
		Middle = { [1] = 15, [2] = 60, [3] = 0 },
		Late = { [1] = 0, [2] = 100, [3] = 0 },
		Final = { [1] = 0, [2] = 45, [3] = 55 },
	},
	StageEnds = { Early = 0.4, Middle = 0.8 }, -- batas tahap (fraksi jumlah pulau); sisanya = Late; Final Island = Final

	-- ===== Isi container & jatuhan =====
	-- Isi tiap jenis container (dikali LootMultiplier tipe pulau). Jumlah & letak container: IslandContentConfig, IslandLayoutsConfig.
	Loot = {
		Barrel = {
			{ Resource = "Food", Min = 1, Max = 2, Chance = 0.7 },
			{ Resource = "Wood", Min = 2, Max = 4, Chance = 0.8 },
		},
		Crate = {
			{ Resource = "Cannonball", Min = 2, Max = 5, Chance = 0.75 },
			{ Resource = "Bullet", Min = 4, Max = 10, Chance = 0.6 },
			{ Resource = "Wood", Min = 1, Max = 3, Chance = 0.35 },
		},
		FruitTree = {
			{ Resource = "Food", Min = 2, Max = 3, Chance = 1 },
		},
		-- Dijatuhkan musuh darat.
		EnemyDrop = {
			{ Resource = "Bullet", Min = 3, Max = 6, Chance = 0.6 },
			{ Resource = "Food", Min = 1, Max = 1, Chance = 0.4 },
		},
		-- Puing kapal musuh yang tenggelam.
		Wreckage = {
			{ Resource = "Wood", Min = 4, Max = 8, Chance = 1 },
			{ Resource = "Cannonball", Min = 3, Max = 6, Chance = 0.8 },
			{ Resource = "Bullet", Min = 4, Max = 8, Chance = 0.4 },
		},
	},
	ContainerRespawnSeconds = 180, -- container kosong terisi lagi setelah ini
	DropLifetime = 150, -- isi yang dijatuhkan musuh menghilang setelah ini
	-- Isi stok kapal saat sesi baru dimulai (dikali ShipStartingStockScale per mode). Stok menjadi 0 bila kapal tenggelam.
	ShipStartingStock = { Wood = 30, Cannonball = 25, Food = 15 },
	ShipStartingStockScale = { Easy = 1, Medium = 1.25, Hard = 1.5, Extreme = 1.75 },

	-- ===== Gold =====
	StartingGold = 0, -- Gold tiap pemain saat masuk sesi
	-- Harga jual peti treasure.
	TreasureGold = { OldChest = 100, SailorChest = 200, CaptainChest = 350, RoyalChest = 700, LegendaryChest = 1200 },
	-- Treasure dasar yang terkubur di X per tipe pulau (kru 1 orang).
	TreasureByIsland = {
		Type1 = "OldChest",
		Type2 = "SailorChest",
		Type3 = "CaptainChest",
		Final = "RoyalChest",
	},
	DigRequired = 5, -- total kemajuan galian (Shovel Tier 1 = 1 per galian)
	TreasureCarrySpeed = 0.7, -- kecepatan jalan selama membawa

	-- ===== Merchant =====
	Prices = { Wood = 5, Food = 10, Cannonball = 8, Bullet = 3 },
	-- Pengali harga & stok penuh tiap merchant.
	Merchants = {
		Fortress = {
			PriceMultiplier = 1,
			Stock = { Wood = 40, Food = 20, Cannonball = 40, Bullet = 72 },
		},
		Island = {
			PriceMultiplier = 1,
			Stock = { Wood = 10, Food = 5, Cannonball = 10, Bullet = 24 },
		},
	},
	MerchantResetInterval = 300, -- dtk antar stok merchant penuh lagi

	-- ===== Blacksmith =====
	-- Biaya Gold untuk menaikkan tier tool: [1] = T1 -> T2, [2] = T2 -> T3, [3] = T3 -> T4.
	ToolUpgradeGold = { [1] = 100, [2] = 175, [3] = 300 },
}
