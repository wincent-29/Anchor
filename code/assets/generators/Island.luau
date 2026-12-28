-- Perakit model pulau (semua pulau ber-Plan). Dijalankan di mode Edit pada Main Game, sesudah aset hasil
-- source/island_model.py dimasukkan ke Workspace dengan nama "IslandKit". Ganti PREFAB dulu.
-- Bukan skrip game. Hasil: ServerStorage.Assets["Island_<PREFAB>"] (titik asal = pusat permukaan tanah pulau) -> World/IslandLayout.
-- Mesh hanya tampilan; kolisi tetap balok Plan. Tekstur: ID yang sudah diunggah (Asset_Pipeline bagian D).

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local PREFAB = "T3_PinewatchFort"
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Pusat mesh lantai pasir dari titik asal pulau (angka ANCHOR_CENTER yang dicetak island_model.py); mesh lain mengikutinya.
local ANCHOR = "Ground_Sand"
local ANCHOR_CENTERS = {
	T1_Palms = Vector3.new(0.014, -0.59, -0.322),
	T1_MossyHollow = Vector3.new(-0.621, -0.59, 0.636),
	T1_OldCampsite = Vector3.new(-0.5, -0.59, 0),
	T1_VerdantGorge = Vector3.new(-0.069, -0.59, -0.162),
	T1_AmberMeadow = Vector3.new(-0.002, -0.59, -0.353),
	T1_MistyPines = Vector3.new(-0.5, -0.59, 0.045),
	T2_ShipbreakerYard = Vector3.new(0, -0.59, 0),
	T2_Outpost = Vector3.new(0, -0.59, -0.293),
	T2_Lighthouse = Vector3.new(0, -0.59, 0),
	T2_Harbor = Vector3.new(-9.315, -0.59, -7.675),
	T2_SailorsRest = Vector3.new(0, -0.59, 0.448),
	T2_SmugglersDen = Vector3.new(-0.3, -0.59, 0),
	T3_CorsairsHollow = Vector3.new(-13.292, -0.59, 2.577),
	T3_TimberfallChute = Vector3.new(-9.358, -0.59, -9.403),
	T3_FloodgateValley = Vector3.new(19.879, -0.59, -12.945),
	T3_PinewatchFort = Vector3.new(-15.271, -0.59, -13.041),
	DS1_SignalCove = Vector3.new(-3.722, -0.59, 0.463),
	DS2_Havenbrook = Vector3.new(-13.79, -0.59, -11.419),
	DS3_RedtideHold = Vector3.new(5.559, -0.59, -3.224),
}

-- { Color, Normal, Roughness, Tint }
local TEXTURES = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(255, 248, 234) }, -- hangat, sama dengan Lobby
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(214, 208, 196) },
	Grass = { 96724590523996, 108198770368489, 102565049097012 },
	Sand = { 107473163571743, 85268349853635, 118798683037709 }, -- Beach_*: pasir tanpa riak (riak di sisi tegak terbaca kayu)
	Bark = { 108308676190901, 75960553778234, 119303606450232 },
	Fronds = { 84604243429934, 117159273647315, 123081844929184 },
}
-- Tema pulau; sama dengan THEMES di source/island_model.py. Yang tidak ditulis memakai TEXTURES.
local MISTY_FOREST = {
	-- Hutan Berkabut: batu berlumut (Fortress), kulit kayu AO_CanopyTree, semuanya lebih gelap
	Rock = { 93553574792889, 94969937811970, 114637141570340, Color3.fromRGB(250, 255, 255) },
	RockDark = { 93553574792889, 94969937811970, 114637141570340, Color3.fromRGB(194, 204, 204) },
	Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(204, 204, 184) },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(214, 209, 199) },
	Bark = { 99688564306332, 77187807015695, 85844579319027, Color3.fromRGB(158, 153, 148) },
	-- Kain tenda (Cloth milik Crew Hall), hanya dipakai Old Campsite
	Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(204, 199, 179) },
}
-- Bog: Hutan Berkabut + kayu raksasa berlumut, genangan, dan tirai lumut (source/island_extra_MossyHollow.py)
local BOG = table.clone(MISTY_FOREST) :: any
BOG.Bark = { 73177418420307, 89434926120843, 129717197700287 }
BOG.Moss = BOG.Bark -- tekstur Moss sendiri (117500217081305) tetap putih di Studio 2026-12-24
BOG.Water = { 75189364254085, 111904985487310, 80966154659108, Color3.fromRGB(77, 112, 92) }
BOG.BogLeaf = { 117785113964859, 81853902825484, 86118941646802 }
-- Hutan Berkabut + kayu kapal bekas: lambung ShipWood, bangunan DockWood, besi ShipTrim
local SHIPBREAKER = table.clone(MISTY_FOREST) :: any
SHIPBREAKER.Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(153, 148, 140) }
SHIPBREAKER.Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(184, 184, 173) }
SHIPBREAKER.Metal = { 83976892562476, 132283017273721, 89475162174147 }
-- Hutan Berkabut + tugu haluan kapal, nisan, dan batu potong berlumut Sailor's Rest
local SAILORS_REST = table.clone(MISTY_FOREST) :: any
SAILORS_REST.Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(204, 194, 179) }
SAILORS_REST.Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(179, 176, 166) }
SAILORS_REST.Metal = { 83976892562476, 132283017273721, 89475162174147 }
SAILORS_REST.Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(199, 204, 209) }
SAILORS_REST.Stone = { 74412221876109, 130460157238761, 76207623297561, Color3.fromRGB(204, 212, 209) }
SAILORS_REST.Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(117, 102, 84) }
SAILORS_REST.Black = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(51, 54, 54) } -- goresan di nisan
-- Pine Forest: batu abu netral (tint biru dari Blender jadi biru tua di cahaya game), rumput hijau dingin; Bark = ranting sarang camar
local PINE_FOREST = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(222, 222, 228) },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(186, 186, 192) },
	Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(219, 204, 250) },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(230, 235, 240) },
	Bark = { 99688564306332, 77187807015695, 85844579319027, Color3.fromRGB(219, 204, 189) },
}
-- Pine Forest + bangunan Raider Outpost: kayu DockWood, papan lambung ShipWood, besi ShipTrim, kain Cloth (putih kotor; hitam = bendera)
local OUTPOST = table.clone(PINE_FOREST) :: any
OUTPOST.Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(189, 184, 179) }
OUTPOST.Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(179, 173, 168) }
OUTPOST.Metal = { 83976892562476, 132283017273721, 89475162174147 }
OUTPOST.Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(189, 196, 224) }
OUTPOST.Black = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(51, 51, 59) }
-- Birch Meadow: rumput keemasan (AmberGrass), batu abu hangat
local BIRCH_MEADOW = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(237, 237, 240) },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(217, 214, 214) },
	Grass = { 103007384455553, 108198770368489, 102565049097012 },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(245, 242, 242) },
}
-- Birch Meadow + bangunan Lighthouse Point: plester kusam, pita merah pudar, batu potong FortStone bersih, kayu pucat, tanah kebun
local LIGHTHOUSE = table.clone(BIRCH_MEADOW) :: any
LIGHTHOUSE.Bark = { 99688564306332, 77187807015695, 85844579319027, Color3.fromRGB(219, 209, 194) }
LIGHTHOUSE.Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(204, 199, 189) }
LIGHTHOUSE.Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(199, 191, 179) }
LIGHTHOUSE.Metal = { 83976892562476, 132283017273721, 89475162174147 }
LIGHTHOUSE.Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(204, 204, 204) }
LIGHTHOUSE.Plaster = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(237, 232, 219) }
LIGHTHOUSE.Band = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(158, 78, 58) }
LIGHTHOUSE.Stone = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(235, 227, 212) }
LIGHTHOUSE.Bronze = { 83976892562476, 132283017273721, 89475162174147, Color3.fromRGB(150, 98, 48) }
LIGHTHOUSE.Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(102, 82, 64) }
-- Tropis Cerah (batu, rumput, pasir bawaan) + kapal setengah jadi, derek, sulur tebing, dan air terjun Corsair's Hollow
local HOLLOW = {
	Hull = { 115498328995728, 129307630817672, 93618611629057 },
	Wood = { 91833775971644, 129307630817672, 93618611629057 },
	Metal = { 83976892562476, 132283017273721, 89475162174147 },
	Canvas = { 138852876533107, 89139362194766, 70922601298277 },
	Water = { 75189364254085, 111904985487310, 80966154659108, Color3.fromRGB(190, 225, 235) },
	Foliage = { 76332342726409, 103939311042935, 90308220855825 }, -- sulur Fortress (FortFoliage)
}
-- Tropis Cerah (batu, rumput, pasir bawaan) + dermaga, kapal curian (cokelat, merah), kapal & tumbuhan laut Drowned
local HARBOR = {
	Dock = { 91833775971644, 129307630817672, 93618611629057 },
	Timber = { 115498328995728, 129307630817672, 93618611629057 },
	RedWood = { 108328895161471, 129307630817672, 93618611629057 },
	Hull = { 119585869146742, 129307630817672, 93618611629057 },
	Trim = { 138833383718620, 138445348759309, 98385317528844 },
	Sea = { 73355448910263, 90822357689244, 80677899081562 },
	Stone = { 74412221876109, 130460157238761, 76207623297561 },
	Paving = { 116708569895260, 72140779757869, 90181298755941 },
	Plaster = { 132706073220568, 118442746912471, 86030120682443 },
}
-- Ngarai Hijau (= Verdant Gorge) + papan kapal bekas, besi, dan layar putih kotor Smuggler's Den
local SMUGGLERS = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(250, 237, 230) },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(189, 176, 168) },
	Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(255, 255, 219) },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(237, 237, 245) },
	Bark = { 99688564306332, 77187807015695, 85844579319027 },
	Cliff = { 137391863075190, 104044498725857, 114637141570340 },
	CliffDark = { 137391863075190, 104044498725857, 114637141570340, Color3.fromRGB(214, 199, 186) },
	Water = { 75189364254085, 111904985487310, 80966154659108, Color3.fromRGB(148, 179, 173) },
	GorgeLeaf = { 90838497689267, 131538109594834, 73985897427091 },
	Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(194, 184, 173) },
	Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(194, 184, 171) },
	Metal = { 83976892562476, 132283017273721, 89475162174147 },
	Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(224, 237, 255) },
	Black = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(51, 51, 59) },
}
-- Hutan Redwood: batu cokelat kelabu hangat, jalan tanah merah; Bark = RedwoodBark, Signal = cat kuning tuas & pasak Timberfall Chute
local REDWOOD_FOREST = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(245, 230, 219) },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(189, 171, 161) },
	Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(219, 214, 179) },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(247, 237, 224) },
	Bark = { 71737177107241, 113057998837864, 109624157247358 },
	Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(214, 184, 163) },
	Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(204, 179, 158) },
	Metal = { 83976892562476, 132283017273721, 89475162174147 },
	Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(204, 194, 173) },
	Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(168, 115, 87) },
	Signal = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(255, 204, 77) },
}
-- Ngarai Hijau + desa terendam Floodgate Valley: batu potong & lantai berlumut, plester, genteng merah kusam, lumpur dasar danau
local FLOODGATE = {
	Rock = { 137391863075190, 104044498725857, 114637141570340, Color3.fromRGB(240, 240, 224) },
	TownRock = { 137391863075190, 104044498725857, 114637141570340, Color3.fromRGB(178, 174, 158) },
	RockDark = { 137391863075190, 104044498725857, 114637141570340, Color3.fromRGB(194, 186, 173) },
	Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(255, 255, 219) },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(237, 237, 245) },
	Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(184, 173, 161) },
	Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(189, 178, 168) },
	Metal = { 83976892562476, 132283017273721, 89475162174147 },
	Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(209, 224, 250) },
	Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(158, 133, 102) },
	Mud = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(143, 138, 107) },
	Kelp = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(76, 107, 56) },
	Signal = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(255, 204, 76) },
	Stone = { 74412221876109, 130460157238761, 76207623297561 },
	StoneDark = { 74412221876109, 130460157238761, 76207623297561, Color3.fromRGB(235, 240, 235) },
	Paving = { 116708569895260, 72140779757869, 90181298755941, Color3.fromRGB(225, 225, 215) },
	Plaster = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(230, 230, 204) },
	Roof = { 91113853084457, 77205758275555, 80437318584270, Color3.fromRGB(219, 204, 189) },
	GorgeLeaf = { 90838497689267, 131538109594834, 73985897427091 },
}
-- Pine Forest + benteng Pinewatch Fort: batu potong FortStone abu kebiruan, genteng gelap, kain putih kotor
local PINEWATCH = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(222, 222, 228) },
	TownRock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(188, 196, 208) },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(186, 186, 193) },
	Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(219, 204, 250) },
	Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(230, 235, 240) },
	Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(168, 163, 158) },
	Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(158, 153, 148) },
	Metal = { 83976892562476, 132283017273721, 89475162174147 },
	Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(194, 214, 250) },
	Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(168, 153, 133) },
	Stone = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(205, 214, 226) },
	StoneDark = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(158, 170, 188) },
	Paving = { 105101285326581, 72140779757869, 90181298755941, Color3.fromRGB(205, 212, 222) },
	Roof = { 91113853084457, 77205758275555, 80437318584270, Color3.fromRGB(76, 189, 255) },
	Black = { 83976892562476, 132283017273721, 89475162174147, Color3.fromRGB(76, 84, 97) },
}
-- Pine Forest + kemah dua pelaut Signal Cove
local SIGNAL_COVE = table.clone(PINE_FOREST) :: any
SIGNAL_COVE.Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(184, 179, 171) }
SIGNAL_COVE.Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(179, 171, 161) }
SIGNAL_COVE.Metal = { 83976892562476, 132283017273721, 89475162174147 }
SIGNAL_COVE.Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(214, 227, 255) }
SIGNAL_COVE.Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(153, 143, 133) }
-- Hutan Berkabut + kastel Redtide Hold: batu berlumut, plester kusam, genteng merah marun tua, kayu hampir hitam
local REDTIDE = table.clone(MISTY_FOREST) :: any
REDTIDE.Stone = { 74412221876109, 130460157238761, 76207623297561, Color3.fromRGB(230, 240, 245) }
REDTIDE.StoneDark = { 74412221876109, 130460157238761, 76207623297561, Color3.fromRGB(179, 189, 196) }
REDTIDE.StonePale = { 74412221876109, 130460157238761, 76207623297561 }
REDTIDE.Inner = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(140, 153, 168) }
REDTIDE.Paving = { 116708569895260, 72140779757869, 90181298755941, Color3.fromRGB(224, 230, 230) }
REDTIDE.Plaster = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(168, 163, 143) }
REDTIDE.Roof = { 91113853084457, 77205758275555, 80437318584270, Color3.fromRGB(128, 120, 128) }
REDTIDE.Shake = { 91113853084457, 77205758275555, 80437318584270, Color3.fromRGB(107, 158, 168) }
REDTIDE.Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(128, 125, 128) }
REDTIDE.Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(158, 150, 143) }
REDTIDE.Metal = { 83976892562476, 132283017273721, 89475162174147, Color3.fromRGB(133, 138, 148) }
REDTIDE.Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(179, 179, 173) }
-- Tropis Cerah + kota Havenbrook: plester krem / kuning / merah muda, genteng merah, atap balai biru
local HAVENBROOK = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(255, 248, 234) },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(214, 208, 196) },
	Grass = { 96724590523996, 108198770368489, 102565049097012 },
	Sand = { 107473163571743, 85268349853635, 118798683037709 },
	Bark = { 108308676190901, 75960553778234, 119303606450232 },
	Wood = { 91833775971644, 129307630817672, 93618611629057, Color3.fromRGB(219, 209, 194) },
	Hull = { 115498328995728, 129307630817672, 93618611629057, Color3.fromRGB(240, 232, 219) },
	Metal = { 83976892562476, 132283017273721, 89475162174147 },
	Canvas = { 138852876533107, 89139362194766, 70922601298277, Color3.fromRGB(247, 247, 247) },
	Soil = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(214, 189, 153) },
	Stone = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(255, 251, 242) },
	StoneDark = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(214, 209, 199) },
	Paving = { 105101285326581, 72140779757869, 90181298755941, Color3.fromRGB(255, 250, 237) },
	Plaster = { 132706073220568, 118442746912471, 86030120682443 },
	PlasterGold = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(255, 235, 184) },
	PlasterRose = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(255, 219, 201) },
	Roof = { 91113853084457, 77205758275555, 80437318584270 },
	RoofOld = { 91113853084457, 77205758275555, 80437318584270, Color3.fromRGB(204, 230, 235) },
	Slate = { 117434601844679, 130460157238761, 76207623297561, Color3.fromRGB(102, 168, 235) }, -- atap balai (wujud)
	Soot = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(153, 138, 122) }, -- hanya Ruin
	Char = { 132706073220568, 118442746912471, 86030120682443, Color3.fromRGB(61, 55, 51) }, -- hanya Ruin
}
local THEMES = {
	DS2_Havenbrook = HAVENBROOK,
	DS3_RedtideHold = REDTIDE,
	DS1_SignalCove = SIGNAL_COVE,
	T3_FloodgateValley = FLOODGATE,
	T3_PinewatchFort = PINEWATCH,
	T3_TimberfallChute = REDWOOD_FOREST,
	T2_SmugglersDen = SMUGGLERS,
	T2_Harbor = HARBOR,
	T3_CorsairsHollow = HOLLOW,
	T2_ShipbreakerYard = SHIPBREAKER,
	T2_SailorsRest = SAILORS_REST,
	T1_MossyHollow = BOG,
	T1_OldCampsite = MISTY_FOREST,
	T1_VerdantGorge = { -- Ngarai Hijau: tebing pucat; Water = tekstur laut, GorgeLeaf = daun set GorgeForest
		Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(250, 237, 230) },
		RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(189, 176, 168) },
		Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(255, 255, 219) },
		Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(237, 237, 245) },
		Cliff = { 137391863075190, 104044498725857, 114637141570340 },
		CliffDark = { 137391863075190, 104044498725857, 114637141570340, Color3.fromRGB(219, 204, 194) },
		Water = { 75189364254085, 111904985487310, 80966154659108, Color3.fromRGB(148, 179, 173) },
		GorgeLeaf = { 90838497689267, 131538109594834, 73985897427091 },
	},
	T1_MistyPines = PINE_FOREST,
	T2_Outpost = OUTPOST,
	T1_AmberMeadow = BIRCH_MEADOW,
	T2_Lighthouse = LIGHTHOUSE,
}
-- Titik lampu { x, y, z, jangkauan?, warna? } dari titik asal pulau: baris "ANCHOR lampu" yang dicetak island_model.py. *(AI)*
local LIGHT = { Color = Color3.fromRGB(255, 175, 95), Range = 20, Brightness = 0.5 }
local LIGHT_BRIGHTNESS = { DS3_RedtideHold = 1.1 } -- ruang menara luas & tertutup: 0,5 terlalu redup
local SKELETON_BLUE = Color3.fromRGB(120, 175, 255) -- lentera musuh The Fog
local LIGHTS = {
	DS2_Havenbrook = {
		{ 38.8, 7.4, -121.9 },
		{ 159.9, 7.3, -14.8 },
		{ 114.9, 7.4, 87.7 },
		{ -62.6, 6.7, 116.4 },
		{ -152.6, 7.3, 39.2 },
		{ -104.1, 7.5, -95.6 },
		{ 41.8, 7.5, -58.9 },
		{ -45.8, 7.3, 57.1 },
		{ -269.3, 14.6, -113.7 },
		{ -56.2, 8.2, -32.6 },
		{ -6.7, 19.8, 25.3 },
		{ 4.5, 19.8, 25.9 },
		{ -4.4, 19.4, -11 },
		{ 6, 19.4, -10.5 },
		{ -5.4, 11.5, -157.9 },
		{ 5.4, 11.5, -157.9 },
		{ 176, 12.4, 79.9 },
		{ 169.2, 12.4, 88.3 },
		{ -169.2, 11.6, 88.3 },
		{ -176, 11.6, 79.9 },
		{ 100.5, 11.6, -52.7 },
		{ 106.8, 11.6, -43.9 },
		{ 5.4, 11.5, 95.9 },
		{ -5.4, 11.5, 95.9 },
		{ -106.8, 12.2, -43.9 },
		{ -100.5, 12.2, -52.7 },
		{ 280.5, 7.7, 156.1 },
		{ 306.9, 7.7, 157.7 },
		{ 322.9, 7.7, 178.7 },
		{ 336.9, 7.7, 173.7 },
		{ -285.7, 7.7, 146.4 },
		{ -301.7, 7.7, 167.4 },
		{ -328.1, 7.7, 169 },
		{ -331.7, 7.7, 183.4 },
	},
	DS3_RedtideHold = {
		{ -90.2, 12.6, 12, 42 },
		{ -29.8, 12.6, 12, 42 },
		{ -62, 32.6, 20.4, 42 },
		{ -29.5, 32.6, -15, 42 },
		{ -66, 52.6, 1.6, 42 },
		{ -66, 52.6, 38.3, 42 },
		{ -54, 72.6, 9.6, 42 },
		{ -54, 72.6, 36.3, 42 },
		{ -90.6, 92.6, 12, 42 },
		{ -29.5, 92.6, 12, 42 },
		{ -29.5, 112.6, -15, 42 },
		{ -90.6, 112.6, 53, 42 },
		{ -50, 132.6, 18.4, 42 },
		{ -90.6, 132.6, 12, 42 },
		{ 32.8, 12.6, 12, 42 },
		{ 91.2, 12.6, 12, 42 },
		{ 62, 32.6, 15.6, 42 },
		{ 32.5, 32.6, 53, 42 },
		{ 64, 52.6, 15.6, 42 },
		{ 32.4, 52.6, 54.8, 42 },
		{ 91.6, 72.6, -12.7, 42 },
		{ 32.5, 72.6, 53, 42 },
		{ 32.5, 92.6, 12, 42 },
		{ 91.6, 92.6, 12, 42 },
		{ -24, 12.6, 79.6, 40 },
		{ 40, 12.6, 79.6, 40 },
		{ -46.8, 12.6, 90, 26 },
		{ -52, 38, 83, 46 },
		{ 16, 38, 83, 46 },
		{ 52, 38, 83, 46 },
		{ -95.8, 12.6, 8, 34 },
		{ 96.8, 12.6, 8, 30 },
		{ -20, 12.6, 40, 34 },
		{ 17, 54.6, -12.7, 30 },
		{ 17, 74.6, 41.3, 30 },
		{ 17, 114.6, 12.7, 30 },
		{ 39, 110.6, -12.8, 38 },
		{ 86, 110.6, 54.8, 38 },
		{ -16, 16.4, -99, 26 },
	},
	DS1_SignalCove = { -- lentera tenda, api unggun, ujung papan pendaratan
		{ 53.4, 9.7, -8.6 },
		{ 57, 2.4, 7 },
		{ 90, 2, 17.2 },
	},
	T3_FloodgateValley = {
		{ -36.7, 33.8, 182.4 },
		{ -19.6, 15.2, 246.8 },
		{ -179.6, 28.8, 117.8 },
		{ 219.8, 6.1, -149.1 },
		-- lentera musuh
		{ -89.4, 21.1, -5.7, 22, SKELETON_BLUE },
		{ -78.8, 21.1, -82.8, 22, SKELETON_BLUE },
		{ -125.6, 20.9, 33.7, 22, SKELETON_BLUE },
		{ -74.8, 21.1, 58.1, 22, SKELETON_BLUE },
		{ 90.4, 21.1, -7.9, 22, SKELETON_BLUE },
		{ 126.6, 20.9, -14.1, 22, SKELETON_BLUE },
		{ 83.9, 21.1, 76.6, 22, SKELETON_BLUE },
		{ 89.6, 21.1, -59.4, 22, SKELETON_BLUE },
		{ -34.2, 8.7, 12.1, 22, SKELETON_BLUE },
		{ 35.2, 8.7, -17.9, 22, SKELETON_BLUE },
		{ -36.1, 8.7, -56.4, 22, SKELETON_BLUE },
		{ 52.4, 8.7, 58.7, 22, SKELETON_BLUE },
		{ -35.5, 8.7, 49.4, 22, SKELETON_BLUE },
		{ 50.9, 8.7, -54.7, 22, SKELETON_BLUE },
		{ -14, 71, -56.7, 30, SKELETON_BLUE },
		{ -14, 71, -75.3, 30, SKELETON_BLUE },
	},
	T3_PinewatchFort = {
		{ 115.8, 6.5, 203 },
		{ -38, 2.2, -204 },
		-- lentera musuh
		{ -211.2, 20.7, -23.3, 22, SKELETON_BLUE },
		{ -64.2, 20.4, 182.6, 22, SKELETON_BLUE },
		{ -92.2, 21.7, 39.7, 22, SKELETON_BLUE },
		{ 93.8, 21.3, 53.5, 22, SKELETON_BLUE },
		{ 164.2, 16.4, 25.2, 22, SKELETON_BLUE },
		{ 85.4, 16.8, 91.9, 22, SKELETON_BLUE },
		{ -80.1, 16.7, -66.2, 22, SKELETON_BLUE },
		{ -102.2, 17.4, -90.4, 22, SKELETON_BLUE },
		{ -43.7, 17.4, -94.5, 22, SKELETON_BLUE },
		{ 60.7, 17.4, -101.8, 22, SKELETON_BLUE },
		{ -192.2, 17.7, -23.2, 22, SKELETON_BLUE },
		{ -172.3, 17.7, -56.4, 22, SKELETON_BLUE },
		{ -173.1, 17.7, 76, 22, SKELETON_BLUE },
		{ 188.7, 17.1, -37.4, 22, SKELETON_BLUE },
		{ 164.8, 17.1, -72.7, 22, SKELETON_BLUE },
		{ 194, 17.1, 46.9, 22, SKELETON_BLUE },
		{ 54, 17.5, 159.7, 22, SKELETON_BLUE },
		{ -74.3, 17.5, 130, 22, SKELETON_BLUE },
		{ -179.1, 58.1, -48.7, 30, SKELETON_BLUE },
		{ 174.6, 61.5, -65.7, 30, SKELETON_BLUE },
		{ 193.1, 55.9, 38, 30, SKELETON_BLUE },
		{ -65.7, 60, 139, 30, SKELETON_BLUE },
		{ 11.1, 31.7, 35, 22, SKELETON_BLUE },
		{ 11.8, 31.7, 47.8, 22, SKELETON_BLUE },
		{ -24.9, 32.4, -20.5, 22, SKELETON_BLUE },
		{ 1.1, 32.4, -21.8, 22, SKELETON_BLUE },
		{ -4.6, 32.4, 70, 22, SKELETON_BLUE },
		{ 21.3, 32.4, 68.6, 22, SKELETON_BLUE },
	},
	T3_TimberfallChute = {
		{ 135.5, 76.7, -81.4, 30 }, -- puncak tiga menara derek
		{ 20.5, 76.7, 144.7, 30 },
		{ -114.5, 76.7, -92.1, 30 },
		{ 226.8, 16.7, -30.5 }, -- Sawmill Yard
		{ 248.6, 16.7, -33.4 },
		{ 284, 11.5, -47.3 }, -- rumah Bram
		{ -243.9, 8.9, 26.5 }, -- lapak pedagang kayu
		{ -127.5, 43.9, 217.9 }, -- menara Mira
		{ -0.1, 12.8, 256.6 }, -- papan peta
		{ 137.5, 6, 216.3 }, -- kemah
	},
	T2_SmugglersDen = {
		{ -44.5, 44.2, -20.5 }, -- lentera buritan
		{ 71.1, 8.2, 13.6 }, -- pintu Gem Warehouse
		{ 72.1, 8.2, -5.1 },
		{ 86.6, 9, 13 }, -- dalam Gem Warehouse
		{ 87.4, 9, -2.9 },
		{ -127.2, 11.8, -119.5 }, -- Cloth Stash
		{ 137.3, 11.4, -93.2 }, -- Timber Stash
		{ 105, 11.6, 129.2 }, -- Fisher's Stash
		{ -150, 4.6, 127 }, -- api unggun Turncoat's Camp
	},
	T2_Outpost = {
		{ 23.5, 9.7, -10.7 }, -- tungku bengkel
		{ 121.6, 6.6, 82.8 }, -- tungku Smokehouse
		{ 60.9, 14.4, 59.4 }, -- teras balai Kapten
		{ 38.6, 15, 72.1 }, -- dalam balai Kapten
		{ 60.4, 15, 74.8 },
		{ 153, 48.8, -6 }, -- pos atas menara
		{ 90.9, 15, 31.2 }, -- barak
		{ -122, 4.9, 106.5 }, -- api unggun Beach Post & Timber Camp
		{ -103, 5.3, -103 },
	},
	T2_Harbor = { -- lentera Drowned: tiang dermaga (HarborDocks_lamps.json), lalu dalam kapal andalan (HarborFlagship_slots.json)
		{ -39.2, 10.8, 38.4, 18 },
		{ 8.6, 10.8, 38.8, 18 },
		{ -50, 10.8, 81.8, 18 },
		{ 0.9, 10.8, 90.9, 18 },
		{ -17.6, 9.6, -6.3, 18 },
		{ 98.8, 9.6, -20.1, 18 },
		{ -13.7, 9.8, -110.3, 18 },
		{ 86.6, 9.8, -118.3, 18 },
		{ -125.2, 9.1, -1.6, 18 },
		{ -130, 9.1, -40, 18 },
		{ 176.6, 8.9, -44.2, 18 },
		{ 121.2, 9.2, -14.3, 18 },
		{ 67, 9.8, 39.3, 18 },
		{ 154.4, 9.8, 99.8, 18 },
		{ -22.9, 9, 126.8, 18 },
		{ 16.5, 10, 126, 18 },
		{ -24, 8.6, -51.4, 24 },
		{ -13.3, 8.6, -68, 24 },
		{ 23, 8.6, -53.7, 24 },
		{ 35.6, 8.6, -74, 24 },
		{ 53.4, 8.6, -66, 24 },
		{ 46.4, 19, -56.3, 24 },
		{ 44.8, 19, -74.3, 24 },
		{ 65.3, 16.8, -71.3, 24 },
	},
	T3_CorsairsHollow = { -- lentera: atap pantai dalam (2) & lorong
		{ 72, 5, 6, 13 },
		{ 86, 5, 44, 13 },
		{ 116, 6, 42, 13 },
	},
	T2_SailorsRest = {
		{ -51, 14.7, 104.7 }, -- rumah api
		{ -33, 14.7, 119.3 },
		{ -143.7, 10.8, 16.5 }, -- depan rumah penjaga makam
	},
	T2_Lighthouse = {
		{ -61.6, 11.4, 11.9 }, -- tungku pondok penjaga
		{ -4, 12.6, -0.6 }, -- lorong di bawah bukit
		{ 16.9, 12.6, 7.4 },
		{ -14, 32.8, 25.2 }, -- tangga mercusuar
		{ -26.3, 46.3, 17.9 },
		{ -12.5, 57.3, 9.3 },
		{ -66.1, 16, 17.5 }, -- dalam pondok
		{ -77.4, 15.8, 17.6 }, -- depan pondok
		{ -148, 12, 10 }, -- Boathouse
	},
}
-- Titik api { x, y, z }: baris "ANCHOR api". Part "Fire<n>" berisi ParticleEmitter "Flame" & PointLight. Warnanya, juga mesh
-- "_Ember" (Neon), disamakan dengan BeaconConfig.Color saat game berjalan (Server/World/BeaconTint).
local BEACON = Color3.fromRGB(60, 225, 235)
local GLOWING = {
	Ember = BEACON,
	Glow = Color3.fromRGB(70, 190, 235), -- lentera & jendela Drowned, sama dengan generators/EnemyShips.luau
	Core = Color3.fromRGB(38, 140, 190),
}
local LIGHT_COLORS = { T2_Harbor = Color3.fromRGB(90, 200, 255) } -- yang tidak ditulis memakai LIGHT.Color
local FIRES = {
	T2_Lighthouse = { { 119.6, 12.2, 98.6 } },
	T2_SailorsRest = { { -42, 8.5, 112 } }, -- tungku peringatan dua sisi di rumah api
}
local CUTOUT = { Fronds = true, Foliage = true, GorgeLeaf = true, BogLeaf = true } -- daun: dua sisi & beralpha
for material, maps in THEMES[PREFAB] or {} do
	TEXTURES[material] = maps
end

local kit = assert(workspace:FindFirstChild("IslandKit"), "Masukkan aset IslandKit ke Workspace dulu")
-- Wujud desa (World/IslandDress): "" = pulau dasar, "Ruin" / "Rebuilt" = hiasannya (source/havenbrook_dress.py), dirakit terpisah
-- dari .glb masing-masing. Titik asalnya sama dengan pulau dasar; lampu hanya di pulau dasar.
local FORM = ""
local FORM_ANCHORS = {
	DS2_Havenbrook_Ruin = { "Ruin_Wood", Vector3.new(0.339, 43.275, 0.03) },
	DS2_Havenbrook_Rebuilt = { "Rebuilt_Hull", Vector3.new(0.251, 43.88, -0.145) },
}
local form = FORM_ANCHORS[`{PREFAB}_{FORM}`]
local anchor = kit:FindFirstChild(if form then form[1] else ANCHOR, true) :: MeshPart
local center = if form then form[2] else ANCHOR_CENTERS[PREFAB]
local toIsland = CFrame.new(center) * FLIP * anchor.CFrame:Inverse()

local function passive(part: BasePart)
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
end

local model = Instance.new("Model")
model.Name = if form then `Island_{PREFAB}_{FORM}` else `Island_{PREFAB}`
local origin = Instance.new("Part")
origin.Name = "Origin"
origin.Size = Vector3.one * 0.2
origin.Transparency = 1
origin.CFrame = CFrame.identity
passive(origin)
origin.Parent = model
model.PrimaryPart = origin

for _, source in kit:GetDescendants() do
	if not source:IsA("MeshPart") then
		continue
	end
	local material = source.Name:match("_(%a+)%.?%d*$")
	if material == "Rock" and TEXTURES.TownRock and (source.Name:find("^Town") or source.Name:find("^Stair")) then
		material = "TownRock" -- lis & batu sudut bangunan (town_kit): lebih redup daripada tebing
	end
	local maps = assert(TEXTURES[material] or GLOWING[material], `Bahan tidak dikenal: {source.Name}`)
	local part = source:Clone()
	part:ClearAllChildren()
	part.CFrame = toIsland * source.CFrame
	passive(part)
	part.TextureID = ""
	part.Color = Color3.new(1, 1, 1)
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.RenderFidelity = Enum.RenderFidelity.Precise -- penyederhanaan jarak jauh menembus intinya
	part.DoubleSided = CUTOUT[material] == true
	if GLOWING[material] then
		part.Material = Enum.Material.Neon
		part.Color = GLOWING[material]
		part.Parent = model
		continue
	end
	local surface = Instance.new("SurfaceAppearance")
	surface.ColorMap = `rbxassetid://{maps[1]}`
	surface.NormalMap = `rbxassetid://{maps[2]}`
	surface.RoughnessMap = `rbxassetid://{maps[3]}`
	if maps[4] then
		surface.Color = maps[4]
	end
	if CUTOUT[material] then
		surface.AlphaMode = Enum.AlphaMode.Transparency
	end
	surface.Parent = part
	part.Parent = model
end

for index, spot in if form then {} else LIGHTS[PREFAB] or {} do
	local lamp = origin:Clone()
	lamp.Name = `Lamp{index}`
	lamp.CFrame = CFrame.new(spot[1], spot[2], spot[3])
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness =
		spot[5] or LIGHT_COLORS[PREFAB] or LIGHT.Color,
		spot[4] or LIGHT.Range,
		LIGHT_BRIGHTNESS[PREFAB] or LIGHT.Brightness
	light.Parent = lamp
	lamp.Parent = model
end

for index, spot in FIRES[PREFAB] or {} do
	local hearth = origin:Clone()
	hearth.Name = `Fire{index}`
	hearth.Size = Vector3.new(2.6, 0.2, 2.6)
	hearth.CFrame = CFrame.new(spot[1], spot[2], spot[3])
	local flame = Instance.new("ParticleEmitter")
	flame.Name = "Flame"
	flame.Texture = "rbxasset://textures/particles/smoke_main.dds" -- tekstur api bawaan oranye, jadi kusam bila diwarnai
	flame.Color = ColorSequence.new(BEACON:Lerp(Color3.new(1, 1, 1), 0.6), BEACON)
	flame.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 3),
		NumberSequenceKeypoint.new(0.25, 3.6),
		NumberSequenceKeypoint.new(1, 0.4),
	})
	flame.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.7),
		NumberSequenceKeypoint.new(0.15, 0.3),
		NumberSequenceKeypoint.new(1, 0.95),
	})
	flame.Lifetime = NumberRange.new(0.6, 1.1)
	flame.Speed = NumberRange.new(5, 9)
	flame.SpreadAngle = Vector2.new(5, 5)
	flame.Rotation = NumberRange.new(0, 360)
	flame.RotSpeed = NumberRange.new(-90, 90)
	flame.Rate = 45
	flame.LightEmission = 0.8
	flame.LightInfluence = 0
	local glow = Instance.new("PointLight")
	glow.Color, glow.Range, glow.Brightness = BEACON, 24, 0.7
	glow.Parent = hearth
	flame.Parent = hearth
	hearth.Parent = model
end

local old = ServerStorage.Assets:FindFirstChild(model.Name)
if old then
	old:Destroy()
end
model.Parent = ServerStorage.Assets
kit:Destroy()
ChangeHistoryService:SetWaypoint(`Pasang {model.Name}`)
