--!strict
-- Quest Pinewatch Fort (alur: Server/Quests/PinewatchFort, vault Content_Lists/World_and_Enemies 2).

return {
	Module = "PinewatchFort",
	Groups = {
		Warden = {
			E01 = "BoneWarden",
			E02 = "FogCaptain",
			E03 = "FogCaptain",
			E04 = "ArmoredSkeletonGunner",
			E05 = "ArmoredSkeletonGunner",
		},
		BatteryWest = {
			E06 = "Skeleton",
			E07 = "Skeleton",
			E08 = "ArmoredSkeleton",
			E09 = "Skeleton",
			E10 = "SkeletonGunner",
			E11 = "ArmoredSkeletonGunner",
		},
		BatteryEast = {
			E12 = "Skeleton",
			E13 = "Skeleton",
			E14 = "ArmoredSkeleton",
			E15 = "Skeleton",
			E16 = "SkeletonGunner",
			E17 = "ArmoredSkeletonGunner",
		},
		BatterySouth = {
			E18 = "Skeleton",
			E19 = "Skeleton",
			E20 = "ArmoredSkeleton",
			E21 = "Skeleton",
			E22 = "SkeletonGunner",
			E23 = "ArmoredSkeletonGunner",
		},
		YardNorth = {
			E24 = "ArmoredSkeleton",
			E25 = "Skeleton",
			E26 = "Skeleton",
			E27 = "Skeleton",
			E28 = "SkeletonGunner",
			E29 = "SkeletonGunner",
		},
		YardSouth = {
			E30 = "ArmoredSkeleton",
			E31 = "Skeleton",
			E32 = "Skeleton",
			E33 = "Skeleton",
			E34 = "SkeletonGunner",
			E35 = "SkeletonGunner",
		},
	},
	Guards = {
		OldGunner = { Name = "Old Gunner", Spot = "G01" },
		FortPrisoner = { Name = "Fort Prisoner", Spot = "G02" },
	},
	Reward = { ToolId = "BlunderbussT3" }, -- Senjata khusus pulau ini belum dirancang.
	Text = {},
}
