--!strict
-- Jalan & sprint pemain di Main Game (Lobby punya LobbyConfig.Sprint sendiri). Pelaksana: GameShared/SprintSimulation.
-- PC: tahan Shift kiri. Gamepad: L3 (nyala/mati). HP: tombol "Run" (nyala/mati).
-- Kecepatan jalan biasa = StarterPlayer.CharacterWalkSpeed (16).

return {
	Sprint = {
		Multiplier = 1.625, -- pengali kecepatan jalan (16 -> 26 studs/dtk)
		RampTime = 0.2, -- dtk dari jalan ke lari penuh & sebaliknya
		MaxAngle = 60, -- derajat dari arah hadap badan; lebih menyamping / mundur dari ini = jalan biasa
		ExtraFieldOfView = 6, -- FOV kamera melebar selama lari (derajat)
		ShiftLockKeys = "RightControl", -- Shift dipakai lari, jadi Shift Lock bawaan Roblox pindah ke sini
		FieldOfViewSpeed = 7, -- seberapa cepat FOV berubah (per detik)
	},

	-- Tangan kosong & benda tanpa gerakan sendiri. Senjata memakai Walk & Sprint di Config/Moves/<Tool>.
	Bare = {
		Walk = "rbxassetid://106273209611412", -- digambar untuk 16 studs/dtk
		Sprint = "rbxassetid://89520224681456", -- digambar untuk 26 studs/dtk
	},
}
