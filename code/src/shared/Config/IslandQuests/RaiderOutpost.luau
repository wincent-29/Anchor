--!strict
-- Quest Raider Outpost: misi Missing Gem + dua side quest guard. Rancangan 28 musuh & quest: vault Content_Lists/Island_Quests 4.

return {
	Module = "BeaconMission",
	Mission = "MissingGem",
	Sides = { "OutpostLookout", "OutpostApprentice" },
	CrewExtra = "Yard",
	Groups = {
		ArmoryKey = { E03 = "Pirate" }, -- pembawa kunci gudang senjata
		Yard = {
			E01 = "Marauder",
			E02 = "Marauder",
			E04 = "Pirate",
			E05 = "Pirate",
			E06 = "Pirate",
			E07 = "Pirate",
		},
		Captain = { E08 = "Corsair" }, -- di samping Gem
		Hall = {
			E09 = "Marauder",
			E10 = "Marauder",
			E11 = "Marauder",
			E12 = "Marauder",
			E13 = "Marauder",
			E14 = "Marauder",
			E15 = "Pirate",
			E16 = "Pirate",
		},
		Tower = { E17 = "Pirate", E18 = "Pirate", E19 = "Pirate", E20 = "Pirate", E21 = "Pirate" },
		TimberCamp = { E22 = "Pirate", E23 = "Pirate", E24 = "Pirate", E25 = "Pirate" },
		BeachPost = { E26 = "Pirate", E27 = "Pirate", E28 = "Pirate" },
	},
	Guards = {
		Lookout = { Name = "Lookout", Spot = "G01" },
		SmithApprentice = { Name = "Blacksmith's Apprentice", Spot = "G02" },
	},
	GemHome = Vector3.new(48, 8.8, 86.6), -- melayang di atas GemShrine, relatif pusat permukaan tanah
	Lookout = {
		TowerSpot = "E18", -- penanda bukit menara
		OpenHold = 1,
		Door = { Degrees = 100, Seconds = 0.6 },
	},
	Apprentice = {
		KeySpot = "E03",
		KeyLabelHeight = 6,
		OpenHold = 0.5,
		Door = { Degrees = 100, Seconds = 0.6 },
		HammerSize = Vector3.new(0.8, 2.4, 0.8),
		HammerColor = Color3.fromRGB(120, 126, 134),
		ToolStage = "Middle", -- IslandContentConfig.ToolDrops.TierWeights; tidak pernah tier 3
	},
	Text = {
		Lookout = {
			Title = "Clear the Watchtower",
			Talk = "Talk",
			Cage = "Prisoner's Cage",
			Clear = "Defeat the watchtower guards",
			Open = "Open the prisoner's cage",
			Free = "Free the Lookout",
			Ask = "Clear the tower and get me out of here!",
			Join = "Free at last! I will keep watch for you!",
		},
		Apprentice = {
			Title = "Tools of the Trade",
			Key = "Take the armory key from its keeper",
			KeyLabel = "Armory Key",
			KeyFound = "You found the armory key!",
			Open = "Unlock the armory",
			Unlock = "Unlock",
			Armory = "Armory",
			Locked = "Locked. One of the raiders in the yard has the key.",
			Hammer = "Pick up the smith's hammer",
			HammerLabel = "Smith's Hammer",
			Take = "Pick Up",
			Return = "Bring the hammer to the apprentice",
			Ask = "They locked my hammer in the armory!",
			Thanks = "My hammer! Your crew just got a smith!",
		},
	},
}
