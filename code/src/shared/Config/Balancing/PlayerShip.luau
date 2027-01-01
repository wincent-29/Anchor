--!strict
-- KAPAL PEMAIN: HP, kecepatan, meriam, kebocoran, tabrakan, dan kandas.

return {
	-- ===== Layar =====
	-- Ditambahkan ke angka kapalnya. Kapal ber-side sail mendapat stat layar x (1 + SideSailBonus) (keputusan user
	-- 2026-12-31). Angka layar *(AI)*: dipisah dari kecepatan kapal awal, totalnya tetap 60 & 10.
	Sails = {
		StarterSail = { MaxSpeed = 12, Acceleration = 2 },
	},
	SideSailBonus = 0.5,

	-- ===== Kapal =====
	-- MaxSpeed & Acceleration = tanpa layar.
	StarterShip = {
		-- Sengaja lebih besar dari total HP bagian hull (6 x 150 = 900). Sisanya menampung kerusakan dari air
		-- yang masuk lewat lubang (keputusan user 2026-12-13).
		MaxHealth = 1200,
		SectionHealth = 150,
		StorageSlots = 24,
		MaxSpeed = 48,
		Acceleration = 8,
		Deceleration = 14,
		TurnSpeed = 0.7,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.9,
	},
	-- Lebih besar & tahan lama, lebih berat berbelok *(AI)*. 8 bagian x 150 = 1200.
	Wavebreaker = {
		MaxHealth = 1600,
		SectionHealth = 150,
		StorageSlots = 36,
		MaxSpeed = 44, -- + side sail 18 = 62
		Acceleration = 6, -- + side sail 3 = 9
		Deceleration = 13,
		TurnSpeed = 0.58,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.75,
	},
	-- Berdek bawah, 6 meriam *(AI)*. 8 bagian x 180 = 1440.
	Tradewind = {
		MaxHealth = 2000,
		SectionHealth = 180,
		StorageSlots = 48,
		MaxSpeed = 43, -- + side sail 18 = 61
		Acceleration = 5.5,
		Deceleration = 12,
		TurnSpeed = 0.52,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.65,
	},
	-- Dek bawah, kabin, back sail *(AI)*. 10 bagian x 190 = 1900.
	Sovereign = {
		MaxHealth = 2600,
		SectionHealth = 190,
		StorageSlots = 64,
		MaxSpeed = 41, -- + side sail 18 = 59
		Acceleration = 5,
		Deceleration = 11,
		TurnSpeed = 0.46,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.55,
	},
	-- Kapal ke-5 (nama menyusul): 3 tiang, geladak depan naik, 8 meriam *(AI)*. 12 bagian x 200 = 2400.
	Ship5 = {
		MaxHealth = 3200,
		SectionHealth = 200,
		StorageSlots = 80,
		MaxSpeed = 39, -- + side sail 18 = 57
		Acceleration = 4.6,
		Deceleration = 10,
		TurnSpeed = 0.41,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.48,
	},
	-- Kapal ke-6 (nama menyusul): buritan dua undakan, 10 meriam *(AI)*. 14 bagian x 210 = 2940.
	Ship6 = {
		MaxHealth = 3800,
		SectionHealth = 210,
		StorageSlots = 96,
		MaxSpeed = 37, -- + side sail 18 = 55
		Acceleration = 4.2,
		Deceleration = 9.5,
		TurnSpeed = 0.37,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.43,
	},
	-- Terbesar (kapal ke-7, nama menyusul): 4 tiang, kabin depan, balkon, 12 meriam *(AI)*. 16 bagian x 220 = 3520.
	Ship7 = {
		MaxHealth = 4600,
		SectionHealth = 220,
		StorageSlots = 112,
		MaxSpeed = 35, -- + side sail 18 = 53
		Acceleration = 3.8,
		Deceleration = 9,
		TurnSpeed = 0.33,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.38,
	},

	-- ===== Meriam =====
	Cannon = {
		Damage = 60, -- ke kapal musuh, sebelum dikali zona timing bar
		LandDamage = 20, -- ke musuh darat, sebelum dikali zona timing bar
		AmmoPerShot = 1, -- Cannonball dari Backpack
		ReloadTime = 3, -- dtk
		MinRange = 40,
		MaxRange = 240, -- studs
		ConeDegrees = 40, -- batas bidik ke kiri & kanan laras
		-- Timing bar (penanda bolak-balik 0..1). Lebar zona dalam fraksi bar; makin lebar makin mudah.
		Timing = {
			Period = 1.8, -- dtk untuk satu kali bolak-balik
			PerfectWidth = 0.14,
			NormalWidth = 0.62, -- termasuk zona Sempurna; di luarnya = meleset
		},
		-- Pengali damage tiap zona timing bar.
		Zones = {
			NormalMin = 0.5,
			NormalMax = 1.0,
			PerfectMin = 1.1,
			PerfectMax = 1.3,
		},
		MissScatter = { Min = 22, Max = 36 }, -- tembakan meleset jatuh sejauh ini di samping bidikan (studs)
	},

	-- ===== Lubang & pemulihan =====
	-- Damage per detik = total tingkat semua lubang x angka ini. Contoh: lubang tingkat 2 + tingkat 3 = 5 x 0.4 = 2.
	LeakPerLevel = 0.4,
	Repair = {
		WoodPerLevel = 1, -- 1 Wood menurunkan lubang 1 tingkat (keputusan user: biaya = tingkat lubang)
		HoldDuration = 1.2, -- dtk
	},
	-- HP kapal pulih perlahan SETELAH semua lubang tertutup (keputusan user 2026-12-13).
	Recovery = {
		Delay = 4, -- dtk sejak kerusakan terakhir
		HealthPerSecond = 6,
	},

	-- ===== Tabrakan antar kapal =====
	Collision = {
		MinImpactSpeed = 8, -- di bawah kecepatan ini: hanya senggolan/pantul, tanpa damage & tanpa lubang
		MaxImpactSpeed = 95, -- batas atas kecepatan yang dihitung (tabrakan adu banteng dua kapal cepat)
		DamagePerSpeed = 2.6, -- dasar damage per stud/dtk di atas MinImpactSpeed
		SpeedExponent = 1.15, -- kurva keparahan (>1 = tabrakan kencang jauh lebih parah)
		BroadsideMultiplier = 1.25, -- pengali damage bila lambung samping yang kena hantam (T-bone)
		BowMultiplier = 0.85, -- pengali damage bila menghantam dengan ujung haluan (lebih kokoh)
		MassDamageRatioMin = 0.6, -- batas bawah pengali rasio berat kapal
		MassDamageRatioMax = 1.5, -- batas atas pengali rasio berat kapal
		PairCooldown = 0.75, -- jeda minimal (dtk) antar kerusakan berulang pada pasangan kapal yang sama
	},

	-- ===== Kandas =====
	GroundedDamagePerSecond = 15, -- damage hull bila tetap Sailing (TargetSpeed > 0) padahal kandas

	-- ===== Autopilot =====
	CrewSpeedRatio = 1, -- fraksi MaxSpeed bila kru AI memegang kemudi
	SoloSpeedRatio = 0.8, -- tanpa kru AI: kemudi diikat, kapal lebih pelan
}
