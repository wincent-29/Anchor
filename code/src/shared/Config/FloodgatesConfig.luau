--!strict
-- Danau & pintu air Floodgate Valley (World/Floodgates). Semua angka *(AI)*, belum dinilai user.

return {
	WaterTransparency = 0.3,
	GateHold = 1.5, -- detik menahan tombol
	SluiceHold = 1,
	PromptDistance = 10,
	WheelTurns = 1.5, -- putaran roda saat pintu dibuka
	GateTime = 3, -- pintu terangkat (detik)
	GateLift = 12, -- studs
	-- Air jatuh, hanya saat terlihat: butiran turun di muka air terjun + percikan & kabut di kakinya.
	Falls = {
		StreakRate = 60, -- butiran per detik di tiap muka
		StreakSpeed = 26, -- studs per detik
		SprayRate = 26,
		SpraySize = 7, -- studs
		Color = Color3.fromRGB(214, 238, 240),
	},
	RowDrainTime = 10, -- satu sisi desa sampai kering (detik)
	SquareDrainTime = 14, -- alun-alun
	DrainBelowFloor = 1.5, -- muka air berhenti sejauh ini di bawah lantai (studs)
	DrownDepth = 3, -- badan sedalam ini di bawah muka air = dikembalikan ke tepi (studs)
	CheckInterval = 0.2, -- detik
	RescueLift = 3, -- tinggi muncul di atas tempat aman (studs)
}
