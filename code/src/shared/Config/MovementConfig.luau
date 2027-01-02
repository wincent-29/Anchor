--!strict
-- Jalan & sprint pemain di Main Game (Lobby punya LobbyConfig.Sprint sendiri). Pelaksana: GameShared/SprintSimulation.
-- PC: tahan Shift kiri. Gamepad: L3 (nyala/mati). HP: tombol "Run" (nyala/mati).
-- Kecepatan jalan & pengali lari diatur di Balancing/Player.

local Player = require(script.Parent.Balancing.Player)

return {
	WalkSpeed = Player.WalkSpeed,
	Sprint = {
		Multiplier = Player.SprintMultiplier,
		RampTime = 0.2, -- dtk dari jalan ke lari penuh & sebaliknya
		MaxAngle = 60, -- derajat dari arah hadap badan; lebih menyamping / mundur dari ini = jalan biasa
		ExtraFieldOfView = 6, -- FOV kamera melebar selama lari (derajat)
		ShiftLockKeys = "RightControl", -- Shift dipakai lari, jadi Shift Lock bawaan Roblox pindah ke sini
		FieldOfViewSpeed = 7, -- seberapa cepat FOV berubah (per detik)
	},

	-- Tangan kosong & benda tanpa gerakan sendiri. Senjata memakai Walk & Sprint di Config/Moves/<Tool>.
	Bare = {
		Walk = "rbxassetid://129548198604244", -- digambar untuk 16 studs/dtk
		Sprint = "rbxassetid://76843006281371", -- digambar untuk 26 studs/dtk
	},
}
