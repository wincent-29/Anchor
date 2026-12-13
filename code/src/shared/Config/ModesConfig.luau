--!strict
-- Mode permainan. Global Timer per mode masih menunggu keputusan (vault/Logs/Inbox.md #2).
-- IslandQuota: jumlah pulau [I] per layer (indeks = nomor layer; layer 1 selalu Fortress = 0).
--   Sisa sel di cincin itu menjadi lautan kosong [~]. Final Island ikut dihitung di layer terluar.
--   Angka awal *(AI)* sampai user memutuskan kuota final.

return {
	Order = { "Easy", "Medium", "Hard", "Extreme" },
	Modes = {
		Easy = { LayerCount = 3, IslandQuota = { 0, 3, 6 } },
		Medium = { LayerCount = 3, IslandQuota = { 0, 4, 7 } },
		Hard = { LayerCount = 4, IslandQuota = { 0, 4, 7, 10 }, UnlocksLateGameOnWin = true },
		Extreme = { LayerCount = 4, IslandQuota = { 0, 4, 8, 11 }, RequiresLateGame = true },
	},
}
