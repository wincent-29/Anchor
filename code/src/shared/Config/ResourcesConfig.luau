--!strict
-- Resource, Bag, stok kapal, dan container pulau (vault Design/Systems_and_UX bagian 1).
-- Panel berisi banyak slot. BagStack / BarrelStack = isi maksimum 1 slot; barrel memakai slot kosong berikutnya bila
-- 1 stack penuh. Semua angka awal *(AI)*. Jumlah slot kapal: ShipsConfig.Stats.<Kapal>.StorageSlots (ikut Hull).
-- Jenis resource sengaja tidak dibocorkan UI sebelum pemain mendapatkannya.
-- Pengali Bag per Class ada di ClassesConfig.<Class>.BagCapacityMultiplier.

export type LootEntry = { Resource: string, Min: number, Max: number, Chance: number }

return {
	Order = { "Wood", "Food", "Cannonball", "Bullet" },

	Items = {
		Wood = { DisplayName = "Wood", BagStack = 10, BarrelStack = 50, Color = Color3.fromRGB(176, 122, 72) },
		Food = { DisplayName = "Food", BagStack = 5, BarrelStack = 30, Color = Color3.fromRGB(236, 178, 62) },
		Cannonball = {
			DisplayName = "Cannonball",
			BagStack = 10,
			BarrelStack = 50,
			Color = Color3.fromRGB(185, 198, 215),
		},
		Bullet = { DisplayName = "Bullet", BagStack = 24, BarrelStack = 100, Color = Color3.fromRGB(205, 160, 90) },
	},

	Bag = {
		Slots = 20,
		MaxStacks = 1, -- tumpukan per resource di Bag (batas bawaan pemain)
		GiveDistance = 12, -- jarak maksimum memberi item ke teman kru (studs)
	},

	-- Isi stok kapal saat sesi baru dimulai. Stok menjadi 0 bila kapal tenggelam.
	ShipStartingStock = { Wood = 10, Food = 5 },
	ShipStorageDistance = 12, -- panel barrel kapal & Fort tertutup di luar jarak ini (studs)
	StoragePromptDistance = 6, -- jarak tombol membukanya
	-- Posisi barrel greybox relatif Part "Hull" (dipakai bila model kapal belum punya Part "StorageBarrel").
	ShipBarrelOffset = Vector3.new(3.5, 5.25, -10),

	Food = {
		HealAmount = 35, -- HP per 1 Food
		Cooldown = 1.2, -- detik
		NaturalRegen = false, -- true = HP pulih sendiri seperti bawaan Roblox
	},

	Container = {
		HoldDuration = 0.35,
		ActivationDistance = 6,
		PanelDistance = 14, -- panel tertutup & transfer ditolak di luar jarak ini (studs)
		Slots = 12,
		RespawnSeconds = 180, -- container kosong terisi lagi setelah ini
		DropLifetime = 150, -- isi yang dijatuhkan musuh menghilang setelah ini
	},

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
	} :: { [string]: { LootEntry } },
}
