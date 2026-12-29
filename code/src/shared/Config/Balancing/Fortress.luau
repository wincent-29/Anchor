--!strict
-- FORTRESS: HP tembok & gerbang, kerusakan awal, biaya tambal, serta harga & efek bangunan.

return {
	-- ===== Tembok =====
	SectionHealth = 375, -- HP tiap bagian sebelum Workshop; HP Fortress = jumlah semua bagian
	-- Tingkat retakan tiap bagian saat sesi mulai (0 = utuh, 5 = hancur).
	StartLevels = {
		FrontWall = 4,
		GateWall = 3,
		EastWall = 4,
		WestWall = 2,
		BackWall = 3,
		CornerWall = 4,
		Terrace = 2,
		Keep = 2,
	},
	WoodPerLevel = 1, -- biaya menambal satu tingkat retakan
	-- Aggressive Wave tidak bisa menurunkan HP di bawah bagian ini, jadi Fortress hanya bisa hancur di Final Siege.
	RaidHealthFloor = 0.2,

	-- ===== Gerbang =====
	Gates = {
		Health = 400, -- sebelum Workshop
		WoodPerLevel = 2,
		StartLevel = 5, -- kerusakan semua gerbang saat sesi mulai: 0 = utuh, DamageLevels = hancur
	},

	-- ===== Bangunan (satu baris per level) =====
	Cannon = {
		{ Cost = 60, Damage = 60, LandDamage = 20, Reload = 3, Range = 300 },
		{ Cost = 120, Damage = 80, LandDamage = 26, Reload = 2.6, Range = 320 },
		{ Cost = 240, Damage = 105, LandDamage = 34, Reload = 2.2, Range = 340 },
	},
	-- Menambah damage senjata kru (pemain, kru AI, & guard; bukan meriam).
	Barracks = {
		{ Cost = 80, DamagePercent = 10 },
		{ Cost = 160, DamagePercent = 20 },
		{ Cost = 320, DamagePercent = 30 },
	},
	-- Menambah HP maksimum setiap bagian Fortress.
	Workshop = {
		{ Cost = 80, HealthPercent = 20 },
		{ Cost = 160, HealthPercent = 45 },
		{ Cost = 320, HealthPercent = 80 },
	},
}
