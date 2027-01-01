--!strict
-- Kamera pemain saat berjalan (kedua place). Kamera kemudi ada di ShipsConfig.Camera, kamera meriam di CombatConfig.

return {
	MaxZoomDistance = 64, -- zoom out terjauh (studs); bawaan Roblox 128

	-- Kamera tidak menembus collider transparan: semuanya di Lobby, hanya yang ber-Tag "CameraWall" di Main Game. *(AI)*
	Collision = {
		ProbeRadius = 0.5, -- jarak aman kamera dari dinding (studs)
		MinDistance = 0.5, -- kamera tidak pernah lebih dekat dari ini ke karakter
		PullSpeed = 30, -- kecepatan maju saat terhalang; cukup cepat, tetapi tidak meloncat dalam satu bingkai
		ReturnSpeed = 8, -- kecepatan mundur lagi setelah jalur bebas (makin besar makin cepat)
		IgnoreThinnerThan = 1.5, -- tiang setipis ini (studs) tidak mendorong kamera
		MaxIgnoredParts = 8, -- batas part tipis yang dilewati per frame (hemat HP)
	},

	-- Selama melompat jarak kamera ditahan, supaya tidak tersentak saat kepala melewati tepi atap / geladak (JumpSteady). *(AI)*
	Jump = {
		HoldTime = 1, -- di udara lebih lama dari ini = jatuh, kamera kembali bereaksi biasa (dtk)
		Patience = 0.25, -- terhalang terus selama ini di udara = kamera tetap maju (dtk)
	},
}
