--!strict
-- Shiftlock senjata: badan menghadap arah kamera. Senjata jarak dekat (Melee) otomatis selama dipegang; senjata api
-- (Ranged) hanya selama membidik (klik kanan / L1 / tombol "Aim"). Pelaksana: GameShared/AimSimulation (kaki) dan
-- Client/Controllers/AimController (kamera, mouse, tombol).

local Weapons = require(script.Parent.Balancing.Weapons)

return {
	WalkScale = Weapons.AimWalkScale, -- senjata api: kecepatan jalan selama membidik & menembak (bagian dari jalan biasa; keputusan user 2026-12-29)
	FreeCursorKey = Enum.KeyCode.LeftAlt, -- PC: tahan untuk memunculkan kursor

	-- Geser kamera (studs) selama terkunci. Closer: 0..1 bagian jarak kamera yang dimajukan.
	Camera = {
		Melee = { Right = 1.75, Up = 0.3, Closer = 0 },
		Ranged = { Right = 2, Up = 0.6, Closer = 0.4 },
		Speed = 12, -- makin besar makin cepat berpindah
		FirstPerson = 1.5, -- kamera sedekat ini (studs) dari kepala = orang pertama, tidak digeser
		WallGap = 0.4, -- jarak kamera dari dinding setelah digeser (studs)
	},

	-- Langkah kaki saat bergerak tidak lurus ke depan (dada tetap menghadap kamera). Digambar untuk 16 studs/dtk.
	Legs = {
		StrafeRight = "rbxassetid://76751586039548",
		StrafeLeft = "rbxassetid://74433882424038",
		DiagRight = "rbxassetid://82323486945096",
		DiagLeft = "rbxassetid://83734484529226",
		Shuffle = "rbxassetid://131239868384351", -- pinggul lurus: sambil menyerang / membidik; dibalik untuk ke kiri
		DiagonalFrom = 22.5, -- derajat dari depan
		SideFrom = 67.5,
		ShuffleRate = 1.6, -- langkahnya pendek, jadi diputar lebih cepat
	},
}
