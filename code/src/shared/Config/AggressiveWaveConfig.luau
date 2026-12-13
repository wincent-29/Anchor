--!strict
-- Aggressive Wave (vault Design/Entities_and_AI bagian 2.1). Tidak acak & tidak berdasarkan waktu: dipicu oleh skor
-- peluang kru pulang ke Fortress, lalu kekuatannya dihitung dari kemampuan tempur kru & Game Mode.
-- Semua angka awal *(AI)*.

export type ModeStrength = {
	Baseline: { [number]: number }, -- kekuatan dasar per layer (layer tanpa angka memakai layer di bawahnya)
	SupplyInfluence: number, -- 0..1 seberapa besar persediaan kru mengubah kekuatan (Hard & Extreme kecil)
	Min: number,
	Max: number,
}

return {
	UpdateInterval = 0.5, -- dtk antar hitungan skor

	-- ===== 1. Skor peluang pulang (0..100) =====
	Score = {
		Omen = 45, -- pertanda samar
		Trigger = 65, -- wave datang. Harus > 60 supaya alasan pulang saja (tanpa gerak) tidak cukup

		-- Alasan pulang (total 60) + gerak kapal (total 40).
		Weights = {
			Treasure = 30,
			Damage = 12,
			Shortage = 10,
			Storage = 8,
			Heading = 25,
			Approach = 15,
		},
		TreasureFull = 500, -- Gold harta yang dibawa untuk nilai penuh
		DamageFull = 0.6, -- bagian HP kapal yang hilang untuk nilai penuh
		-- Persediaan (kapal + semua Backpack) yang dianggap cukup; di bawah ini = menipis.
		EnoughSupplies = { Wood = 10, Food = 5, Cannonball = 10 } :: { [string]: number },

		HeadingMinDot = 0.5, -- haluan mulai dihitung "ke arah Fortress" (0.5 = 60 derajat)
		HeadingFullDot = 0.95, -- nilai penuh (±18 derajat)
		HeadingMinSpeed = 4, -- kapal lebih pelan dari ini dianggap tidak berlayar (studs/dtk)
		ApproachFullRatio = 0.5, -- laju mendekat (fraksi MaxSpeed) untuk nilai penuh
		SmoothSeconds = 1.5, -- perata gerak supaya kapal yang berputar-putar tidak salah dibaca
	},

	MinLayer = 2, -- kapal harus di layer ini atau lebih luar saat wave dipicu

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
	RetryDelay = 5, -- dtk sebelum mencoba lagi bila tidak ada laut kosong untuk memunculkan kapal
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

	-- ===== 4. Cooldown =====
	-- Dimulai setelah wave selesai. Berakhir setelah CooldownSeconds ATAU kapal berhenti di Fortress.
	CooldownSeconds = 300,
	Dock = { Distance = 170, MaxSpeed = 1 }, -- "berhenti di Fortress": sedekat ini dari pusat & sepelan ini
}
