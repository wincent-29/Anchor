--!strict
-- Guard Fortress (vault Design/Entities_and_AI 1.2). Angka *(AI)*. Cara bertarung bersama: SquadConfig.
-- Pos jaga: IslandQuests.FortGuards.Posts. Damage ikut naik dari Barracks (Fort/CrewTraining).

local Team = require(script.Parent.Balancing.Team)

return {
	MaxHealth = Team.Guards.MaxHealth,
	WalkSpeed = Team.Guards.WalkSpeed,
	Weapon = "CutlassT1", -- ToolsConfig.Tools
	DamageRatio = Team.Guards.DamageRatio,
	ThinkInterval = 0.25, -- dtk
	PostReach = 2, -- sedekat ini dari pos = sudah berjaga (studs)

	Life = Team.Guards.Life,

	Colors = {
		Color3.fromRGB(72, 104, 148),
		Color3.fromRGB(148, 92, 64),
		Color3.fromRGB(88, 124, 84),
		Color3.fromRGB(150, 120, 60),
		Color3.fromRGB(116, 84, 132),
	},

	TestCount = 4, -- tombol "Add Test Guards" di panel DEV
}
