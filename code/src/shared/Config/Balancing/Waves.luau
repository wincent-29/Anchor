--!strict
-- AGGRESSIVE WAVE: kapan datang dan seberapa kuat. HP & damage kapalnya: Balancing/EnemyShips.

return {
	-- ===== 1. Kapan wave datang (keputusan user 2026-12-19) =====
	Trigger = {
		-- Menit tanpa wave sama sekali: sejak awal sesi, dan lagi setiap wave selesai.
		SafeMinutes = { Easy = 7, Medium = 7, Hard = 5, Extreme = 5 } :: { [string]: number },
		-- Setelah itu diundi tiap sekian detik. Undian ditahan selama ada pemain yang jauh dari kapal (ProximityRadius)
		-- atau kapal berada di bawah MinLayer.
		RollSeconds = 12,
		BaseChance = 0.10, -- peluang undian pertama
		ChancePerMiss = 0.05, -- tambahan setiap undian gagal
		ChancePerBeacon = 0.07, -- tambahan setiap Beacon dinyalakan setelah waktu aman habis
	},
	MinLayer = 2, -- kapal harus di layer ini atau lebih luar supaya undian berjalan (Layer 1 = Fortress)
	ProximityRadius = 80, -- studs dari kapal (default sementara)

	-- ===== 2. Kekuatan (satuan: 1 = satu Raider Sloop) =====
	Strength = {
		CannonballsPerShip = 9, -- termasuk tembakan yang meleset
		HealthPerShip = 300, -- HP kapal yang habis untuk mengalahkan satu kapal
		HealthPerWood = 30, -- 1 Wood = 1 tingkat lubang
		CrewFactor = { 0.6, 0.8, 1, 1.2 }, -- menurut jumlah pemain; lebih banyak memakai angka terakhir
		FairRatio = 0.7, -- wave yang adil = bagian ini dari kemampuan kru
		HealthScale = { Min = 0.6, Max = 1.4 }, -- sisa pembulatan jumlah kapal mengubah HP tiap kapal
		Modes = {
			Easy = { Baseline = { 1, 1, 2 }, SupplyInfluence = 0.8, Min = 1, Max = 3 },
			Medium = { Baseline = { 1.5, 1.5, 2.5 }, SupplyInfluence = 0.6, Min = 1, Max = 4 },
			Hard = { Baseline = { 2, 2, 3, 4 }, SupplyInfluence = 0.2, Min = 2, Max = 5 },
			Extreme = { Baseline = { 2.5, 2.5, 3.5, 5 }, SupplyInfluence = 0.1, Min = 2, Max = 6 },
		} :: { [string]: ModeStrength },
	},

	WarningSeconds = 4, -- jeda antara peringatan dan munculnya kapal
	RetryDelay = 5, -- dtk sebelum diundi lagi bila tidak ada laut kosong untuk memunculkan kapal
	-- Kapal pemain masuk Layer 1: sebagian kapal wave berbalik menembaki Fortress (hukuman kabur).
	FortressShare = 0.5, -- dibulatkan ke atas, jadi 1 kapal pun menyerang Fortress
	MaxSeconds = 300, -- wave mundur sendiri setelah ini supaya tidak mengepung selamanya
}
