--!strict
-- QUEST PULAU: HP, damage, waktu, dan beratnya barang bawaan. Semua angka *(AI)*, belum dinilai user.
-- Jumlah, jenis, & letak musuh tiap pulau ada di Config/IslandQuests/<Pulau>.Groups; HP & damage-nya di Balancing/Enemies.

return {
	-- ===== Misi Tipe 2 =====
	-- Musuh yang keluar dari kabut (Broken Monolith & Flame Carrier).
	FogSpawner = {
		Interval = 6, -- jeda antar musuh, 1 pemain (detik)
		IntervalPerPlayer = 0.85, -- jeda dikali ini tiap pemain tambahan
		MinInterval = 2.5,
		AlivePerPlayer = 1,
	},
	MissingGem = {
		CarrySpeed = 0.7, -- pengali kecepatan jalan selama membawa Gem
	},
	BrokenMonolith = {
		ChargeSeconds = 90, -- lama bertahan sampai daya penuh (user: bertahan sampai penuh)
		Health = 300, -- HP monolith, 1 pemain
		StallLoss = 30, -- daya yang hilang saat HP-nya habis (dari 100)
		MaxAlive = 4, -- musuh kabut hidup bersamaan, 1 pemain
		PreyChance = 0.5, -- peluang musuh mengincar monolith, bukan pemain
	},
	FlameCarrier = {
		CarrySpeed = 0.75, -- pengali kecepatan jalan selama membawa lentera
		MaxAlive = 3, -- musuh kabut hidup bersamaan, 1 pemain
	},

	-- ===== Tipe 3 =====
	FloodgateValley = {
		CogbearerHealthScale = 2.5, -- 130 -> 325 HP sebelum pengali layer & kru
		CarrySpeed = 0.8, -- pengali kecepatan jalan
	},
	TimberfallChute = {
		ReinforceAt = 0.5, -- bala bantuan datang saat HP kapten sebagian ini
		LogDamage = 120, -- musuh yang tersapu kayu
		TowerDamage = 80, -- musuh di bawah menara yang runtuh
	},
	PinewatchFort = {
		Countdown = 150, -- detik sampai kapal datang
		ShortCountdown = 10, -- ketiga baterai sudah direbut: sisa waktunya dipotong jadi segini
		-- Meriam menara yang menembaki kapal saat datang.
		TowerShot = {
			Damage = 22, -- HP kapal awal 1200
			Shots = 2,
			Reload = 6,
			WarnSeconds = 1.2,
			Spread = 13,
			Range = 450,
			MinRange = 190,
		},
		-- Meriam rebutan yang dipakai pemain.
		Gun = { Damage = 70, LandDamage = 20, Reload = 3, Range = 310 },
		Jam = {
			MaxPerBattery = 2, -- selalu ada satu meriam yang jalan
			SafeSeconds = 14, -- kebal sesudah diperbaiki
			Hold = 1.5,
		},
		-- Dua Man o' War.
		Fleet = {
			Ships = 2,
			TogetherFrom = 4, -- kru sebanyak ini: kapal kedua tidak menunggu yang pertama tenggelam
			SecondDelay = 20, -- jarak datangnya kapal kedua untuk kru ramai (detik)
			NextDelay = 6, -- jeda sesudah kapal pertama tenggelam (detik)
			Health = 1500, -- 1 pemain; dikali jumlah kru (CrewScaling)
			Guns = { Range = 330, ArcDegrees = 62, Reload = 8, ShotInterval = 0.45, Shots = 4 },
			Spread = 14, -- ke baterai
			ShipSpread = 17, -- ke kapal kru
			ShipDamage = 24, -- per peluru, ke kapal kru
			ShipShare = 0.6, -- bagian tembakan ke kapal kru bila keduanya bisa ditembak
			ImpactDamage = 9, -- ke pemain di dekat peluru jatuh
			ImpactRadius = 7,
		},
	},
}
