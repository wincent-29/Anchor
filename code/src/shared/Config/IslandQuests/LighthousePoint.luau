--!strict
-- Quest Lighthouse Point: misi Flame Carrier + dua side quest guard. Rancangan 14 musuh & quest: vault Island_Quests 5.

return {
	Module = "BeaconMission",
	Mission = "FlameCarrier",
	Sides = { "LighthouseKeeper", "LighthouseBell" },
	CrewExtra = "FireShrine",
	FogKinds = { Skeleton = 60, Drowned = 40 },
	Groups = {
		BeaconPoint = { E01 = "Skeleton", E02 = "Skeleton", E03 = "Drowned" },
		FireShrine = { E04 = "Skeleton", E05 = "Skeleton", E06 = "Skeleton", E07 = "Drowned", E08 = "Drowned" },
		Boathouse = { E09 = "Skeleton", E10 = "Drowned", E11 = "Drowned" },
		OilHouse = { E12 = "Skeleton", E13 = "Skeleton", E14 = "Drowned" },
	},
	Guards = {
		LighthouseKeeper = { Name = "Lighthouse Keeper", Spot = "G01" },
		BellRinger = { Name = "Bell Ringer", Spot = "G02" },
	},
	Keeper = {
		LightHold = 1.5,
		LampDistance = 10, -- pemain berdiri ±7 stud dari tiang lampunya
		FireOffset = Vector3.new(0, 0.8, 0),
		Fire = { Range = 60, Brightness = 4 },
	},
	Bell = {
		ClapperSize = Vector3.new(0.7, 2.2, 0.7),
		ClapperColor = Color3.fromRGB(150, 116, 62),
		RepairHold = 1.5,
		Swing = { Mesh = "FogBell", Degrees = 22, Seconds = 0.6, Swings = 5 },
	},
	Text = {
		Keeper = {
			Title = "Relight the Lighthouse",
			Fetch = "Take the Eternal Flame from its shrine",
			Light = "Light the lamp atop the lighthouse",
			Prompt = "Light the Lighthouse",
			Lamp = "Lighthouse Lamp",
			NeedFlame = "Only the Eternal Flame can wake this lamp.",
			Lit = "The Lighthouse Shines Again!",
			Return = "Return to the Lighthouse Keeper",
			Ask = "My light went out. Only the old flame can wake it.",
			Thanks = "She shines again! Let me guard your shore!",
		},
		Bell = {
			Title = "The Silent Bell",
			Find = "Find the bell clapper in the Oil House",
			ClapperLabel = "Bell Clapper",
			Take = "Pick Up",
			Repair = "Repair the fog bell",
			RepairPrompt = "Repair",
			Ring = "Ring the fog bell",
			RingPrompt = "Ring",
			BellLabel = "Fog Bell",
			Rung = "The Fog Bell Rings Again!",
			Ask = "A bell with no voice... the clapper is gone.",
			Join = "Hear her sing! I will ring for your crew!",
		},
	},
}
