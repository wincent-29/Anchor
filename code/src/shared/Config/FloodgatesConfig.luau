--!strict
-- Danau & pintu air Floodgate Valley (World/Floodgates). Semua angka *(AI)*, belum dinilai user.

return {
	Text = {
		Gate = { Action = "Lower Floodgate", Object = "Floodgate" },
		Sluice = { Action = "Open Sluice", Object = "Inner Sluice" },
		Lift = { Action = "Use Lift", Object = "Cargo Lift" },
	},
	-- Permukaan air memakai tekstur & warna laut (Waves.Ocean) supaya senada. Laju dalam studs per detik.
	Skin = {
		Texture = "rbxassetid://75189364254085", -- ColorMap OceanPatch
		LakeTile = 72,
		LakeDrift = 1.2,
		RiverTile = 40,
		FallsTile = Vector2.new(14, 40),
	},
	WaterTransparency = 0, -- pekat: dasar danau tidak terlihat (user 2026-12-29)
	FadeTime = 0.8, -- aliran muncul & mengering (detik)
	GateHold = 1.5, -- detik menahan tombol
	SluiceHold = 1,
	PromptDistance = 10,
	WheelTurns = 4, -- putaran roda selama pintu turun
	-- Pintu turun ke dalam lantai: turun sedikit dulu, lalu muka danau mengikuti bibir atasnya.
	CrackDrop = 2.2, -- studs
	CrackTime = 1.2, -- detik
	GateSink = 0.8, -- bibir pintu berhenti sejauh ini di bawah lantai (studs)
	-- Rantai / batang besi dari derek ke pintu yang sudah turun (yang di model ikut turun). Top = ujung atasnya (studs).
	Chains = {
		Color = Color3.fromRGB(74, 70, 66),
		Floodgate = { Top = 60.5, Offsets = { -8, 8 }, Width = 0.8 },
		Sluice = { Top = 44.2, Offsets = { -6, 6 }, Width = 0.45 },
	},
	-- Gate Cog: roda gigi yang dipasang ke roda pemutar.
	Cog = {
		Diameter = 2.6,
		Thickness = 0.7,
		Color = Color3.fromRGB(214, 164, 60),
		Forward = 1.3, -- letaknya di muka roda pemutar (studs)
	},
	-- Air jatuh, hanya saat terlihat: butiran turun di muka air terjun + percikan & kabut di kakinya.
	Falls = {
		StreakRate = 60, -- butiran per detik di tiap muka
		StreakSpeed = 26, -- studs per detik
		SprayRate = 40,
		SpraySize = 7, -- studs
		RiverRate = 26, -- buih per detik di tiap ruas sungai
		RiverSpeed = 13,
		RiverFoamSize = 2.4,
		Color = Color3.fromRGB(214, 238, 240),
	},
	-- Lift katrol (World/CargoLifts): baru jalan setelah petaknya kering.
	Lift = {
		Speed = 7, -- studs per detik
		BoardDelay = 0.8, -- jeda setelah tombol ditekan supaya sempat naik ke papan (detik)
		Hold = 0.2, -- detik menahan tombol
		PromptDistance = 11, -- studs
		FloorGap = 0.15, -- sela papan dengan lantai saat di bawah (studs)
		RopeWidth = 0.35,
		RopeColor = Color3.fromRGB(126, 100, 66),
		SlingHeight = 6.5, -- tinggi cincin tali di atas papan (studs)
		ClearCheck = 0.5, -- jeda memeriksa lagi bila ada orang di bawah papan (detik)
	},
	RowDrainTime = 10, -- satu sisi desa sampai kering (detik)
	SquareDrainTime = 8, -- alun-alun lewat pintu kecil, sampai setinggi lantai deret rumah
	TunnelDrainTime = 8, -- sisanya lewat terowongan (detik)
	SquareSill = 15, -- muka air saat pintu kecil tidak bisa mengalirkan lagi (studs dari permukaan tanah)
	StreamWidth = 12, -- aliran di deret rumah, dari pintu kecil ke pintu besar (studs)
	StreamTop = 0.8, -- tinggi muka alirannya dari lantai
	ChannelLength = 30, -- saluran di bawah jembatan pintu besar
	-- Terowongan di bawah desa: mulutnya di kaki air terjun, tertutup pelat sampai pintu kecil dibuka. Bentuk sementara
	-- (balok) sampai model pulaunya diperbarui. X = jarak dari pusat pulau.
	Tunnel = {
		Near = 186, -- muka tebing
		Far = 198, -- ujung mulut
		Width = 10, -- lubang
		Height = 7,
		Wall = 1.6,
		WaterHeight = 2.6,
		HatchLift = 5.6,
		HatchTime = 1.5,
		StoneColor = Color3.fromRGB(128, 126, 116),
		DarkColor = Color3.fromRGB(26, 28, 30),
		HatchColor = Color3.fromRGB(74, 70, 66),
		SwirlRate = 22, -- buih di atas lubang masuknya, di alun-alun
		SwirlSize = 14, -- studs
	},
	FastDrainTime = 1, -- saat langkahnya dilewati dari panel DEV
	SquareFloor = 2, -- tinggi lantai alun-alun dari permukaan tanah pulau (studs)
	DrainBelowFloor = 1.5, -- muka air berhenti sejauh ini di bawah lantai (studs)
	DrownDepth = 3, -- sedalam ini di bawah muka air = terendam (penjaga pintu & Gate Cog, studs)
}
