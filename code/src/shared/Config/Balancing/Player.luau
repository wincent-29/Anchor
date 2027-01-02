--!strict
-- DAYA TAHAN PEMAIN: tumbang, revive, respawn, makan, jalan & lari, dan isi tas. HP pemain = bawaan Roblox (100).

return {
	-- ===== Tumbang & mati =====
	DownedDuration = 30, -- detik sebelum pemain tumbang mati
	RespawnDuration = 40, -- detik tunggu respawn setelah mati
	DownedWalkSpeed = 4, -- merayap pelan ke arah teman (studs/dtk); 0 = diam di tempat *(AI)*
	Revive = {
		HoldDuration = 4, -- detik menahan tombol *(AI)*
		HealthRatio = 0.5, -- bagian dari HP maksimum setelah bangkit *(AI)*
		ProtectSeconds = 2, -- kebal sebentar setelah bangkit *(AI)*
	},

	-- ===== Makan =====
	Food = {
		HealAmount = 35, -- HP per 1 Food
		Cooldown = 1.2, -- detik
		NaturalRegen = false, -- true = HP pulih sendiri seperti bawaan Roblox
	},

	-- ===== Jalan & lari =====
	WalkSpeed = 16, -- kecepatan jalan biasa (studs/dtk)
	SprintMultiplier = 1.625, -- pengali kecepatan jalan saat lari (16 -> 26 studs/dtk)

	-- ===== Tas =====
	Bag = {
		Slots = 20,
		MaxStacks = 1, -- tumpukan per resource di Bag (batas bawaan pemain)
	},
	-- Isi 1 slot tas (juga dipakai Crew AI).
	BagStack = { Wood = 10, Food = 5, Cannonball = 10, Bullet = 24 },
}
