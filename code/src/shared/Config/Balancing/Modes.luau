--!strict
-- MODE PERMAINAN & UKURAN KRU.
-- Angka per mode yang lain ada di dekat sistemnya: jumlah penyerang (Balancing/EnemyTactics.Modes), wave (Balancing/Waves),
-- dan banyaknya isi pulau (Balancing/LootAndEconomy.Bias).

return {
	-- GlobalTimerMinutes: lama sesi sampai Final Siege dimulai sendiri *(AI)*. Belum dibaca kode; dipakai saat Final Siege dibuat.
	-- IslandQuota: jumlah pulau [I] per layer (indeks = nomor layer; layer 1 selalu Fortress = 0). Disetujui user (2026-12-18).
	--   Sisa sel di cincin itu menjadi lautan kosong [~]. Final Island ikut dihitung di layer terluar.
	Modes = {
		Easy = { LayerCount = 3, IslandQuota = { 0, 3, 6 }, GlobalTimerMinutes = 35 },
		Medium = { LayerCount = 3, IslandQuota = { 0, 4, 8 }, GlobalTimerMinutes = 45 },
		Hard = { LayerCount = 4, IslandQuota = { 0, 4, 7, 10 }, GlobalTimerMinutes = 60, UnlocksLateGameOnWin = true },
		Extreme = { LayerCount = 4, IslandQuota = { 0, 4, 8, 11 }, GlobalTimerMinutes = 70, RequiresLateGame = true },
	},

	-- Multiplayer Scaling. Kru 1 orang = angka dasar di berkas Balancing lain. Rumus: Server/CrewScaling. Angka awal *(AI)*.
	-- Kebutuhan Cannonball & Wood di kekuatan Aggressive Wave otomatis naik sebesar Resources, supaya loot tambahan
	-- tidak menghukum kru besar.
	CrewScaling = {
		-- Tambahan untuk SETIAP pemain setelah yang pertama (linear). 0.25 = +25% per pemain, jadi 4 pemain = +75%.
		PerExtraPlayer = {
			Tools = 0.5, -- jumlah tool rata-rata per pulau (keputusan user 2026-12-22)
			TreasureTier = 0.2, -- peluang peti naik 1 tier; lewat dari 1 = pasti naik 1, sisanya peluang naik lagi
			Resources = 0.08, -- isi container, jatuhan musuh, dan puing kapal

			-- Musuh sengaja naik tipis (keputusan user: perubahan minimal). Kapal Aggressive Wave tidak ikut: punya CrewFactor.
			EnemyCount = 0.05, -- jumlah musuh darat per pulau & kapal Roaming per layer
			EnemyHealth = 0.05, -- HP musuh, dikunci saat dibuat
		},
	},

	MaxDDAAdjustment = 0.10, -- maksimal buff/nerf Dynamic Difficulty (10%); belum dibaca kode
}
