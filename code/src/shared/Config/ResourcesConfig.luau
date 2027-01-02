--!strict
-- Resource, Bag, stok kapal, dan container pulau (vault Design/Systems_and_UX bagian 1).
-- Panel berisi banyak slot. BagStack / BarrelStack = isi maksimum 1 slot; barrel memakai slot kosong berikutnya bila
-- 1 stack penuh. Semua angka awal *(AI)*. Jumlah slot kapal: ShipsConfig.Stats.<Kapal>.StorageSlots (ikut Hull).
-- Jenis resource sengaja tidak dibocorkan UI sebelum pemain mendapatkannya.
-- Pengali Bag per Class ada di ClassesConfig.<Class>.BagCapacityMultiplier.

local LootAndEconomy = require(script.Parent.Balancing.LootAndEconomy)
local Player = require(script.Parent.Balancing.Player)

export type LootEntry = { Resource: string, Min: number, Max: number, Chance: number }

return {
	Order = { "Wood", "Food", "Cannonball", "Bullet" },

	Items = {
		Wood = {
			DisplayName = "Wood",
			BagStack = Player.BagStack.Wood,
			BarrelStack = 50,
			Color = Color3.fromRGB(176, 122, 72),
		},
		Food = {
			DisplayName = "Food",
			BagStack = Player.BagStack.Food,
			BarrelStack = 30,
			Color = Color3.fromRGB(236, 178, 62),
		},
		Cannonball = {
			DisplayName = "Cannonball",
			BagStack = Player.BagStack.Cannonball,
			BarrelStack = 50,
			Color = Color3.fromRGB(185, 198, 215),
		},
		Bullet = {
			DisplayName = "Bullet",
			BagStack = Player.BagStack.Bullet,
			BarrelStack = 100,
			Color = Color3.fromRGB(205, 160, 90),
		},
	},

	Bag = {
		Slots = Player.Bag.Slots,
		MaxStacks = Player.Bag.MaxStacks,
		GiveDistance = 12, -- jarak maksimum memberi item ke teman kru (studs)
	},

	ShipStartingStock = LootAndEconomy.ShipStartingStock,
	ShipStartingStockScale = LootAndEconomy.ShipStartingStockScale,
	ShipStorageDistance = 12, -- panel barrel kapal & Fort tertutup di luar jarak ini (studs)
	StoragePromptDistance = 6, -- jarak tombol membukanya
	-- Posisi barrel greybox relatif Part "Hull" (dipakai bila model kapal belum punya Part "StorageBarrel").
	ShipBarrelOffset = Vector3.new(3.5, 5.25, -10),

	Food = {
		HealAmount = Player.Food.HealAmount,
		Cooldown = Player.Food.Cooldown,
		NaturalRegen = Player.Food.NaturalRegen,
	},

	Container = {
		HoldDuration = 0.35,
		ActivationDistance = 6,
		PanelDistance = 14, -- panel tertutup & transfer ditolak di luar jarak ini (studs)
		Slots = 12,
		RespawnSeconds = LootAndEconomy.ContainerRespawnSeconds,
		DropLifetime = LootAndEconomy.DropLifetime,
	},

	Loot = LootAndEconomy.Loot :: { [string]: { LootEntry } },
}
