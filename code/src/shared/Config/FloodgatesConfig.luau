--!strict
-- Danau & pintu air Floodgate Valley (World/Floodgates). Semua angka *(AI)*, belum dinilai user.

return {
	Text = {
		Gate = { Action = "Open Floodgate", Object = "Floodgate" },
		Sluice = { Action = "Open Sluice", Object = "Inner Sluice" },
		Lift = { Action = "Use Lift", Object = "Cargo Lift" },
	},
	WaterTransparency = 0.3,
	GateHold = 1.5, -- detik menahan tombol
	SluiceHold = 1,
	PromptDistance = 10,
	WheelTurns = 1.5, -- putaran roda saat pintu dibuka
	GateTime = 3, -- pintu terangkat (detik)
	GateLift = 14, -- studs
	-- Air jatuh, hanya saat terlihat: butiran turun di muka air terjun + percikan & kabut di kakinya.
	Falls = {
		StreakRate = 60, -- butiran per detik di tiap muka
		StreakSpeed = 26, -- studs per detik
		SprayRate = 26,
		SpraySize = 7, -- studs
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
	SquareDrainTime = 14, -- alun-alun
	FastDrainTime = 1, -- saat langkahnya dilewati dari panel DEV
	SquareFloor = 2, -- tinggi lantai alun-alun dari permukaan tanah pulau (studs)
	DrainBelowFloor = 1.5, -- muka air berhenti sejauh ini di bawah lantai (studs)
	DrownDepth = 3, -- badan sedalam ini di bawah muka air = dikembalikan ke tepi (studs)
	LakeDepth = 45, -- lebih dalam dari ini = bukan di danau, melainkan di bawah pulau (studs)
	CheckInterval = 0.2, -- detik
	RescueLift = 3, -- tinggi muncul di atas tempat aman (studs)
}
