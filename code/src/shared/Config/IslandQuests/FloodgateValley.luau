--!strict
-- Quest Floodgate Valley (alur: Server/Quests/FloodgateValley, vault Content_Lists/World_and_Enemies 2).

local Quests = require(script.Parent.Parent.Balancing.Quests)

return {
	Module = "FloodgateValley",
	Groups = {
		Warden = { E01 = "TideWarden" }, -- hanya dia yang wajib kalah
		WardenGuard = {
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
			E15 = "DrownedHarpooner",
			E16 = "BarnacledHarpooner",
		},
		GateEast = {
			E17 = "Drowned",
			E18 = "Drowned",
			E20 = "DrownedHarpooner",
			E21 = "BarnacledHarpooner",
		},
		-- Pembawa Gate Cog, satu di jembatan tiap pintu air (user 2026-12-29).
		CogWest = { E14 = "AbyssalDrowned" },
		CogEast = { E19 = "AbyssalDrowned" },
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
	Minibosses = {
		E14 = { HealthScale = Quests.FloodgateValley.CogbearerHealthScale, DisplayName = "Cogbearer" },
		E19 = { HealthScale = Quests.FloodgateValley.CogbearerHealthScale, DisplayName = "Cogbearer" },
	},
	Cog = {
		TakeHold = 0.3, -- detik menahan tombol
		Glow = { Color = Color3.fromRGB(255, 205, 110), Range = 16, Brightness = 1.5, SparkleRate = 8 },
		Carry = {
			Speed = Quests.FloodgateValley.CarrySpeed,
			HoldOffset = CFrame.new(0, -1.2, -2),
			Distance = 9,
			LeashDistance = 40,
			IdleSeconds = 90,
			IdleDistance = 60,
		},
	},
	Guards = {
		Gatekeeper = { Name = "Gatekeeper", Spot = "G01" },
		Boatwright = { Name = "Boatwright", Spot = "G02" },
	},
	Reward = { ToolId = "CaptainsGreatswordT3" }, -- Senjata khusus pulau ini belum dirancang.
	RimHeight = 41.5, -- badan pemain setinggi ini dari permukaan tanah = sudah di bibir danau (studs; bibirnya 39,5-41)
	StepCheck = 0.5, -- detik antar pemeriksaan langkah
	FocusMargin = 40, -- pintu air yang ditunjuk kartu pindah bila yang lain lebih dekat sejauh ini (studs)
	EnemyRescueHeight = 4, -- penjaga pintu yang tercebur muncul setinggi ini di atas titik asalnya (studs)
	-- Letak benda quest = titik di lantai, relatif pusat permukaan tanah (sama dengan Plan).
	Vault = {
		Reward = Vector3.new(-37, 2, -49.5),
		Glow = Vector3.new(-40, 5, -49.5), -- di muka peti
		Color = Color3.fromRGB(255, 205, 110),
		Range = 26,
		Brightness = 1.6,
		SparkleRate = 7,
	},
	Crank = { -- muncul di deret rumah yang kering lebih dulu
		Spots = { West = Vector3.new(-78, 14.4, 50), East = Vector3.new(80, 14.4, -50) },
		Size = Vector3.new(3, 0.6, 0.6),
		Color = Color3.fromRGB(214, 164, 60),
	},
	Boat = {
		RowPlanks = { West = Vector3.new(-116, 14.4, -42), East = Vector3.new(98, 14.62, -46) }, -- satu, di deret pertama
		SquarePlanks = { Vector3.new(-30, 2, -10), Vector3.new(28, 2, -88) },
		PlankSize = Vector3.new(4.5, 0.4, 1),
		PlankColor = Color3.fromRGB(168, 122, 74),
		RopeSpot = Vector3.new(32, 2, 72.8), -- di bawah haluan perahu yang menjulur dari atap
		RopeLength = 15.5,
		RopeWidth = 0.4,
		RopeColor = Color3.fromRGB(150, 122, 82),
		RopeHold = 0.8, -- detik menahan tombol
		-- Perahu meluncur dari atap: geseran terhadap letak awal (X kanan, Y naik, Z- = arah haluan), haluan turun (derajat), detik.
		Slide = {
			{ Offset = Vector3.new(0, 0, -12), Pitch = 0, Time = 1.1 },
			{ Offset = Vector3.new(0, -4, -20), Pitch = -28, Time = 0.5 },
			{ Offset = Vector3.new(0, -14.2, -23), Pitch = 0, Time = 0.5 },
		},
		SolidDistance = 14, -- perahu baru padat lagi setelah tidak ada pemain sedekat ini (studs)
		PatchSpot = Vector3.new(21, 2, 65),
		PatchHold = 2.5,
		PatchBurst = 24, -- kilau saat selesai ditambal
	},
	Text = {
		ClimbRim = "Climb the rim",
		DefeatBearer = {
			West = "Defeat the Cogbearer at the west gate",
			East = "Defeat the Cogbearer at the east gate",
		},
		TakeCog = "Pick up the Gate Cog",
		LowerGate = "Fit the Gate Cog and lower a floodgate",
		CogDropped = "The Cogbearer Dropped a Gate Cog!",
		CogMissing = "This wheel is missing its cog. The Cogbearer has it.",
		CogNeeded = "Bring the Gate Cog to this wheel",
		Cog = { Label = "Gate Cog", Take = "Pick Up" },
		WaitRow = "Wait for the water to drain",
		OpenSluice = "Open the inner sluice",
		WaitSquare = "Wait for the town square to drain",
		DefeatWarden = "Defeat the Tide Warden",
		LightBeacon = "Light the Beacon",
		RowDrained = { West = "West Row Has Surfaced!", East = "East Row Has Surfaced!" },
		WardenAwake = "The Tide Warden Awakes!",
		VaultOpen = "The Town Vault Is Open!",
		Freed = "Floodgate Valley Is Free!",
		Crank = {
			Title = "Keeper's Crank",
			Wait = "Drain a row of houses to find the crank",
			Find = "Pick up the spare crank",
			Return = "Bring the crank to the Gatekeeper",
			Label = "Spare Crank",
			Take = "Pick Up",
			Ask = "My spare crank sank with the houses! Drain a row and it will turn up.",
			Remind = "The water is down! Look for a glint between the houses.",
			Thanks = "My crank! I will keep your gates turning, Captain!",
		},
		Boat = {
			Title = "Mend the Stranded Boat",
			Planks = "Find planks for the stranded boat",
			Pull = "Pull the stranded boat off the roof",
			Sliding = "Stand clear of the boat",
			Patch = "Patch the stranded boat",
			Return = "Tell the Boatwright his boat is mended",
			PlankLabel = "Loose Plank",
			Take = "Pick Up",
			Rope = { Action = "Pull Rope", Object = "Stranded Boat" },
			Hull = { Action = "Patch Hull", Object = "Stranded Boat" },
			Ask = "The flood left my boat on a roof! Bring three planks and patch her up.",
			Remind = "Three planks, a good pull and a few nails. She waits in the square!",
			Thanks = "Good as new! Save me a spot in your crew!",
		},
	},
}
