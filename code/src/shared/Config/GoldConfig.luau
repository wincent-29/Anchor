--!strict
-- Gold per sesi, terpisah per pemain (vault Design/Ship_and_Fortress bagian 5). Angka awal *(AI)*.

local LootAndEconomy = require(script.Parent.Balancing.LootAndEconomy)

return {
	StartingAmount = LootAndEconomy.StartingGold,
	GiveAmounts = { 10, 50, 100 }, -- pilihan tombol saat mengirim Gold ke teman kru
}
