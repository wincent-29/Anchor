--!strict
-- Mode permainan.
-- GlobalTimerMinutes: lama sesi sampai Final Siege dimulai sendiri *(AI)*. Belum dibaca kode; dipakai saat Final Siege dibuat.
-- IslandQuota: jumlah pulau [I] per layer (indeks = nomor layer; layer 1 selalu Fortress = 0).
--   Sisa sel di cincin itu menjadi lautan kosong [~]. Final Island ikut dihitung di layer terluar.
--   Kuota disetujui user (2026-12-18).

return {
	Order = { "Easy", "Medium", "Hard", "Extreme" },
	Modes = {
		Easy = { LayerCount = 3, IslandQuota = { 0, 3, 6 }, GlobalTimerMinutes = 35 },
		Medium = { LayerCount = 3, IslandQuota = { 0, 4, 8 }, GlobalTimerMinutes = 45 },
		Hard = { LayerCount = 4, IslandQuota = { 0, 4, 7, 10 }, GlobalTimerMinutes = 60, UnlocksLateGameOnWin = true },
		Extreme = { LayerCount = 4, IslandQuota = { 0, 4, 8, 11 }, GlobalTimerMinutes = 70, RequiresLateGame = true },
	},
}
