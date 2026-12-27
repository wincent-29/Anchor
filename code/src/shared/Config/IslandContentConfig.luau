--!strict
-- BERAPA BANYAK isi tiap pulau, termasuk musuh darat (letak titiknya: IslandLayoutsConfig). Semua angka awal *(AI)*.
-- Alur: jumlah container, tool, dan X diundi berbobot -> dibagi acak ke titik spawn milik prefab pulau itu.
--
-- Cara baca tabel jumlah: { [jumlah] = bobot }. Bobot 3 muncul 3x lebih sering daripada bobot 1.
--   Contoh Tools = { [0] = 6, [1] = 3, [2] = 1 } -> 60% zonk semua, 30% satu tool, 10% dua tool.
-- Ini angka untuk 1 pemain; tambahan menurut ukuran kru: CrewScalingConfig.
-- Jumlah yang melebihi titik tersedia dipotong (ada peringatan di Output).

export type Counts = { [number]: number }
export type IslandContent = {
	Containers: Counts,
	LootMultiplier: number, -- pengali isi tiap container
	Tools: Counts, -- di luar Treasure Map, yang selalu 1 dan memakai titik tool juga
	ToolLoot: { [string]: number }, -- { [nama di ToolsConfig.Weapons] = bobot }; tier-nya diundi ToolDrops
	Marks: Counts, -- jumlah X yang dibuka satu Treasure Map
	Enemies: Counts, -- musuh darat
	EnemyKinds: { [string]: number }, -- { [EnemyId] = bobot }, lihat EnemiesConfig.Land
}
-- Pengganti isi tipe untuk satu prefab pulau; yang kosong memakai angka tipenya.
export type IslandOverride = {
	Enemies: Counts?,
	EnemyKinds: { [string]: number }?,
	-- Susunan tetap, menggantikan Enemies: entri ke-n berdiri di titik Enemy ke-n (penjaga Beacon dulu). Tambahan karena
	-- ukuran kru memakai titik berikutnya dan jenis dari EnemyKinds.
	EnemyOrder: { string }?,
}

local function timberfallEnemies(): { string }
	local order = { "BroadsideCaptain", "Corsair", "Corsair", "CorsairGunner", "MarauderGunner" }
	local groups = {
		{ "Marauder", "Marauder", "MarauderGunner", "CorsairGunner" }, -- bantuan di puncak
		{ "Marauder", "Marauder", "MarauderGunner" }, -- gerbang utara
		{ "Marauder", "MarauderGunner" }, -- gerbang tenggara
		{ "Marauder", "MarauderGunner" }, -- gerbang barat daya
		{ "Pirate", "Pirate", "Marauder", "Marauder", "Pirate", "PirateGunner", "PirateGunner", "MarauderGunner" },
		{ "Pirate", "Pirate", "Marauder", "Marauder", "Pirate", "PirateGunner", "PirateGunner", "MarauderGunner" },
		{ "Pirate", "Marauder", "Pirate" }, -- Sawmill Yard
	}
	for _, group in groups do
		table.move(group, 1, #group, #order + 1, order)
	end
	return order
end

local function floodgateEnemies(): { string }
	local order = { "TideWarden", "AbyssalDrowned", "AbyssalDrowned", "AbyssalHarpooner", "BarnacledHarpooner" }
	local gate = { "Drowned", "Drowned", "BarnacledDrowned", "DrownedHarpooner", "BarnacledHarpooner" }
	local row = {
		"Drowned",
		"Drowned",
		"BarnacledDrowned",
		"BarnacledDrowned",
		"DrownedHarpooner",
		"Drowned",
		"BarnacledHarpooner",
	}
	local groups = {
		{ "Drowned", "Drowned", "DrownedHarpooner" }, -- lereng utara
		{ "Drowned", "Drowned", "DrownedHarpooner" }, -- lereng selatan
		gate, -- pintu air barat
		gate, -- pintu air timur
		row, -- West Row
		row, -- East Row
	}
	for _, group in groups do
		table.move(group, 1, #group, #order + 1, order)
	end
	return order
end

local function havenbrookEnemies(): { string }
	local order =
		{ "BroadsideCaptain", "Corsair", "Corsair", "MarauderGunner", "MarauderGunner", "Marauder", "Marauder" }
	local landing = { "Marauder", "Pirate", "Pirate", "PirateGunner", "PirateGunner", "Pirate" }
	for _ = 1, 2 do -- tenggara, barat daya
		table.move(landing, 1, #landing, #order + 1, order)
	end
	return order
end

local function redtideEnemies(): { string }
	local order = { "BroadsideCaptain", "Corsair", "Corsair", "CorsairGunner", "CorsairGunner" } -- teras
	local low = { "Marauder", "Pirate", "PirateGunner" }
	local high = { "Marauder", "MarauderGunner", "Marauder" }
	-- halaman, jurang, aula, lantai 1 & galeri (E06-E20), lalu lantai 2-6 kedua menara (E21-E33); makin tinggi makin kuat
	for _, group in { low, low, low, low, low, high, high, high, high, { "Corsair" } } do
		table.move(group, 1, #group, #order + 1, order)
	end
	return order
end

local function pinewatchEnemies(): { string }
	local order = { "BoneWarden", "FogCaptain", "FogCaptain", "ArmoredSkeletonGunner", "ArmoredSkeletonGunner" }
	local battery = { "Skeleton", "Skeleton", "ArmoredSkeleton", "Skeleton", "SkeletonGunner", "ArmoredSkeletonGunner" }
	local yard = { "ArmoredSkeleton", "Skeleton", "Skeleton", "Skeleton", "SkeletonGunner", "SkeletonGunner" }
	for _, group in { battery, battery, battery, yard, yard } do -- barat, timur, selatan, lapangan utara, halaman selatan
		table.move(group, 1, #group, #order + 1, order)
	end
	return order
end

return {
	-- Aturan Kumulatif: makin tinggi tipenya, makin banyak isinya.
	Types = {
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
				CaptainsGreatsword = 2,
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
				CaptainsGreatsword = 2,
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
				CaptainsGreatsword = 2,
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
				CaptainsGreatsword = 2,
				Blunderbuss = 2,
			},
			Marks = { [2] = 3, [3] = 2 },
			Enemies = { [7] = 2, [8] = 3, [9] = 2 },
			EnemyKinds = { Skeleton = 1 },
		},
	} :: { [string]: IslandContent },

	-- Faksi tiap pulau: satu pulau = satu faksi (vault Content_Lists/World_and_Enemies 2 & 4.1). Bobot = jumlah tiap
	-- spesies di vault. JUMLAH musuh baru dipakai pulau yang layout-nya sudah dibuat; sisanya masih angka tipenya.
	Islands = {
		-- 5 Pirate + 2 Marauder (keputusan user 2026-12-24): lima di Beacon, dua bersembunyi di Hidden Cove.
		T1_Palms = {
			EnemyOrder = { "Marauder", "Marauder", "Pirate", "Pirate", "Pirate", "Pirate", "Pirate" },
			EnemyKinds = { Pirate = 1 },
		},
		-- 6 mengepung Beacon, 2 di ujung batang berongga. Dua di antaranya jadi ranged setelah ranged ada (vault).
		T1_MossyHollow = {
			EnemyOrder = {
				"Skeleton",
				"Skeleton",
				"Skeleton",
				"Skeleton",
				"Skeleton",
				"Skeleton",
				"Skeleton",
				"Skeleton",
			},
			EnemyKinds = { Skeleton = 1 },
		},
		-- 6 Pirate + 1 Marauder (user 2026-12-24): enam di Beacon, satu Pirate menjaga tenda besar.
		T1_OldCampsite = {
			EnemyOrder = { "Marauder", "Pirate", "Pirate", "Pirate", "Pirate", "Pirate", "Pirate" },
			EnemyKinds = { Pirate = 1 },
		},
		-- 4 Drowned + 2 Barnacled Drowned (user 2026-12-24), semua di Beacon.
		T1_VerdantGorge = {
			EnemyOrder = { "BarnacledDrowned", "BarnacledDrowned", "Drowned", "Drowned", "Drowned", "Drowned" },
			EnemyKinds = { Drowned = 1 },
		},
		-- 8 Pirate: enam di puncak Beacon, dua di jalur naik. Tiga di antaranya jadi ranged setelah ranged ada (vault).
		T1_MistyPines = {
			EnemyOrder = { "Pirate", "Pirate", "Pirate", "Pirate", "Pirate", "Pirate", "Pirate", "Pirate" },
			EnemyKinds = { Pirate = 1 },
		},
		-- 6 Drowned, semua mengepung Beacon.
		T1_AmberMeadow = {
			EnemyOrder = { "Drowned", "Drowned", "Drowned", "Drowned", "Drowned", "Drowned" },
			EnemyKinds = { Drowned = 1 },
		},
		-- Jumlah & jenis musuh menunggu keputusan user (2026-12-24); sementara angka tipenya, semua Skeleton.
		T2_ShipbreakerYard = { EnemyKinds = { Skeleton = 1 } },
		-- Rancangan 28 musuh (E01-E28, vault World_and_Enemies 2) dipasang di sesi scripting; sementara angka tipenya.
		T2_Outpost = { EnemyKinds = { Pirate = 1 } },
		-- Rancangan 14 musuh (E01-E14, vault World_and_Enemies 2) dipasang di sesi scripting; sementara angka tipenya.
		T2_Lighthouse = { EnemyKinds = { Skeleton = 8, Drowned = 6 } },
		T2_ShipbreakerYard_Old = { EnemyKinds = { Skeleton = 1 } },
		T2_Lighthouse_Old = { EnemyKinds = { Skeleton = 8, Drowned = 6 } },
		-- Dihuni Drowned (user 2026-12-26). Rancangan 29 musuh (vault World_and_Enemies 2) dipasang di sesi scripting.
		T2_Harbor = { EnemyKinds = { Drowned = 1 } },
		-- Rancangan 14 musuh (E01-E14, vault World_and_Enemies 2) dipasang di sesi scripting; sementara angka tipenya.
		T2_SailorsRest = { EnemyKinds = { Skeleton = 1 } },
		-- Rancangan 26 musuh (E01-E26, tools/island_smugglers_den.py) dipasang di sesi scripting; sementara angka tipenya.
		T2_SmugglersDen = { EnemyKinds = { Pirate = 1 } },
		-- Jumlah & jenis musuh belum diputuskan user; sementara angka tipenya, semua Pirate.
		T3_CorsairsHollow = { EnemyKinds = { Pirate = 1 } },
		-- 35 Raiders (user 2026-12-27), urut titik di tools/island_timberfall_chute.py: puncak 9, gerbang 7, dua menara 16,
		-- Sawmill 3. Menara ketiga (E36-E43) menunggu kode undian menara. Sebaran jenisnya *(AI)*.
		T3_TimberfallChute = {
			EnemyOrder = timberfallEnemies(),
			EnemyKinds = { Pirate = 1 },
		},
		-- 35 Drowned *(AI)*, urut titik di tools/island_floodgate_valley.py: alun-alun 5, lereng 6, dua pintu air 10, dua petak 14.
		T3_FloodgateValley = {
			EnemyOrder = floodgateEnemies(),
			EnemyKinds = { Drowned = 1 },
		},
		-- 35 Skeleton *(AI)*, urut titik di tools/island_pinewatch_fort.py: pantai duel 5, tiga baterai 18, dua halaman 12.
		T3_PinewatchFort = {
			EnemyOrder = pinewatchEnemies(),
			EnemyKinds = { Skeleton = 1 },
		},
		T3_Village = { EnemyKinds = { Pirate = 1 } },
		T3_Temple = { EnemyKinds = { Skeleton = 18, Drowned = 8 } },
		-- Chained Island "Distress Signal", semuanya Raiders (user 2026-12-27); jumlah & jenis *(AI)*, vault Content_Lists/Distress_Signal.
		-- Empat perampok yang mencari kedua pelaut, di gundukan barat.
		DS1_SignalCove = { EnemyOrder = { "Pirate", "Pirate", "PirateGunner", "Pirate" }, EnemyKinds = { Pirate = 1 } },
		-- Penyerang awal (19): kapten & 6 pengawal di pantai Beacon, 6 di tenggara, 6 di barat daya. Bala bantuan lewat titik Landing.
		DS2_Havenbrook = { EnemyOrder = havenbrookEnemies(), EnemyKinds = { Pirate = 1 } },
		-- 33: teras 5 (laksamana), halaman 5, jurang 2, aula & galeri 4, lantai 1 menara 4, lantai 2-6 menara 13.
		DS3_RedtideHold = { EnemyOrder = redtideEnemies(), EnemyKinds = { Pirate = 1 } },
		Final_Citadel = { EnemyKinds = { Skeleton = 1, Drowned = 1 } },
	} :: { [string]: IslandOverride },

	-- Tier tool menurut URUTAN pulau yang dikunjungi kru (keputusan user 2026-12-15), bukan layer.
	-- Tier 4 tidak pernah ditemukan: hanya dari upgrade (keputusan user 2026-12-22).
	ToolDrops = {
		StageEnds = { Early = 0.4, Middle = 0.8 }, -- batas tahap (fraksi jumlah pulau); sisanya = Late; Final Island = Final
		-- Bobot. Legendary (tier 3) hanya di Final Island; di pulau biasa dari quest Tipe 3 (keputusan user 2026-12-24).
		TierWeights = {
			Early = { [1] = 65, [2] = 25, [3] = 0 },
			Middle = { [1] = 15, [2] = 60, [3] = 0 },
			Late = { [1] = 0, [2] = 100, [3] = 0 },
			Final = { [1] = 0, [2] = 45, [3] = 55 },
		},
		BaseTierBonus = 3, -- pengali bobot tool yang tier dasarnya sama dengan tier terundi
		ToolsPerSpot = 2, -- kru besar: titik tool yang habis dipakai lagi, tool-nya berjajar
		VisitDistance = 60, -- pulau dihitung dikunjungi sejauh ini dari tepinya (studs); tool-nya baru muncul saat itu
		CheckInterval = 0.5, -- detik
	},

	-- Jenis container untuk tiap titik (bobot).
	ContainerKinds = { Barrel = 4, Crate = 4, FruitTree = 2 } :: { [string]: number },
	CoveredContainerKinds = { Barrel = 1, Crate = 1 } :: { [string]: number }, -- titik di bawah atap: tanpa pohon
	-- Lantai buatan (nama balok Plan) yang juga tanpa pohon: pohon buah tidak tumbuh di papan dermaga & batu alun-alun.
	BuiltFloors = { Dock = true, Stage = true, Quay = true } :: { [string]: boolean },
	RoofCheckHeight = 40, -- atap dicari setinggi ini di atas titik (studs)

	-- Penggeser bobot supaya kesulitan terasa dinamis. Positif = condong ke jumlah banyak, negatif = sedikit,
	-- 0 = matikan. Nilai 1 membuat jumlah terbanyak +-2,7x lebih mungkin dibanding jumlah tersedikit.
	Bias = {
		PerLayer = 0.4, -- tiap layer setelah Layer 2
		Mode = { Easy = 0.4, Medium = 0, Hard = -0.4, Extreme = -0.8 } :: { [string]: number },
		Session = 1, -- pulau-pulau sebelumnya pelit -> pulau berikutnya condong banyak (dan sebaliknya)
		-- Musuh memakai arah sebaliknya dari Mode: mode sulit = lebih banyak musuh.
		Island = 0.8, -- container di pulau ini sedikit -> tool & X condong banyak (dan sebaliknya)
	},
}
