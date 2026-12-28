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
		ActivationDistance = 5,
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

	-- Lubang visual di lambung kapal sekutu & musuh (tanpa bocor DOT & tanpa tombol tambal E; keputusan user 2026-12-28).
	-- Kapal sekutu hanya diperbaiki pakai Gold di dermaga Fort; saat HP pulih, lubangnya ikut mengecil/hilang.
	AiVisual = {
		SectionsPerSide = 3, -- haluan, tengah, buritan di tiap sisi lambung (total 6 bagian)
		ScaleMin = 0.42, -- skala retakan terkecil (Sloop / sekutu)
		ScaleMax = 0.95, -- skala retakan terbesar (Man o' War)
		ScaleWidthRef = 14, -- lebar Hull acuan skala minimum (studs)
		SideHeightRatio = 0.12, -- tinggi pusat retakan di dinding lambung (fraksi tinggi Hull)
		BowWidthRatio = 0.86, -- lebar nyata lambung di bagian depan (melengkung ke dalam, pas di papan luar)
		MidWidthRatio = 1.0, -- lebar nyata lambung di tengah
		SternWidthRatio = 0.92, -- lebar nyata lambung di belakang (pas di papan luar)
		SectionZRatio = 0.3, -- jarak bagian depan & belakang dari tengah (fraksi panjang Hull)
		BowYawDegrees = 14, -- sudut miring retakan mengikuti lengkung haluan
		SternYawDegrees = 8, -- sudut miring retakan mengikuti lengkung buritan
	},
}
