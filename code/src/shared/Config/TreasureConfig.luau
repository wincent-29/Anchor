--!strict
-- Treasure Map & tanda X (vault Design/Map_and_Exploration bagian 5). Angka awal *(AI)*.
-- Setiap pulau menyembunyikan 1 item peta di salah satu titik spawn tool; setelah diambil, semua X pulau itu muncul
-- untuk seluruh kru. Jumlah X: IslandContentConfig. Letak titik: IslandLayoutsConfig.

local LootAndEconomy = require(script.Parent.Balancing.LootAndEconomy)

export type TreasureInfo = { DisplayName: string, Gold: number }

return {
	MapItem = {
		HoldDuration = 0.5,
		ActivationDistance = 5,
	},

	Dig = {
		Required = LootAndEconomy.DigRequired,
		Distance = 9, -- jarak maksimum pemain ke X (studs)
	},

	-- Treasure = benda fisik dengan nilai Gold TETAP (keputusan user 2026-12-13). Dijual di Merchant Fortress.
	Treasures = {
		OldChest = { DisplayName = "Old Chest", Gold = LootAndEconomy.TreasureGold.OldChest },
		SailorChest = { DisplayName = "Sailor's Chest", Gold = LootAndEconomy.TreasureGold.SailorChest },
		CaptainChest = { DisplayName = "Captain's Chest", Gold = LootAndEconomy.TreasureGold.CaptainChest },
		RoyalChest = { DisplayName = "Royal Chest", Gold = LootAndEconomy.TreasureGold.RoyalChest },
		LegendaryChest = { DisplayName = "Legendary Chest", Gold = LootAndEconomy.TreasureGold.LegendaryChest }, -- hanya dari kenaikan tier (kru 2+)
	} :: { [string]: TreasureInfo },

	-- Urutan tier, rendah ke tinggi. Kru yang lebih besar berpeluang mendapat tier di atasnya (Balancing/Modes.CrewScaling).
	Order = { "OldChest", "SailorChest", "CaptainChest", "RoyalChest", "LegendaryChest" },

	ByIsland = LootAndEconomy.TreasureByIsland :: { [string]: string },

	Carry = {
		HoldDuration = 0.25,
		ActivationDistance = 5.5,
		SpeedMultiplier = LootAndEconomy.TreasureCarrySpeed,
		HoldOffset = CFrame.new(0, -0.9, -2.2), -- posisi peti relatif badan pemain
		PlaceForward = 3.5, -- jarak peletakan di depan pemain (studs)
		PlaceDrop = 9, -- jarak maksimum mencari pijakan di bawah pemain (studs)
	},
}
