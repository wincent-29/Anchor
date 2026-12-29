--!strict
-- Isi tiap pulau, termasuk musuh darat (letak titiknya: IslandLayoutsConfig). Angka per tipe pulau, cara membacanya, peluang
-- tier, & penggeser bobot: Balancing/LootAndEconomy. Di sini hanya kekhususan tiap pulau.
-- Alur: jumlah container, tool, dan X diundi berbobot -> dibagi acak ke titik spawn milik prefab pulau itu.
-- Ini angka untuk 1 pemain; tambahan menurut ukuran kru: Balancing/Modes.CrewScaling.
-- Jumlah yang melebihi titik tersedia dipotong (ada peringatan di Output).

local LootAndEconomy = require(script.Parent.Balancing.LootAndEconomy)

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

return {
	-- Aturan Kumulatif: makin tinggi tipenya, makin banyak isinya.
	Types = LootAndEconomy.Islands :: { [string]: IslandContent },

	-- Faksi tiap pulau: satu pulau = satu faksi (vault Content_Lists/World_and_Enemies 2 & 4.1). Bobot = jumlah tiap
	-- spesies di vault. JUMLAH musuh baru dipakai pulau yang layout-nya sudah dibuat; sisanya masih angka tipenya.
	Islands = {
		-- Pulau ber-quest: jumlah, jenis, & letak musuh ada di Config/IslandQuests (EnemyKinds hanya cadangan).
		T1_Palms = { EnemyKinds = { Pirate = 1 } },
		T1_MossyHollow = { EnemyKinds = { Skeleton = 1 } },
		T1_OldCampsite = { EnemyKinds = { Pirate = 1 } },
		T1_VerdantGorge = { EnemyKinds = { Drowned = 1 } },
		T1_MistyPines = { EnemyKinds = { Pirate = 1 } },
		T1_AmberMeadow = { EnemyKinds = { Drowned = 1 } },
		T2_ShipbreakerYard = { EnemyKinds = { Skeleton = 1 } },
		T2_Outpost = { EnemyKinds = { Pirate = 1 } },
		T2_Lighthouse = { EnemyKinds = { Skeleton = 1 } },
		T2_Harbor = { EnemyKinds = { Drowned = 1 } },
		T2_SailorsRest = { EnemyKinds = { Skeleton = 1 } },
		T2_SmugglersDen = { EnemyKinds = { Pirate = 1 } },
		T3_TimberfallChute = { EnemyKinds = { Pirate = 1 } },
		T3_FloodgateValley = { EnemyKinds = { Drowned = 1 } },
		T3_PinewatchFort = { EnemyKinds = { Skeleton = 1 } },
		-- Versi lama & contoh, hanya di showcase.
		T2_ShipbreakerYard_Old = { EnemyKinds = { Skeleton = 1 } },
		T2_Lighthouse_Old = { EnemyKinds = { Skeleton = 8, Drowned = 6 } },
		T3_CorsairsHollow = { EnemyKinds = { Pirate = 1 } },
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
		StageEnds = LootAndEconomy.StageEnds,
		TierWeights = LootAndEconomy.TierWeights,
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

	Bias = LootAndEconomy.Bias,
}
