--!strict
-- Lubang, kebocoran, dan perbaikan kapal (vault Design/Ship_and_Fortress bagian 2). Angka awal *(AI)*.
-- Jumlah, letak, dan HP bagian hull mengikuti kapalnya: ShipsConfig.Stats.<Kapal> (Sections, SectionHealth).

return {
	HoleLevels = 5, -- tingkat lubang = HP bagian yang hilang dibagi rata menjadi sekian tingkat

	-- Damage per detik = total tingkat semua lubang x angka ini. Contoh: lubang tingkat 2 + tingkat 3 = 5 x 0.4 = 2.
	LeakPerLevel = 0.4,
	TickInterval = 0.5, -- dtk antar hitungan bocor & pemulihan

	Repair = {
		WoodPerLevel = 1, -- 1 Wood menurunkan lubang 1 tingkat (keputusan user: biaya = tingkat lubang)
		HoldDuration = 1.2, -- dtk
		ActivationDistance = 7,
		-- Tombol sendiri (bukan E): Roblox hanya menampilkan satu prompt per tombol, jadi tambal tidak boleh kalah
		-- oleh prompt meriam, kemudi, atau barrel di dekatnya.
		Key = Enum.KeyCode.R,
		DistanceTolerance = 6, -- studs tambahan di server (kapal bergerak, posisi klien & server beda sedikit)
	},

	-- Tampilan retakan (World/DamageMark). Skala 1 = tingkat 5 selebar 6,1 x 7,3 stud; tiap komponen punya skalanya:
	-- kapal di sini, tembok di FortressConfig.Crack.Scale, gerbang di FortGatesConfig.MarkScale.
	Visual = {
		Scale = 0.45, -- retakan di dek kapal
		SideScale = 0.45, -- retakan di sisi luar lambung
		SideHeight = 1, -- tinggi retakan sisi dari Center.Y
		Lift = 0.06, -- jarak dari permukaan agar tidak z-fighting
		RollStep = 137, -- derajat; putaran antar-retakan supaya tidak kembar
		-- Cakram pengganti bila modelnya belum ada; garis tengah pada skala 1.
		Thickness = 0.1,
		BaseDiameter = 2.6,
		StepDiameter = 1.2,
		Color = Color3.fromRGB(22, 18, 16),
		SplashColor = Color3.fromRGB(190, 225, 245),
		SplashRateBase = 4,
		SplashRatePerLevel = 8,
		SplashSpeedBase = 4,
		SplashSpeedPerLevel = 2.5,
	},

	-- HP kapal pulih perlahan SETELAH semua lubang tertutup (keputusan user 2026-12-13).
	Recovery = {
		Delay = 4, -- dtk sejak kerusakan terakhir
		HealthPerSecond = 6,
	},
}
