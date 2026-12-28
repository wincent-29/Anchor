--!strict
-- Quest Abandoned Harbor: misi Broken Monolith + side quest kapal Drowned (vault Content_Lists/World_and_Enemies 2).

return {
	Module = "BeaconMission",
	Mission = "BrokenMonolith",
	Sides = { "SideRecruit", "HarborShip" },
	Recruit = "Harbormaster",
	CrewExtra = "Square",
	FogKinds = { Drowned = 80, BarnacledDrowned = 20 },
	Groups = {
		Square = {
			E01 = "Drowned",
			E02 = "Drowned",
			E03 = "Drowned",
			E04 = "Drowned",
			E05 = "BarnacledDrowned",
			E06 = "Drowned",
		},
		WestPiers = { E07 = "Drowned", E08 = "Drowned", E09 = "Drowned", E10 = "BarnacledDrowned" },
		EastPiers = { E11 = "Drowned", E12 = "Drowned", E13 = "Drowned", E14 = "BarnacledDrowned" },
		Warehouses = { E15 = "Drowned", E16 = "Drowned", E17 = "Drowned", E18 = "BarnacledDrowned" },
		ShipCrew = {
			S01 = "Drowned",
			S02 = "Drowned",
			S03 = "Drowned",
			S04 = "Drowned",
			S05 = "BarnacledDrowned",
			S06 = "BarnacledDrowned",
			S07 = "Drowned",
			S08 = "Drowned",
			S09 = "BarnacledDrowned",
			S10 = "BarnacledDrowned",
		},
		ShipCaptain = { B01 = "TideWarden" },
	},
	Guards = { Harbormaster = { Name = "Harbormaster", Spot = "G01" } },
	Ship = {
		EntranceSpot = "S02", -- penanda di dekat lubang muat
		CaptainSpot = "B01",
		NoticeDistance = 60, -- kartunya muncul saat pemain sedekat ini dari lubang muat (studs)
		Loot = { -- belum ditentukan user
			Kind = "Crate",
			Multiplier = 3, -- pengali isi; container Tipe 2 biasa memakai LootMultiplier
			Crates = { "L01", "L02", "L03", "L04", "L05" },
			Chest = "CaptainChest",
			ChestSpot = "L07",
		},
	},
	Text = {
		Recruit = "This harbor is lost. Your crew could use a harbormaster!",
		Ship = {
			Title = "The Drowned Flagship",
			Crew = "Clear the Drowned ship",
			Captain = "Defeat the captain in the cabin",
			Finished = "The Stolen Cargo Is Yours!",
		},
	},
}
