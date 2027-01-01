-- Perakit layar, sulur haluan, & Livery semua set untuk Tradewind, Sovereign, & kapal ke-5 s.d. ke-7. Dijalankan di mode Edit di Main Game sesudah
-- aset "LowerDeckSet_<set>" (Tradewind & Sovereign) dan / atau "Ship<n>Set_<set>" (Ship5 / Ship6 / Ship7) dimasukkan ke Workspace; yang ada saja yang dirakit. Bukan skrip game. Bentuk: source/ship_sets_merge.py.
-- Menambah Model "<ShipId>" ke folder komponen yang sudah ada (ShipSet.luau & ShipLivery.luau). Kontrak: World/ShipParts.

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)
local CENTERS = {
	ironbound = {
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 2.574, -16.689),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 3.089, -21.075),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	navalbrass = {
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 6.703, -4.905),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 8.023, -5.917),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	gilded = {
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 6.16, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 8.023, -5.591),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 26.455, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 32.542, 8.596),
	},
	marlin = {
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 5.333, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 6.403, -5.591),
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
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 5.512, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 6.607, -5.591),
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
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 5.507, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 6.601, -5.591),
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
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 5.333, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 6.403, -5.591),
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
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0.004, 5.651, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(-0.001, 6.782, -5.591),
		SailT_Flag = Vector3.new(-0.001, 23.723, 7.208),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.801, -3.181),
		SailV_Flag = Vector3.new(-0.001, 30.423, 8.639),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.781, 8.596),
		ScrollT_Paint = Vector3.new(0, -0.973, 2.136),
		ScrollV_Paint = Vector3.new(0, -0.973, 2.137),
	},
	lion = {
		LiveryT_Hull = Vector3.new(0, 18.475, -9.597),
		LiveryT_Trim = Vector3.new(0, 5.365, -4.563),
		LiveryV_Hull = Vector3.new(0, 23.475, -11.147),
		LiveryV_Trim = Vector3.new(0, 6.436, -5.591),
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
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 2.783, -20.288),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
	},
	navalbrass = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 8.511, -7.21),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
	},
	gilded = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 8.373, -7.197),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 36.754, 21.261),
	},
	marlin = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 6.704, -7.197),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.78, 1.979),
	},
	turtle = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 6.926, -7.197),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.78, 1.979),
	},
	ram = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 6.919, -7.197),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.78, 1.979),
	},
	shark = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 6.704, -7.197),
		SailF_Flag = Vector3.new(0.002, 35.611, 19.563),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.78, 1.979),
	},
	eagle = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0.003, 7.128, -7.197),
		SailF_Flag = Vector3.new(-0.001, 35.722, 19.564),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.926, 21.261),
		ScrollF_Paint = Vector3.new(0, -0.969, 2.135),
	},
	lion = {
		LiveryF_Hull = Vector3.new(0, 0.495, -6.302),
		LiveryF_Trim = Vector3.new(0, 6.736, -7.197),
		SailF_Flag = Vector3.new(0, 35.56, 19.573),
		SailF_Jib = Vector3.new(-0.73, 29.7, 20.75),
		SailF_Paint = Vector3.new(0, 35.922, 21.261),
		ScrollF_Paint = Vector3.new(0, -1.78, 1.979),
	},
}
-- </DATA5>

-- <DATA6> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS6 = {
	ironbound = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 3.005, -23.189),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
	},
	navalbrass = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 9.237, -8.51),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
	},
	gilded = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 8.95, -8.51),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 39.479, 22.903),
	},
	marlin = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 7.242, -8.51),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.78, 1.978),
	},
	turtle = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 7.483, -8.51),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.78, 1.978),
	},
	ram = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 7.475, -8.501),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.78, 1.978),
	},
	shark = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 7.242, -8.51),
		SailG_Flag = Vector3.new(0.002, 38.564, 19.555),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.78, 1.978),
	},
	eagle = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0.004, 7.712, -8.51),
		SailG_Flag = Vector3.new(-0.001, 38.672, 19.555),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.569, 22.903),
		ScrollG_Paint = Vector3.new(0, -0.975, 2.125),
	},
	lion = {
		LiveryG_Hull = Vector3.new(0, 0.195, -7.566),
		LiveryG_Trim = Vector3.new(0, 7.304, -8.51),
		SailG_Flag = Vector3.new(0, 38.51, 19.565),
		SailG_Jib = Vector3.new(-0.801, 32.15, 22.25),
		SailG_Paint = Vector3.new(0, 38.565, 22.903),
		ScrollG_Paint = Vector3.new(0, -1.78, 1.978),
	},
}
-- </DATA6>

-- <DATA7> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS7 = {
	ironbound = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 3.297, -26.811),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
	},
	navalbrass = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 10.313, -5.199),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
	},
	gilded = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 9.879, -5.199),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 42.73, 26.762),
	},
	marlin = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.131, -5.199),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	turtle = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.391, -5.199),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	ram = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.382, -5.199),
		SailH_Flag = Vector3.new(0, 41.76, 27.418),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	shark = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.131, -5.199),
		SailH_Flag = Vector3.new(0.002, 41.814, 27.404),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.707, 26.762),
		ScrollH_Paint = Vector3.new(0, -1.778, 1.981),
	},
	eagle = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0.004, 8.647, -5.199),
		SailH_Flag = Vector3.new(-0.001, 41.922, 27.404),
		SailH_Jib = Vector3.new(-0.897, 34.9, 26.25),
		SailH_Paint = Vector3.new(0, 41.711, 26.762),
		ScrollH_Paint = Vector3.new(0, -0.974, 2.12),
	},
	lion = {
		LiveryH_Hull = Vector3.new(0, 1.248, -5.338),
		LiveryH_Trim = Vector3.new(0, 8.193, -5.199),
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
		Asset = "77648730103322",
		Ship5Asset = "127781919195113",
		Ship6Asset = "123477365074913",
		Ship7Asset = "99562529894307",
		Sail = "ReinforcedSail",
		Livery = "IronboundLivery",
		Tint = Color3.fromRGB(215, 175, 135),
	},
	navalbrass = {
		Asset = "70429132477094",
		Ship5Asset = "89367647440949",
		Ship6Asset = "84407485726587",
		Ship7Asset = "103215381179205",
		Sail = "NavalSail",
		Livery = "NavalBrassLivery",
	},
	gilded = {
		Asset = "111321298373416",
		Ship5Asset = "75340780909681",
		Ship6Asset = "86479096038444",
		Ship7Asset = "78013500676649",
		Sail = "GildedSail",
		Livery = "GildedLivery",
	},
	marlin = {
		Asset = "129438640007005",
		Ship5Asset = "92541022232946",
		Ship6Asset = "98846960492875",
		Ship7Asset = "124430857795857",
		Sail = "MarlinSail",
		Livery = "MarlinLivery",
		Figurehead = "MarlinFigurehead",
		Tint = Color3.fromRGB(235, 200, 165),
	},
	turtle = {
		Asset = "72449117760211",
		Ship5Asset = "88819333587659",
		Ship6Asset = "77218215031458",
		Ship7Asset = "139294752957502",
		Sail = "IronshellSail",
		Livery = "IronshellLivery",
		Figurehead = "IronshellFigurehead",
	},
	ram = {
		Asset = "109782677197800",
		Ship5Asset = "91526427165594",
		Ship6Asset = "89944447096980",
		Ship7Asset = "102124926422855",
		Sail = "RamhornSail",
		Livery = "RamhornLivery",
		Figurehead = "RamhornFigurehead",
	},
	shark = {
		Asset = "81554803323486",
		Ship5Asset = "94921595183539",
		Ship6Asset = "131229926186810",
		Ship7Asset = "104689981739788",
		Sail = "ReefsharkSail",
		Livery = "ReefsharkLivery",
		Figurehead = "ReefsharkFigurehead",
	},
	eagle = {
		Asset = "98507561710211",
		Ship5Asset = "110322875876656",
		Ship6Asset = "102024542604386",
		Ship7Asset = "87317342817693",
		Sail = "SeaEagleSail",
		Livery = "SeaEagleLivery",
		Figurehead = "SeaEagleFigurehead",
	},
	lion = {
		Asset = "88175743572600",
		Ship5Asset = "75042884357574",
		Ship6Asset = "98482029689566",
		Ship7Asset = "128963294223052",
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
