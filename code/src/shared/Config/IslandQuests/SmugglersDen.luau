--!strict
-- Quest Smuggler's Den: misi Missing Gem + side quest "Double Cross" (vault Content_Lists/World_and_Enemies 2).

return {
	Module = "BeaconMission",
	Mission = "MissingGem",
	Sides = { "SmugglerDoubleCross" },
	Recruit = "ExSmuggler",
	CrewExtra = "Hideout",
	Groups = {
		Hideout = { -- ujung ngarai, di sekitar Gem
			E01 = "Corsair",
			E02 = "Marauder",
			E03 = "Marauder",
			E04 = "Marauder",
			E05 = "Pirate",
			E06 = "Pirate",
			E07 = "Pirate",
			E08 = "Marauder",
			E09 = "Marauder",
		},
		RiverLanding = { E10 = "Marauder", E11 = "Pirate", E12 = "Pirate", E13 = "Pirate", E14 = "Pirate" },
		Stash1 = { E15 = "Pirate", E16 = "Pirate", E17 = "Pirate", E18 = "Pirate" },
		Stash2 = { E19 = "Pirate", E20 = "Pirate", E21 = "Pirate", E22 = "Pirate" },
		Stash3 = { E23 = "Pirate", E24 = "Pirate", E25 = "Pirate", E26 = "Pirate" },
	},
	Guards = { ExSmuggler = { Name = "Ex-Smuggler", Spot = "G01" } },
	GemHome = Vector3.new(92.6, 2.8, 5.35), -- melayang di atas GemShrine
	DoubleCross = {
		Stashes = { "Stash1", "Stash2", "Stash3" }, -- nama kelompok musuh = nama titik Places
		Chest = "OldChest",
		LastChest = "SailorChest",
		BossId = "Corsair",
		BossOffset = Vector3.new(4, 0, 0),
	},
	Text = {
		Recruit = "I know where my old partners hide their loot. Let's rob them!",
		DoubleCross = {
			Title = "Double Cross",
			Clear = "Clear the smugglers' stashes",
			Boss = "Defeat the smuggler boss at the last stash",
			Looted = "Stash Looted!",
			BossComing = "The Boss Guards the Last Stash!",
			Finished = "Every Stash Is Yours!",
		},
	},
}
