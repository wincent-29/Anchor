--!strict
-- Lubang, kebocoran, dan perbaikan kapal (vault Design/Ship_and_Fortress bagian 2). Angka awal *(AI)*.
-- Jumlah, letak, dan HP bagian hull mengikuti kapalnya: ShipsConfig.Stats.<Kapal> (Sections, SectionHealth).

local PlayerShip = require(script.Parent.Balancing.PlayerShip)

return {
	HoleLevels = 5, -- tingkat lubang = HP bagian yang hilang dibagi rata menjadi sekian tingkat

	LeakPerLevel = PlayerShip.LeakPerLevel,
	TickInterval = 0.5, -- dtk antar hitungan bocor & pemulihan

	Repair = {
		WoodPerLevel = PlayerShip.Repair.WoodPerLevel,
		HoldDuration = PlayerShip.Repair.HoldDuration,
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

	-- Air menyucur dari lubang di dinding dek bawah, tanpa genangan (user 2027-01-01) (World/WaterLeak): Base + PerLevel x tingkat lubang.
	Leak = {
		MarkScale = 0.55, -- skala retakan di dinding dek bawah (Visual.Scale = di dek)
		Color = Color3.fromRGB(72, 160, 205),
		LightInfluence = 0.25, -- kecil: airnya tetap biru di bawah cahaya lentera yang jingga
		FoamColor = Color3.fromRGB(222, 242, 250),
		Reach = { Base = 0.4, PerLevel = 0.4 }, -- jauh jatuhnya air dari tepi lantai (studs)
		Width = { Base = 0.3, PerLevel = 0.24 }, -- lebar pancuran di lubang
		Spread = 1.4, -- lebar di lantai = lebar di lubang x ini
		FlowSpeed = 2.4, -- laju tekstur pancuran
		Drops = { Base = 10, PerLevel = 9 }, -- tetesan per detik
		Foam = { Base = 6, PerLevel = 5 }, -- cipratan di lantai per detik
	},

	Recovery = PlayerShip.Recovery,

	-- Lubang visual di lambung kapal sekutu & musuh (tanpa bocor DOT & tanpa tombol tambal E; keputusan user 2026-12-28).
	-- Kapal sekutu hanya diperbaiki pakai Gold di dermaga Fort; saat HP pulih, lubangnya ikut mengecil/hilang.
	AiVisual = {
		SectionsPerSide = 3, -- haluan, tengah, buritan di tiap sisi lambung (total 6 bagian)
		ScaleMin = 0.42, -- skala retakan terkecil (Sloop / sekutu)
		ScaleMax = 1.2, -- skala retakan terbesar (Man o' War)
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
