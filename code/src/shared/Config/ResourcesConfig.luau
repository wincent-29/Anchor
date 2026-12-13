--!strict
-- Resource, Bag, stok kapal, dan container pulau (vault Design/Systems_and_UX bagian 1).
-- Panel berisi banyak slot. BagStack / BarrelStack = isi maksimum 1 slot; barrel memakai slot kosong berikutnya bila
-- 1 stack penuh. Semua angka awal *(AI)*. Jumlah slot kapal: ShipsConfig.Stats.<Kapal>.StorageSlots (ikut Hull).
-- Jenis resource sengaja tidak dibocorkan UI sebelum pemain mendapatkannya.
-- Pengali Bag per Class ada di ClassesConfig.<Class>.BagCapacityMultiplier.

export type LootEntry = { Resource: string, Min: number, Max: number, Chance: number }
export type IslandInfo = { LootMultiplier: number, Containers: { [string]: number } }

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
	ShipStorageDistance = 12, -- jarak maksimum pemain ke barrel kapal (studs)
	-- Posisi barrel greybox relatif Part "Hull" (dipakai bila model kapal belum punya Part "StorageBarrel").
	ShipBarrelOffset = Vector3.new(3.5, 5.25, -10),

	Food = {
		HealAmount = 35, -- HP per 1 Food
		Cooldown = 1.2, -- detik
		NaturalRegen = false, -- true = HP pulih sendiri seperti bawaan Roblox
	},

	Container = {
		HoldDuration = 0.35,
		ActivationDistance = 9,
		PanelDistance = 14, -- panel tertutup & transfer ditolak di luar jarak ini (studs)
		Slots = 12,
		RespawnSeconds = 180, -- container kosong terisi lagi setelah ini
		EdgeMargin = 8, -- jarak minimum dari tepi pulau (studs)
		Spacing = 9, -- jarak minimum antar benda di pulau (studs)
	},

	-- Isi tiap jenis container (dikali LootMultiplier tipe pulau).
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
	} :: { [string]: { LootEntry } },

	-- Jumlah container per tipe pulau (Aturan Kumulatif: makin tinggi tipenya makin banyak).
	Islands = {
		Type1 = { LootMultiplier = 1, Containers = { Barrel = 3, Crate = 2, FruitTree = 2 } },
		Type2 = { LootMultiplier = 1.25, Containers = { Barrel = 4, Crate = 4, FruitTree = 3 } },
		Type3 = { LootMultiplier = 1.5, Containers = { Barrel = 6, Crate = 6, FruitTree = 4 } },
		Final = { LootMultiplier = 2, Containers = { Barrel = 8, Crate = 8, FruitTree = 4 } },
	} :: { [string]: IslandInfo },
}
