--!strict
-- Treasure Map & tanda X (vault Design/Map_and_Exploration bagian 5). Angka awal *(AI)*.
-- Setiap pulau menyembunyikan 1 item peta di salah satu titik spawn tool; setelah diambil, semua X pulau itu muncul
-- untuk seluruh kru. Jumlah X: IslandContentConfig. Letak titik: IslandLayoutsConfig.

export type TreasureInfo = { DisplayName: string, Gold: number }

return {
	MapItem = {
		HoldDuration = 0.5,
		ActivationDistance = 5,
	},

	Dig = {
		Required = 5, -- total kemajuan galian (Shovel Tier 1 = 1 per galian)
		Distance = 9, -- jarak maksimum pemain ke X (studs)
	},

	-- Treasure = benda fisik dengan nilai Gold TETAP (keputusan user 2026-12-13). Dijual di Merchant Fortress.
	Treasures = {
		OldChest = { DisplayName = "Old Chest", Gold = 100 },
		SailorChest = { DisplayName = "Sailor's Chest", Gold = 200 },
		CaptainChest = { DisplayName = "Captain's Chest", Gold = 350 },
		RoyalChest = { DisplayName = "Royal Chest", Gold = 700 },
		LegendaryChest = { DisplayName = "Legendary Chest", Gold = 1200 }, -- hanya dari kenaikan tier (kru 2+)
	} :: { [string]: TreasureInfo },

	-- Urutan tier, rendah ke tinggi. Kru yang lebih besar berpeluang mendapat tier di atasnya (CrewScalingConfig).
	Order = { "OldChest", "SailorChest", "CaptainChest", "RoyalChest", "LegendaryChest" },

	-- Treasure dasar yang terkubur di X per tipe pulau (kru 1 orang).
	ByIsland = {
		Type1 = "OldChest",
		Type2 = "SailorChest",
		Type3 = "CaptainChest",
		Final = "RoyalChest",
	} :: { [string]: string },

	Carry = {
		HoldDuration = 0.25,
		ActivationDistance = 5.5,
		SpeedMultiplier = 0.7, -- kecepatan jalan selama membawa
		HoldOffset = CFrame.new(0, -0.9, -2.2), -- posisi peti relatif badan pemain
		PlaceForward = 3.5, -- jarak peletakan di depan pemain (studs)
		PlaceDrop = 9, -- jarak maksimum mencari pijakan di bawah pemain (studs)
	},
}
