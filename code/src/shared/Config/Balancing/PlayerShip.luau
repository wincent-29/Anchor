--!strict
-- KAPAL PEMAIN: HP, kecepatan, meriam, kebocoran, tabrakan, dan kandas.

return {
	-- ===== Kapal =====
	StarterShip = {
		-- Sengaja lebih besar dari total HP bagian hull (6 x 150 = 900). Sisanya menampung kerusakan dari air
		-- yang masuk lewat lubang (keputusan user 2026-12-13).
		MaxHealth = 1200,
		SectionHealth = 150,
		StorageSlots = 24,
		MaxSpeed = 60,
		Acceleration = 10,
		Deceleration = 14,
		TurnSpeed = 0.7,
		MinTurnMultiplier = 0.5,
		TurnAcceleration = 0.9,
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
