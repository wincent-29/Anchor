--!strict
-- Merchant (vault Design/Ship_and_Fortress bagian 5). Semua harga & stok awal *(AI)*.
-- * Barang baru     = 1 entri di Goods + GoodsOrder, lalu masukkan ke Stock merchant yang menjualnya.
-- * Merchant baru   = 1 entri di Merchants, lalu tentukan letaknya di Fortress / Islands.
-- * Stok milik bersama (semua pemain) dan terisi penuh lagi tiap ResetInterval detik.

local LootAndEconomy = require(script.Parent.Balancing.LootAndEconomy)
local Plan = require(script.Parent.Plans.FortressPlan)

-- Kind = cara barang diberikan ke pembeli (GRANTERS di MerchantService). "Resource": Item = nama resource.
export type Good = { DisplayName: string, Kind: string, Item: string, Price: number }
export type MerchantInfo = {
	DisplayName: string,
	BuysTreasure: boolean, -- true = kru bisa menjual Treasure di sini
	PriceMultiplier: number, -- pengali harga beli barang
	Stock: { [string]: number }, -- barang yang dijual & jumlah stok penuhnya
}
export type IslandMerchants = {
	Merchant: string,
	MinPerMap: number,
	MaxPerMap: number,
	Chance: { [string]: number },
}

return {
	ResetInterval = LootAndEconomy.MerchantResetInterval, -- dtk antar stok penuh lagi

	GoodsOrder = { "Wood", "Food", "Cannonball", "Bullet" }, -- urutan tampil di panel

	Goods = {
		Wood = { DisplayName = "Wood", Kind = "Resource", Item = "Wood", Price = LootAndEconomy.Prices.Wood },
		Food = { DisplayName = "Food", Kind = "Resource", Item = "Food", Price = LootAndEconomy.Prices.Food },
		Cannonball = {
			DisplayName = "Cannonball",
			Kind = "Resource",
			Item = "Cannonball",
			Price = LootAndEconomy.Prices.Cannonball,
		},
		Bullet = { DisplayName = "Bullet", Kind = "Resource", Item = "Bullet", Price = LootAndEconomy.Prices.Bullet },
	} :: { [string]: Good },

	Merchants = {
		Fortress = {
			DisplayName = "Merchant",
			BuysTreasure = true,
			PriceMultiplier = LootAndEconomy.Merchants.Fortress.PriceMultiplier,
			Stock = LootAndEconomy.Merchants.Fortress.Stock,
		},
		-- Merchant di pulau besar: stok lebih terbatas (keputusan user 2026-12-13).
		Island = {
			DisplayName = "Island Trader",
			BuysTreasure = false,
			PriceMultiplier = LootAndEconomy.Merchants.Island.PriceMultiplier,
			Stock = LootAndEconomy.Merchants.Island.Stock,
		},
	} :: { [string]: MerchantInfo },

	-- Merchant tetap di Fortress. Offset dari pusat permukaan Fort (studs); dermaga ada di arah -Z.
	Fortress = { Merchant = "Fortress", Offset = Plan.Places.Merchant.Position },

	-- Merchant acak di pulau. Chance = peluang per pulau menurut tipenya (tipe tanpa entri = tidak pernah).
	Islands = {
		Merchant = "Island",
		MinPerMap = 1, -- dipaksa muncul bila semua pulau gagal diundi (selama ada pulau yang memenuhi syarat)
		MaxPerMap = 2,
		Chance = { Type3 = 0.6 },
	} :: IslandMerchants,

	OpenDistance = 10, -- panel terbuka otomatis (studs)
	CloseDistance = 15, -- panel tertutup & transaksi ditolak di luar jarak ini (studs)
	DistanceTolerance = 4, -- toleransi latensi server di atas CloseDistance (studs)
	ShipSellDistance = 140, -- kapal harus sedekat ini ke merchant agar Treasure bisa dijual (studs)
	ShipCheckInterval = 0.5, -- detik antar pengecekan kapal untuk tampilan panel

	BuyAmounts = { 1, 5 }, -- tombol beli; dipotong otomatis sesuai stok, Gold, dan ruang Backpack
}
