--!strict
-- Quest Timberfall Chute (alur: Server/Quests/TimberfallChute, vault Content_Lists/World_and_Enemies 2).

return {
	Module = "TimberfallChute",
	Groups = {
		Captain = {
			E01 = "BroadsideCaptain",
			E02 = "Corsair",
			E03 = "Corsair",
			E04 = "CorsairGunner",
			E05 = "MarauderGunner",
		},
		Reinforcements = {
			E06 = "Marauder",
			E07 = "Marauder",
			E08 = "MarauderGunner",
			E09 = "CorsairGunner",
		},
		GateNorth = {
			E10 = "Marauder",
			E11 = "Marauder",
			E12 = "MarauderGunner",
		},
		GateSoutheast = {
			E13 = "Marauder",
			E14 = "MarauderGunner",
		},
		GateSouthwest = {
			E15 = "Marauder",
			E16 = "MarauderGunner",
		},
		TowerNortheast = {
			E17 = "Pirate",
			E18 = "Pirate",
			E19 = "Marauder",
			E20 = "Marauder",
			E21 = "Pirate",
			E22 = "PirateGunner",
			E23 = "PirateGunner",
			E24 = "MarauderGunner",
		},
		TowerSouth = {
			E25 = "Pirate",
			E26 = "Pirate",
			E27 = "Marauder",
			E28 = "Marauder",
			E29 = "Pirate",
			E30 = "PirateGunner",
			E31 = "PirateGunner",
			E32 = "MarauderGunner",
		},
		Sawmill = {
			E33 = "Pirate",
			E34 = "Marauder",
			E35 = "Pirate",
		},
		TowerNorthwest = {
			E36 = "Pirate",
			E37 = "Pirate",
			E38 = "Marauder",
			E39 = "Marauder",
			E40 = "Pirate",
			E41 = "PirateGunner",
			E42 = "PirateGunner",
			E43 = "MarauderGunner",
		},
	},
	Guards = {
		SawyerBram = { Name = "Sawyer Bram", Spot = "G01" },
		LookoutMira = { Name = "Lookout Mira", Spot = "G02" },
	},
	Reward = { ToolId = "BoardingPikeT3" }, -- Redwood Swivel-Pike (vault) belum dibuat; sementara Boarding Pike legendary.
	Text = {},
}
