--!strict
-- Quest Sailor's Rest: misi Flame Carrier + side quest "Restless Captains" (vault Content_Lists/World_and_Enemies 2).

return {
	Module = "BeaconMission",
	Mission = "FlameCarrier",
	Sides = { "SailorCaptains" },
	Recruit = "Gravekeeper",
	CrewExtra = "FireHouse",
	FogKinds = { Skeleton = 1 },
	Groups = {
		Summit = { E01 = "Skeleton", E02 = "Skeleton", E03 = "Skeleton", E04 = "ArmoredSkeleton" },
		FireHouse = { E05 = "Skeleton", E06 = "Skeleton", E07 = "Skeleton", E08 = "Skeleton", E09 = "ArmoredSkeleton" },
		Driftwood = { E10 = "Skeleton", E11 = "Skeleton", E12 = "Skeleton" },
		CaptainsGround = { E13 = "Skeleton", E14 = "Skeleton" },
	},
	Guards = { Gravekeeper = { Name = "Gravekeeper", Spot = "G01" } },
	Captains = {
		Tombs = { "Tomb01", "Tomb02", "Tomb03", "Tomb04", "Tomb05", "Tomb06" },
		LitTombs = 2, -- yang menyala, diundi tiap quest dipasang
		WakeHold = 1,
		GuardId = "ArmoredSkeleton",
		GuardOffsets = { Vector3.new(4, 0, 0), Vector3.new(-4, 0, 0) },
		TombChest = "OldChest",
		CaptainId = "FogCaptain",
		CaptainChest = "SailorChest",
		GlowSize = Vector3.new(6.5, 0.3, 8),
		GlowTransparency = 0.7,
		Glow = { Color = Color3.fromRGB(60, 225, 235), Range = 16, Brightness = 1.8, SparkleRate = 8 },
	},
	Text = {
		Recruit = "Two graves glow tonight. Put those captains to rest, and I will serve you!",
		Captains = {
			Title = "Restless Captains",
			Prompt = "Disturb",
			Tomb = "Glowing Grave",
			Wake = "Disturb the glowing graves",
			Fight = "Put the risen sailors to rest",
			CaptainRises = "The Fog Captain Rises!",
			Captain = "Defeat the Fog Captain",
			Finished = "The Captains Rest at Last!",
		},
	},
}
