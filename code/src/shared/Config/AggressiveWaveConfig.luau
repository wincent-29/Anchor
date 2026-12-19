--!strict
-- Aggressive Wave (vault Design/Entities_and_AI bagian 2.1). Waktu aman dulu, lalu diundi berkala sampai wave datang;
-- kekuatannya dihitung dari kemampuan tempur kru & Game Mode. Angka Trigger dari user, sisanya *(AI)*.

export type ModeStrength = {
	Baseline: { [number]: number }, -- kekuatan dasar per layer (layer tanpa angka memakai layer di bawahnya)
	SupplyInfluence: number, -- 0..1 seberapa besar persediaan kru mengubah kekuatan (Hard & Extreme kecil)
	Min: number,
	Max: number,
}

return {
	UpdateInterval = 0.5, -- dtk antar pengecekan

	-- ===== 1. Kapan wave datang (keputusan user 2026-12-19) =====
	Trigger = {
		-- Menit tanpa wave sama sekali: sejak awal sesi, dan lagi setiap wave selesai.
		SafeMinutes = { Easy = 7, Medium = 7, Hard = 5, Extreme = 5 } :: { [string]: number },
		-- Setelah itu diundi tiap sekian detik. Undian ditahan selama ada pemain yang jauh dari kapal (jaraknya di
		-- BalancingConfig) atau kapal berada di bawah MinLayer.
		RollSeconds = 12,
		BaseChance = 0.10, -- peluang undian pertama
		ChancePerMiss = 0.05, -- tambahan setiap undian gagal
		ChancePerBeacon = 0.07, -- tambahan setiap Beacon dinyalakan setelah waktu aman habis
	},

	MinLayer = 2, -- kapal harus di layer ini atau lebih luar supaya undian berjalan (Layer 1 = Fortress)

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

	-- ===== 3. Serangan =====
	ShipId = "RaiderSloop", -- EnemiesConfig.Ships
	WarningSeconds = 4, -- jeda antara peringatan dan munculnya kapal
	RetryDelay = 5, -- dtk sebelum diundi lagi bila tidak ada laut kosong untuk memunculkan kapal
	Spawn = {
		Distances = { 240, 200, 280 } :: { number }, -- jarak dari kapal pemain (studs)
		-- Sudut dari arah Fortress: depan dulu, baru samping, lalu belakang.
		AnglesDegrees = { 0, 22, -22, 44, -44, 66, -66, 90, -90, 120, -120, 150, -150, 180 } :: { number },
		ShipSpacing = 50, -- jarak minimum antar kapal wave (studs)
	},
	-- Kapal pemain masuk Layer 1: sebagian kapal wave berbalik menembaki Fortress (hukuman kabur).
	FortressShare = 0.5, -- dibulatkan ke atas, jadi 1 kapal pun menyerang Fortress
	MaxSeconds = 300, -- wave mundur sendiri setelah ini supaya tidak mengepung selamanya
	RetreatSeconds = 12, -- kapal yang mundur berlayar menjauh selama ini lalu hilang
}
