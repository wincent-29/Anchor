--!strict
-- Guard Fortress (vault Design/Entities_and_AI 1.2). Angka *(AI)*. Cara bertarung bersama: SquadConfig.
-- Pos jaga: IslandQuests.FortGuards.Posts. Damage ikut naik dari Barracks (Fort/CrewTraining).

return {
	MaxHealth = 120,
	WalkSpeed = 15,
	Weapon = "CutlassT1", -- ToolsConfig.Tools
	DamageRatio = 0.5, -- dibanding pemain dengan tool yang sama
	ThinkInterval = 0.25, -- dtk
	PostReach = 2, -- sedekat ini dari pos = sudah berjaga (studs)

	Life = {
		DownedSeconds = 30,
		RespawnSeconds = 60, -- tidak ditolong: kembali berjaga setelah ini
		ReviveHealthRatio = 0.5,
		ProtectSeconds = 2,
		RegenDelay = 10, -- dtk sejak terakhir bertarung
		FullRegenSeconds = 120,
	},

	Label = { Height = 4, MaxDistance = 70 },
	Colors = {
		Color3.fromRGB(72, 104, 148),
		Color3.fromRGB(148, 92, 64),
		Color3.fromRGB(88, 124, 84),
		Color3.fromRGB(150, 120, 60),
		Color3.fromRGB(116, 84, 132),
	},

	TestCount = 4, -- tombol "Add Test Guards" di panel DEV
}
