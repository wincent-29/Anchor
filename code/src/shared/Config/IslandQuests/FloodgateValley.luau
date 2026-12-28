--!strict
-- Quest Floodgate Valley (alur: Server/Quests/FloodgateValley, vault Content_Lists/World_and_Enemies 2).

return {
	Module = "FloodgateValley",
	Groups = {
		Warden = {
			E01 = "TideWarden",
			E02 = "AbyssalDrowned",
			E03 = "AbyssalDrowned",
			E04 = "AbyssalHarpooner",
			E05 = "BarnacledHarpooner",
		},
		SlopeNorth = {
			E06 = "Drowned",
			E07 = "Drowned",
			E08 = "DrownedHarpooner",
		},
		SlopeSouth = {
			E09 = "Drowned",
			E10 = "Drowned",
			E11 = "DrownedHarpooner",
		},
		GateWest = {
			E12 = "Drowned",
			E13 = "Drowned",
			E14 = "BarnacledDrowned",
			E15 = "DrownedHarpooner",
			E16 = "BarnacledHarpooner",
		},
		GateEast = {
			E17 = "Drowned",
			E18 = "Drowned",
			E19 = "BarnacledDrowned",
			E20 = "DrownedHarpooner",
			E21 = "BarnacledHarpooner",
		},
		RowWest = {
			E22 = "Drowned",
			E23 = "Drowned",
			E24 = "BarnacledDrowned",
			E25 = "BarnacledDrowned",
			E26 = "DrownedHarpooner",
			E27 = "Drowned",
			E28 = "BarnacledHarpooner",
		},
		RowEast = {
			E29 = "Drowned",
			E30 = "Drowned",
			E31 = "BarnacledDrowned",
			E32 = "BarnacledDrowned",
			E33 = "DrownedHarpooner",
			E34 = "Drowned",
			E35 = "BarnacledHarpooner",
		},
	},
	Guards = {
		Gatekeeper = { Name = "Gatekeeper", Spot = "G01" },
		Boatwright = { Name = "Boatwright", Spot = "G02" },
	},
	Reward = { ToolId = "CaptainsGreatswordT3" }, -- Senjata khusus pulau ini belum dirancang.
	Text = {},
}
