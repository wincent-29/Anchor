-- Perakit layar, sulur haluan, & Livery semua set untuk Tradewind, Sovereign, & kapal ke-5 s.d. ke-7. Dijalankan di mode Edit di Main Game sesudah
-- aset "LowerDeckSet_<set>" (Tradewind & Sovereign) dan / atau "Ship<n>Set_<set>" (Ship5 / Ship6 / Ship7) dimasukkan ke Workspace; yang ada saja yang dirakit. Bukan skrip game. Bentuk: source/ship_sets_merge.py.
-- Menambah Model "<ShipId>" ke folder komponen yang sudah ada (ShipSet.luau & ShipLivery.luau). Kontrak: World/ShipParts.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local ShipAura = require(ReplicatedStorage.Shared.Config.ShipAuraConfig)

-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)
local CENTERS = {
	ironbound = {
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 2.826, -16.717),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 3.669, -21.105),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	navalbrass = {
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 6.707, -4.932),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 8.025, -5.919),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
	},
	gilded = {
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 6.164, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 8.025, -5.61),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 26.455, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 32.542, 8.596),
	},
	marlin = {
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 5.337, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.405, -5.61),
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
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 5.516, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.609, -5.61),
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
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 5.511, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.603, -5.61),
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
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 5.337, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.405, -5.61),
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
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0.003, 5.655, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(-0.001, 6.784, -5.61),
		SailT_Flag = Vector3.new(-0.001, 23.723, 7.208),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.801, -3.181),
		SailV_Flag = Vector3.new(-0.001, 30.423, 8.639),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.781, 8.596),
		ScrollT_Paint = Vector3.new(0, -0.974, 2.136),
		ScrollV_Paint = Vector3.new(0, -0.974, 2.135),
	},
	lion = {
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 5.37, -4.596),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.438, -5.61),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.777, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	bull = {
		LiveryT_Glow = Vector3.new(-0.087, 3.937, -3.443),
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(-0.078, 5.344, -4.596),
		LiveryV_Glow = Vector3.new(-0.123, 4.926, -4.427),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(-0.114, 6.403, -5.61),
		SailT_Flag = Vector3.new(-0.021, 23.697, 7.206),
		SailT_Glow = Vector3.new(0, 24.829, 7.304),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(-0.021, 30.448, 8.636),
		SailV_Glow = Vector3.new(0, 31.687, 8.736),
		SailV_Jib = Vector3.new(-0.67, 27.9, 7.5),
		SailV_Paint = Vector3.new(0, 31.778, 8.596),
		ScrollT_Paint = Vector3.new(0, -1.78, 1.979),
		ScrollV_Paint = Vector3.new(0, -1.781, 1.978),
	},
	lantern = {
		LiveryT_Glow = Vector3.new(0, 3.959, -3.297),
		LiveryT_Hull = Vector3.new(0, 18.865, -9.58),
		LiveryT_Trim = Vector3.new(0, 5.37, -4.596),
		LiveryV_Glow = Vector3.new(0, 4.95, -4.33),
		LiveryV_Hull = Vector3.new(0, 24.435, -11.311),
		LiveryV_Trim = Vector3.new(0, 6.438, -5.61),
		SailT_Flag = Vector3.new(0, 23.56, 7.214),
		SailT_Glow = Vector3.new(0, 24.282, 7.459),
		SailT_Jib = Vector3.new(-0.576, 22, -20.5),
		SailT_Paint = Vector3.new(0, 25.798, -3.181),
		SailV_Flag = Vector3.new(0, 30.26, 8.645),
		SailV_Glow = Vector3.new(0, 31.313, 8.916),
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
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 3.741, -23.96),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
	},
	navalbrass = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 8.482, -10.836),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
	},
	gilded = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 8.344, -10.836),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 36.754, 22.241),
	},
	marlin = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 6.675, -10.836),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
	turtle = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 6.898, -10.836),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
	ram = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 6.89, -10.822),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
	shark = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 6.675, -10.836),
		SailF_Flag = Vector3.new(0.002, 35.611, 21.803),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
	eagle = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0.001, 7.099, -10.836),
		SailF_Flag = Vector3.new(-0.001, 35.722, 21.804),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.926, 22.241),
		ScrollF_Paint = Vector3.new(0, -0.964, 2.133),
	},
	lion = {
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 6.707, -10.836),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
	bull = {
		LiveryF_Glow = Vector3.new(-0.122, 5.278, -9.437),
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(-0.127, 6.702, -10.835),
		SailF_Flag = Vector3.new(-0.021, 35.747, 21.802),
		SailF_Glow = Vector3.new(0, 37.081, 21.906),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.923, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
	lantern = {
		LiveryF_Glow = Vector3.new(0, 5.324, -9.331),
		LiveryF_Hull = Vector3.new(0, 2.165, -9.682),
		LiveryF_Trim = Vector3.new(0, 6.707, -10.836),
		SailF_Flag = Vector3.new(0, 35.56, 21.813),
		SailF_Glow = Vector3.new(0, 36.445, 22.102),
		SailF_Jib = Vector3.new(-0.73, 29.7, 21.73),
		SailF_Paint = Vector3.new(0, 35.922, 22.241),
		ScrollF_Paint = Vector3.new(0, -1.783, 1.976),
	},
}
-- </DATA5>

-- <DATA6> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS6 = {
	ironbound = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 4.089, -27.298),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
	},
	navalbrass = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 9.207, -12.568),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
	},
	gilded = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 8.921, -12.568),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 39.475, 24.203),
	},
	marlin = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 7.213, -12.568),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
	turtle = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 7.454, -12.568),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
	ram = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0.005, 7.446, -12.552),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
	shark = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 7.213, -12.568),
		SailG_Flag = Vector3.new(0.002, 38.564, 22.204),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
	eagle = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0.005, 7.683, -12.568),
		SailG_Flag = Vector3.new(-0.001, 38.672, 22.205),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.565, 24.203),
		ScrollG_Paint = Vector3.new(0, -0.966, 2.126),
	},
	lion = {
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 7.275, -12.568),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
	bull = {
		LiveryG_Glow = Vector3.new(-0.155, 5.735, -11.083),
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(-0.16, 7.232, -12.568),
		SailG_Flag = Vector3.new(-0.021, 38.699, 22.203),
		SailG_Glow = Vector3.new(0, 40.147, 22.309),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
	lantern = {
		LiveryG_Glow = Vector3.new(0, 5.799, -11.096),
		LiveryG_Hull = Vector3.new(0, 2.07, -11.363),
		LiveryG_Trim = Vector3.new(0, 7.275, -12.568),
		SailG_Flag = Vector3.new(0, 38.51, 22.215),
		SailG_Glow = Vector3.new(0, 39.416, 22.525),
		SailG_Jib = Vector3.new(-0.801, 32.15, 23.55),
		SailG_Paint = Vector3.new(0, 38.562, 24.203),
		ScrollG_Paint = Vector3.new(0, -1.782, 1.976),
	},
}
-- </DATA6>

-- <DATA7> (ditulis source/ship_export.py, jangan diubah tangan)
local CENTERS7 = {
	ironbound = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 4.774, -30.85),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
	},
	navalbrass = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 10.303, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
	},
	gilded = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 9.868, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 42.73, 28.092),
	},
	marlin = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 8.12, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
	turtle = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 8.38, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
	ram = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 8.371, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
	shark = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 8.12, -9.238),
		SailH_Flag = Vector3.new(0.002, 41.814, 30.069),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
	eagle = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0.012, 8.636, -9.238),
		SailH_Flag = Vector3.new(-0.001, 41.922, 30.069),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.711, 28.092),
		ScrollH_Paint = Vector3.new(0, -0.969, 2.122),
	},
	lion = {
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 8.182, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
	bull = {
		LiveryH_Glow = Vector3.new(0.182, 6.073, -11.04),
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0.19, 8.211, -9.238),
		SailH_Flag = Vector3.new(-0.021, 41.949, 30.067),
		SailH_Glow = Vector3.new(0, 43.55, 30.18),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.708, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
	lantern = {
		LiveryH_Glow = Vector3.new(0, 6.603, -11.234),
		LiveryH_Hull = Vector3.new(0, 3.768, -9.338),
		LiveryH_Trim = Vector3.new(0, 8.182, -9.238),
		SailH_Flag = Vector3.new(0, 41.76, 30.083),
		SailH_Glow = Vector3.new(0, 42.609, 30.42),
		SailH_Jib = Vector3.new(-0.897, 34.9, 27.58),
		SailH_Paint = Vector3.new(0, 41.707, 28.092),
		ScrollH_Paint = Vector3.new(0, -1.782, 1.977),
	},
}
-- </DATA7>

-- Asset = ID model LowerDeckSet; Ship<n>Asset = ID model Ship<n>Set (diisi sesudah diunggah). Figurehead: patungnya disalin dari kapal awal, sulurnya khusus kapal ini. Tint = sama dengan ShipLivery.luau.
local SETS = {
	bull = {
		Asset = "82352947916346",
		Ship5Asset = "114198214020072",
		Ship6Asset = "99877314989716",
		Ship7Asset = "76788291317828",
		Sail = "EmberBullSail",
		Livery = "EmberBullLivery",
		Figurehead = "EmberBullFigurehead",
		Aura = "Ember",
	},
	lantern = {
		Asset = "122753401701267",
		Ship5Asset = "139165803706866",
		Ship6Asset = "135307714841279",
		Ship7Asset = "133613845573413",
		Sail = "LanternMaidenSail",
		Livery = "LanternMaidenLivery",
		Figurehead = "LanternMaidenFigurehead",
		Aura = "Lantern",
	},
	ironbound = {
		Asset = "83626113702569",
		Ship5Asset = "139624890047940",
		Ship6Asset = "121381785641086",
		Ship7Asset = "102266488544927",
		Sail = "ReinforcedSail",
		Livery = "IronboundLivery",
		Tint = Color3.fromRGB(215, 175, 135),
	},
	navalbrass = {
		Asset = "102034559692609",
		Ship5Asset = "139100037319017",
		Ship6Asset = "93325132600992",
		Ship7Asset = "103585379018437",
		Sail = "NavalSail",
		Livery = "NavalBrassLivery",
	},
	gilded = {
		Asset = "90862559631552",
		Ship5Asset = "126799786931194",
		Ship6Asset = "139856513276430",
		Ship7Asset = "97198890846543",
		Sail = "GildedSail",
		Livery = "GildedLivery",
	},
	marlin = {
		Asset = "92384121301155",
		Ship5Asset = "73393433761546",
		Ship6Asset = "98917294716572",
		Ship7Asset = "117869691237822",
		Sail = "MarlinSail",
		Livery = "MarlinLivery",
		Figurehead = "MarlinFigurehead",
		Tint = Color3.fromRGB(235, 200, 165),
	},
	turtle = {
		Asset = "73387147924503",
		Ship5Asset = "108003119763956",
		Ship6Asset = "90395313258906",
		Ship7Asset = "124930770326998",
		Sail = "IronshellSail",
		Livery = "IronshellLivery",
		Figurehead = "IronshellFigurehead",
	},
	ram = {
		Asset = "140053775338503",
		Ship5Asset = "117418133305941",
		Ship6Asset = "102306924255831",
		Ship7Asset = "137950256810670",
		Sail = "RamhornSail",
		Livery = "RamhornLivery",
		Figurehead = "RamhornFigurehead",
	},
	shark = {
		Asset = "119046316384456",
		Ship5Asset = "125101508579027",
		Ship6Asset = "137865267597964",
		Ship7Asset = "95123442092654",
		Sail = "ReefsharkSail",
		Livery = "ReefsharkLivery",
		Figurehead = "ReefsharkFigurehead",
	},
	eagle = {
		Asset = "114206287983982",
		Ship5Asset = "87466755938072",
		Ship6Asset = "98210569680228",
		Ship7Asset = "70443493152230",
		Sail = "SeaEagleSail",
		Livery = "SeaEagleLivery",
		Figurehead = "SeaEagleFigurehead",
	},
	lion = {
		Asset = "91399294159533",
		Ship5Asset = "103466280119343",
		Ship6Asset = "71143241683518",
		Ship7Asset = "96951309059444",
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

-- Bagian menyala (<Bagian>_Glow, tanpa tekstur) -> Neon ber-Tag "ShipGlow". Warna, denyut, partikel, & lampunya: Config.ShipAura.
local function setGlow(part: MeshPart, aura: string, slot: string, center: Vector3)
	part.Material = Enum.Material.Neon
	part.Color = ShipAura.Auras[aura].Color
	part.CastShadow = false
	part:SetAttribute("Aura", aura)
	part:SetAttribute("Slot", slot)
	part:SetAttribute("Center", center) -- pusat mesh relatif titik asal komponen
	part:AddTag("ShipGlow")
end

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
		if name:match("_Glow$") then
			setGlow(part, info.Aura, if name:match("^Sail") then "Sail" else "Livery", source.Centers[set][name])
		end
		if name:match("_Flag$") or name:match("_Jib$") then
			part.CastShadow = false -- kain tipis membayangi dirinya sendiri
		end
		return part
	end
	for key, shipId in source.Ships do
		local sail = { mesh(`Sail{key}_Paint`), mesh(`Sail{key}_Flag`), mesh(`Sail{key}_Jib`) }
		local livery = { mesh(`Livery{key}_Hull`, "LiveryHull"), mesh(`Livery{key}_Trim`, "LiveryTrim") }
		if info.Aura then
			table.insert(sail, mesh(`Sail{key}_Glow`))
			table.insert(livery, mesh(`Livery{key}_Glow`, "LiveryGlow"))
		end
		install(info.Sail, shipId, sail)
		install(info.Livery, shipId, livery)
		if info.Figurehead then
			local starter = components[info.Figurehead].StarterShip
			local parts = {}
			for _, name in { "Figurehead_Paint", "Figurehead_Glow" } do
				local statue = starter:FindFirstChild(name)
				if statue then
					local copy = statue:Clone()
					copy.CFrame = starter:GetPivot():ToObjectSpace(statue.CFrame)
					table.insert(parts, copy)
				end
			end
			table.insert(parts, mesh(`Scroll{key}_Paint`))
			install(info.Figurehead, shipId, parts)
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
