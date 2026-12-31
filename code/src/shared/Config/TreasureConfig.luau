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
		PlaceForward = 5, -- jarak peletakan di depan pemain (studs); cukup jauh supaya tidak tertutup peti di tangan
		PlaceDrop = 9, -- jarak maksimum mencari pijakan di bawah pemain (studs)
		PlaceGap = 0.15, -- celah minimum antar peti (studs); peti tidak bisa ditumpuk
		-- Peti yang jatuh paksa di tempat terisi digeser: cincin demi cincin sampai ada yang kosong.
		FreeSearch = { Step = 2.5, Rings = 8, Directions = 12, MaxRise = 3 },
		-- Bayangan peti di titik jatuhnya nanti.
		Preview = {
			Free = Color3.fromRGB(80, 220, 100),
			Blocked = Color3.fromRGB(235, 60, 50),
			Transparency = 0.4,
			BoxTransparency = 0.7, -- kotak yang terlihat menembus badan
			HeldTransparency = 0.6, -- benda di tangan, hanya di layar pembawanya
			Scale = 1.03, -- sedikit lebih besar supaya tidak sebidang dengan peti yang terhalang
			FeetBelow = 3, -- tinggi bayangan di bawah badan saat tidak ada pijakan (studs)
		},
	},
}
