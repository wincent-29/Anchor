-- Perakit layar, sulur haluan, & Livery semua set untuk Tradewind, Sovereign, & kapal ke-5 s.d. ke-7. Dijalankan di mode Edit di Main Game sesudah
-- aset "LowerDeckSet_<set>" (Tradewind & Sovereign) dan / atau "Ship<n>Set_<set>" (Ship5 / Ship6 / Ship7) dimasukkan ke Workspace; yang ada saja yang dirakit. Bukan skrip game. Bentuk: source/ship_sets_merge.py.
-- Menambah Model "<ShipId>" ke folder komponen yang sudah ada (ShipSet.luau & ShipLivery.luau). Kontrak: World/ShipParts.

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)
local CENTERS = {
	ironbound = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 3.442, -16.742),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 4.299, -21.113),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	navalbrass = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 6.708, -4.955),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 8.024, -5.886),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	gilded = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 6.165, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 8.024, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 26.455, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 32.542, 8.596),
	},
	marlin = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.338, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.404, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	turtle = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.517, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.607, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	ram = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.512, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.601, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	shark = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.338, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.404, -5.601),
		SailT_Flag = Vector3.new(0.002, 23.594, 7.208),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0.002, 30.313, 8.638),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	eagle = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0.004, 5.656, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(-0.001, 6.782, -5.601),
		SailT_Flag = Vector3.new(-0.001, 23.723, 7.208),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.801, -3.181),
		SailV_Flag = Vector3.new(-0.001, 30.423, 8.639),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.781, 8.596),
		ScrollT_Paint = Vector3.new(0, -0.974, 2.133),
		ScrollV_Paint = Vector3.new(0, -0.972, 2.131),
	},
	lion = {
		LiveryT_Hull = Vector3.new(0, 19.975, -9.519),
		LiveryT_Trim = Vector3.new(0, 5.37, -4.642),
		LiveryV_Hull = Vector3.new(0, 25.575, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.436, -5.601),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
}
-- </DATA>

-- <DATA5> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS5 = {
	ironbound = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 4.571, -20.46),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
	},
	navalbrass = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 8.482, -7.28),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
	},
	gilded = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 8.344, -7.28),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 36.754, 21.261),
	},
	marlin = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 6.675, -7.28),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.779, 1.98),
	},
	turtle = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 6.898, -7.28),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.779, 1.98),
	},
	ram = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 6.89, -7.256),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.779, 1.98),
	},
	shark = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 6.675, -7.28),
		SailF_Flag = Vector3.new(0.002, 35.611, 19.563),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.779, 1.98),
	},
	eagle = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0.003, 7.099, -7.279),
		SailF_Flag = Vector3.new(-0.001, 35.722, 19.564),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.926, 21.261),
		ScrollF_Paint = Vector3.new(0, -0.97, 2.125),
	},
	lion = {
		LiveryF_Hull = Vector3.new(0, 3.645, -6.403),
		LiveryF_Trim = Vector3.new(0, 6.707, -7.279),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.779, 1.98),
	},
}
-- </DATA5>

-- <DATA6> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS6 = {
	ironbound = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 5.062, -23.298),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
	},
	navalbrass = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 9.207, -8.499),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
	},
	gilded = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 8.921, -8.499),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 39.479, 22.903),
	},
	marlin = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 7.213, -8.499),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.781, 1.978),
	},
	turtle = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 7.454, -8.499),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.781, 1.978),
	},
	ram = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 7.446, -8.473),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.781, 1.978),
	},
	shark = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 7.213, -8.499),
		SailG_Flag = Vector3.new(0.002, 38.564, 19.555),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.781, 1.978),
	},
	eagle = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0.002, 7.683, -8.499),
		SailG_Flag = Vector3.new(-0.001, 38.672, 19.555),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.569, 22.903),
		ScrollG_Paint = Vector3.new(0, -0.978, 2.109),
	},
	lion = {
		LiveryG_Hull = Vector3.new(0, 3.795, -7.516),
		LiveryG_Trim = Vector3.new(0, 7.275, -8.499),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.781, 1.978),
	},
}
-- </DATA6>

-- <DATA7> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS7 = {
	ironbound = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 5.808, -26.85),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
	},
	navalbrass = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 10.303, -5.238),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
	},
	gilded = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 9.868, -5.238),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 42.73, 26.762),
	},
	marlin = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.12, -5.238),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	turtle = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.38, -5.238),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	ram = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.371, -5.238),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	shark = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.12, -5.238),
		SailH_Flag = Vector3.new(0.002, 41.814, 27.404),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	eagle = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0.003, 8.636, -5.238),
		SailH_Flag = Vector3.new(-0.001, 41.922, 27.404),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.711, 26.762),
		ScrollH_Paint = Vector3.new(0, -0.972, 2.105),
	},
	lion = {
		LiveryH_Hull = Vector3.new(0, 5.598, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.182, -5.238),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
}
-- </DATA7>

-- Asset = ID model LowerDeckSet; Ship<n>Asset = ID model Ship<n>Set (diisi sesudah diunggah). Figurehead: patungnya disalin dari kapal awal, sulurnya khusus kapal ini. Tint = sama dengan ShipLivery.luau.
local SETS = {
	ironbound = {
		Asset = "128676498318266",
		Ship5Asset = "123759096903312",
		Ship6Asset = "84664145984811",
		Ship7Asset = "78112662714859",
		Sail = "ReinforcedSail",
		Livery = "IronboundLivery",
		Tint = Color3.fromRGB(215, 175, 135),
	},
	navalbrass = {
		Asset = "93793386947484",
		Ship5Asset = "76639558201834",
		Ship6Asset = "125163929853243",
		Ship7Asset = "114897922008677",
		Sail = "NavalSail",
		Livery = "NavalBrassLivery",
	},
	gilded = {
		Asset = "73406678131831",
		Ship5Asset = "80201335015722",
		Ship6Asset = "90071000534171",
		Ship7Asset = "119964015770531",
		Sail = "GildedSail",
		Livery = "GildedLivery",
	},
	marlin = {
		Asset = "140365431600329",
		Ship5Asset = "109547497570421",
		Ship6Asset = "120803458466996",
		Ship7Asset = "126646856926203",
		Sail = "MarlinSail",
		Livery = "MarlinLivery",
		Figurehead = "MarlinFigurehead",
		Tint = Color3.fromRGB(235, 200, 165),
	},
	turtle = {
		Asset = "105677316934349",
		Ship5Asset = "101103774468073",
		Ship6Asset = "95088528807384",
		Ship7Asset = "113861013232771",
		Sail = "IronshellSail",
		Livery = "IronshellLivery",
		Figurehead = "IronshellFigurehead",
	},
	ram = {
		Asset = "104146042393734",
		Ship5Asset = "102247630038716",
		Ship6Asset = "80941899146545",
		Ship7Asset = "117647297016580",
		Sail = "RamhornSail",
		Livery = "RamhornLivery",
		Figurehead = "RamhornFigurehead",
	},
	shark = {
		Asset = "130809702378428",
		Ship5Asset = "109075442222215",
		Ship6Asset = "138823158073889",
		Ship7Asset = "97600667329149",
		Sail = "ReefsharkSail",
		Livery = "ReefsharkLivery",
		Figurehead = "ReefsharkFigurehead",
	},
	eagle = {
		Asset = "114721488276531",
		Ship5Asset = "82614298243194",
		Ship6Asset = "86732388106262",
		Ship7Asset = "112142470381737",
		Sail = "SeaEagleSail",
		Livery = "SeaEagleLivery",
		Figurehead = "SeaEagleFigurehead",
	},
	lion = {
		Asset = "123114182503026",
		Ship5Asset = "103222952415656",
		Ship6Asset = "126893770759480",
		Ship7Asset = "129135248754850",
		Sail = "LionheartSail",
		Livery = "LionheartLivery",
		Figurehead = "LionheartFigurehead",
	},
}
-- Satu baris = satu jenis berkas kit: awalan namanya di Workspace, pusat mesh, & kapal menurut huruf mesh-nya.
local KITS = {
	{ Prefix = "LowerDeckSet", Centers = CENTERS, Ships = { T = "Tradewind", V = "Sovereign" } },
	{ Prefix = "Ship5Set", Centers = CENTERS5, Ships = { F = "Ship5" } },
	{ Prefix = "Ship6Set", Centers = CENTERS6, Ships = { G = "Ship6" } },
	{ Prefix = "Ship7Set", Centers = CENTERS7, Ships = { H = "Ship7" } },
}
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat

local components = ServerStorage.Assets.ShipComponents

-- Model berpivot di titik slot, menggantikan versi lamanya di folder komponen.
local function install(folderName: string, shipId: string, parts: { BasePart })
	local folder = assert(components:FindFirstChild(folderName), folderName)
	local old = folder:FindFirstChild(shipId)
	if old then
		old:Destroy()
	end
	local model = Instance.new("Model")
	model.Name = shipId
	for _, part in parts do
		part.Parent = model
	end
	parts[1].PivotOffset = parts[1].CFrame:Inverse()
	model.PrimaryPart = parts[1]
	model.Parent = folder
end

local function assemble(
	source: { Prefix: string, Centers: { [string]: any }, Ships: { [string]: string } },
	set: string
)
	local info = SETS[set]
	local kit = workspace:FindFirstChild(`{source.Prefix}_{set}`)
	if not kit then
		return
	end
	local function mesh(name: string, rename: string?): MeshPart
		local part = assert(kit:FindFirstChild(name, true), name):Clone() :: MeshPart
		part.Name = rename or name
		part.CFrame = CFrame.new(source.Centers[set][name]) * FLIP
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Massless = true
		part.Anchored = false
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		if surface then
			surface.MetalnessMap = "" -- importir mengisinya putih; sesudahnya tekstur butuh ±1-5 menit untuk muncul (BUG-012)
			if name:match("_Trim$") and info.Tint then
				surface.Color = info.Tint
			end
		end
		if name:match("_Flag$") or name:match("_Jib$") then
			part.CastShadow = false -- kain tipis membayangi dirinya sendiri
		end
		return part
	end
	for key, shipId in source.Ships do
		install(info.Sail, shipId, { mesh(`Sail{key}_Paint`), mesh(`Sail{key}_Flag`), mesh(`Sail{key}_Jib`) })
		install(info.Livery, shipId, { mesh(`Livery{key}_Hull`, "LiveryHull"), mesh(`Livery{key}_Trim`, "LiveryTrim") })
		if info.Figurehead then
			local starter = components[info.Figurehead].StarterShip
			local statue = starter.Figurehead_Paint:Clone()
			statue.CFrame = starter:GetPivot():ToObjectSpace(statue.CFrame)
			install(info.Figurehead, shipId, { statue, mesh(`Scroll{key}_Paint`) })
		end
	end
	kit:Destroy()
end

for _, source in KITS do
	for set in SETS do
		assemble(source, set)
	end
end
ChangeHistoryService:SetWaypoint("Pasang set kapal berdek bawah")
