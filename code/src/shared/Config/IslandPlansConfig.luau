--!strict
-- Pulau yang sudah punya layout polos (Plans/<Nama>Plan, bisa digeser user di Workspace.Design). Kunci = Id prefab.
-- Ukuran daratannya tetap di WorldConfig.Map.Prefabs. Titik isi pulau (Tool, Container, Mark, Enemy) ikut dari Plan ini.

local Tones = require(script.Parent.FortressLayoutConfig).Tones

local tones = table.clone(Tones)
-- Pulau memakai warna dasar Lobby (World_Art_Rules 1), supaya batu, rumput, pasir, dan jalan langsung terbedakan.
tones.Rock = Color3.fromRGB(190, 171, 140)
tones.RockLight = Color3.fromRGB(202, 185, 156)
tones.RockDark = Color3.fromRGB(166, 149, 122)
tones.Path = Color3.fromRGB(214, 200, 174)
tones.Sand = Color3.fromRGB(232, 214, 168)
tones.Grass = Color3.fromRGB(72, 134, 54)
tones.Trunk = Color3.fromRGB(138, 98, 62)
tones.Leaves = Color3.fromRGB(86, 156, 72)
tones.Hull = Color3.fromRGB(150, 102, 62)

-- Warna khas tema pulau (World_Art_Rules 3); yang tidak ditulis memakai warna dasar di atas.
local function themed(changes: { [string]: Color3 }): { [string]: Color3 }
	local result = table.clone(tones)
	for name, color in changes do
		result[name] = color
	end
	return result
end

-- Hutan Berkabut: batu tulis gelap, rumput lumut, pasir lembap.
local MISTY_FOREST = themed({
	Rock = Color3.fromRGB(108, 114, 110),
	RockLight = Color3.fromRGB(126, 132, 126),
	RockDark = Color3.fromRGB(82, 88, 87),
	Path = Color3.fromRGB(150, 134, 108),
	Sand = Color3.fromRGB(196, 180, 144),
	Grass = Color3.fromRGB(74, 108, 58),
	Trunk = Color3.fromRGB(86, 64, 48),
	TrunkMoss = Color3.fromRGB(84, 104, 58),
	Leaves = Color3.fromRGB(48, 86, 56),
	Water = Color3.fromRGB(48, 78, 68), -- genangan Bog
	Canvas = Color3.fromRGB(188, 176, 146), -- kain tenda
	CanvasDark = Color3.fromRGB(120, 104, 82),
	Hull = Color3.fromRGB(150, 102, 62), -- bangkai kapal Shipbreaker Yard
	HullDark = Color3.fromRGB(104, 70, 44),
})

-- Pine Forest: batu abu kebiruan, hutan hijau tua. *(AI)*
local PINE_FOREST = themed({
	Rock = Color3.fromRGB(132, 142, 152),
	RockLight = Color3.fromRGB(154, 164, 172),
	RockDark = Color3.fromRGB(100, 110, 122),
	Path = Color3.fromRGB(150, 134, 108),
	Sand = Color3.fromRGB(206, 192, 158),
	Grass = Color3.fromRGB(78, 116, 74),
	Trunk = Color3.fromRGB(92, 70, 54),
	Leaves = Color3.fromRGB(44, 84, 70),
	-- bangunan Raider Outpost
	CanvasDark = Color3.fromRGB(112, 88, 72),
	HullDark = Color3.fromRGB(104, 76, 54),
})

-- Benteng Skeleton di hutan pinus: warna alam sama, ditambah bangunan batu, papan tua, dan besi. *(AI)*
local PINE_FORT = themed({
	Rock = Color3.fromRGB(132, 142, 152),
	RockLight = Color3.fromRGB(154, 164, 172),
	RockDark = Color3.fromRGB(100, 110, 122),
	Path = Color3.fromRGB(150, 134, 108),
	Sand = Color3.fromRGB(206, 192, 158),
	Grass = Color3.fromRGB(78, 116, 74),
	Trunk = Color3.fromRGB(92, 70, 54),
	Leaves = Color3.fromRGB(44, 84, 70),
	Canvas = Color3.fromRGB(198, 192, 176), -- kain putih kotor
	CanvasDark = Color3.fromRGB(112, 88, 72),
	Hull = Color3.fromRGB(126, 96, 70),
	HullDark = Color3.fromRGB(104, 76, 54),
	Metal = Color3.fromRGB(66, 70, 78),
})

-- Birch Meadow: padang keemasan, daun kuning-oranye, batang putih. *(AI)*
local BIRCH_MEADOW = themed({
	Rock = Color3.fromRGB(176, 162, 142),
	RockLight = Color3.fromRGB(196, 182, 160),
	RockDark = Color3.fromRGB(146, 130, 112),
	Path = Color3.fromRGB(186, 160, 118),
	Sand = Color3.fromRGB(226, 206, 160),
	Grass = Color3.fromRGB(168, 150, 72),
	Trunk = Color3.fromRGB(212, 204, 190),
	Leaves = Color3.fromRGB(214, 146, 52),
	-- bangunan Lighthouse Point
	CanvasDark = Color3.fromRGB(128, 112, 94),
	HullDark = Color3.fromRGB(112, 88, 66),
})

-- Ngarai Hijau: tebing pucat, dasar sungai terang, hutan hijau cerah + bangunan kayu. *(AI)*
local GREEN_GORGE = themed({
	Rock = Color3.fromRGB(196, 176, 156),
	RockLight = Color3.fromRGB(214, 196, 178),
	RockDark = Color3.fromRGB(142, 122, 108),
	Path = Color3.fromRGB(176, 158, 124),
	Sand = Color3.fromRGB(212, 200, 178),
	Grass = Color3.fromRGB(92, 150, 58),
	Trunk = Color3.fromRGB(112, 86, 62),
	Leaves = Color3.fromRGB(78, 146, 54),
	Water = Color3.fromRGB(120, 168, 176),
	Canvas = Color3.fromRGB(206, 198, 176), -- layar putih kotor, plester
	CanvasDark = Color3.fromRGB(132, 112, 88), -- atap papan
	Hull = Color3.fromRGB(150, 102, 62),
	HullDark = Color3.fromRGB(110, 78, 52),
	Metal = Color3.fromRGB(70, 72, 78),
	Signal = Color3.fromRGB(250, 196, 40), -- roda & tuas yang bisa dipakai pemain
})

-- Havenbrook & Signal Cove: tropis cerah (warna dasar Lobby) + desa berplester dan beratap genting. *(AI)*
local HAVEN = themed({
	Canvas = Color3.fromRGB(226, 216, 192), -- dinding plester, layar
	CanvasDark = Color3.fromRGB(172, 92, 66), -- atap genting
	HullDark = Color3.fromRGB(112, 78, 52),
	Char = Color3.fromRGB(52, 46, 42), -- bekas api & ledakan
})

-- Redtide Hold: benteng batu tulis gelap di Hutan Berkabut (user 2026-12-27). *(AI)*
local RAIDER_FORT = table.clone(MISTY_FOREST)
RAIDER_FORT.Metal = Color3.fromRGB(58, 62, 68)
RAIDER_FORT.Hull = Color3.fromRGB(116, 80, 54)
RAIDER_FORT.HullDark = Color3.fromRGB(78, 58, 44)
RAIDER_FORT.Lamp = Color3.fromRGB(255, 196, 110)
RAIDER_FORT.CanvasDark = Color3.fromRGB(116, 52, 44) -- atap aula: merah Raiders

-- Hutan Redwood: kulit kayu merah-cokelat, tanah merah, batu cokelat abu. *(AI)*
local REDWOOD_FOREST = themed({
	Rock = Color3.fromRGB(150, 134, 120),
	RockLight = Color3.fromRGB(170, 154, 138),
	RockDark = Color3.fromRGB(118, 104, 94),
	Path = Color3.fromRGB(158, 100, 70),
	Sand = Color3.fromRGB(222, 200, 160),
	Grass = Color3.fromRGB(82, 122, 58),
	Trunk = Color3.fromRGB(128, 72, 50),
	Leaves = Color3.fromRGB(46, 92, 58),
	Hull = Color3.fromRGB(176, 120, 78),
	HullDark = Color3.fromRGB(120, 82, 56),
	CanvasDark = Color3.fromRGB(104, 84, 68),
	Metal = Color3.fromRGB(70, 72, 78), -- kabel baja
	Signal = Color3.fromRGB(250, 196, 40), -- pasak, tuas, & rel yang bisa dipakai pemain
})

return {
	Plans = {
		T1_Palms = require(script.Parent.Plans.ThreePalmsPlan),
		T1_MossyHollow = require(script.Parent.Plans.MossyHollowPlan),
		T1_OldCampsite = require(script.Parent.Plans.OldCampsitePlan),
		T1_VerdantGorge = require(script.Parent.Plans.VerdantGorgePlan),
		T1_MistyPines = require(script.Parent.Plans.MistyPinesPlan),
		T1_AmberMeadow = require(script.Parent.Plans.AmberMeadowPlan),
		T2_ShipbreakerYard = require(script.Parent.Plans.ShipbreakerYardPlan),
		T2_Outpost = require(script.Parent.Plans.RaiderOutpostPlan),
		T2_Lighthouse = require(script.Parent.Plans.LighthousePointPlan),
		T2_Harbor = require(script.Parent.Plans.AbandonedHarborPlan),
		T2_SailorsRest = require(script.Parent.Plans.SailorsRestPlan),
		T2_SmugglersDen = require(script.Parent.Plans.SmugglersDenPlan),
		T3_CorsairsHollow = require(script.Parent.Plans.CorsairsHollowPlan),
		T3_TimberfallChute = require(script.Parent.Plans.TimberfallChutePlan),
		T3_FloodgateValley = require(script.Parent.Plans.FloodgateValleyPlan),
		T3_PinewatchFort = require(script.Parent.Plans.PinewatchFortPlan),
		-- Chained Island "Distress Signal"
		DS1_SignalCove = require(script.Parent.Plans.SignalCovePlan),
		DS2_Havenbrook = require(script.Parent.Plans.HavenbrookPlan),
		DS3_RedtideHold = require(script.Parent.Plans.RedtideHoldPlan),
		-- Versi lama untuk dibandingkan di showcase; dihapus sesudah user memilih (Island_SOP 7.6).
		T2_ShipbreakerYard_Old = require(script.Parent.Plans.ShipbreakerYardOldPlan),
		T2_Lighthouse_Old = require(script.Parent.Plans.LighthousePointOldPlan),
	} :: { [string]: any },
	Names = {
		T1_Palms = "Three Palms",
		T1_MossyHollow = "Mossy Hollow",
		T1_OldCampsite = "Old Campsite",
		T1_VerdantGorge = "Verdant Gorge",
		T1_MistyPines = "Misty Pines",
		T1_AmberMeadow = "Amber Meadow",
		T2_ShipbreakerYard = "Shipbreaker Yard",
		T2_Outpost = "Raider Outpost",
		T2_Lighthouse = "Lighthouse Point",
		T2_Harbor = "Abandoned Harbor",
		T2_SailorsRest = "Sailor's Rest",
		T2_SmugglersDen = "Smuggler's Den",
		T3_CorsairsHollow = "Corsair's Hollow",
		T3_TimberfallChute = "Timberfall Chute",
		T3_FloodgateValley = "Floodgate Valley",
		T3_PinewatchFort = "Pinewatch Fort",
		DS1_SignalCove = "Signal Cove",
		DS2_Havenbrook = "Havenbrook",
		DS3_RedtideHold = "Redtide Hold",
		T2_ShipbreakerYard_Old = "Shipbreaker Yard (old)",
		T2_Lighthouse_Old = "Lighthouse Point (old)",
	} :: { [string]: string }, -- nama tombol di panel DEV
	Tones = tones, -- bawaan semua pulau
	-- Pulau berlubang (laguna di tengah): Part Ground hanya acuan letak & ukuran, tidak padat. Semua pijakan = balok Plan,
	-- dan dasar lautnya cetakan sendiri: ServerStorage.Assets["IslandFoot_<Id>"].
	Hollow = {
		T2_Harbor = true,
		T3_CorsairsHollow = true,
		T3_TimberfallChute = true,
		T3_FloodgateValley = true,
		T3_PinewatchFort = true,
		DS1_SignalCove = true,
		DS2_Havenbrook = true,
		DS3_RedtideHold = true,
	} :: { [string]: boolean },
	-- Kolisi tambahan di batu yang menonjol melewati baloknya, dibuat source/body_check.py. Hanya dipakai bersama model.
	Bulges = {
		T1_MistyPines = require(script.Parent.Plans.MistyPinesBulge),
		T1_MossyHollow = require(script.Parent.Plans.MossyHollowBulge),
		T1_OldCampsite = require(script.Parent.Plans.OldCampsiteBulge),
		T1_Palms = require(script.Parent.Plans.ThreePalmsBulge),
		T2_Harbor = require(script.Parent.Plans.AbandonedHarborBulge),
		T1_VerdantGorge = require(script.Parent.Plans.VerdantGorgeBulge),
		T2_Lighthouse = require(script.Parent.Plans.LighthousePointBulge),
		T2_SailorsRest = require(script.Parent.Plans.SailorsRestBulge),
		T2_ShipbreakerYard = require(script.Parent.Plans.ShipbreakerYardBulge),
		T2_SmugglersDen = require(script.Parent.Plans.SmugglersDenBulge),
		T3_TimberfallChute = require(script.Parent.Plans.TimberfallChuteBulge),
		T3_FloodgateValley = require(script.Parent.Plans.FloodgateValleyBulge),
		T3_PinewatchFort = require(script.Parent.Plans.PinewatchFortBulge),
		DS2_Havenbrook = require(script.Parent.Plans.HavenbrookBulge),
		DS3_RedtideHold = require(script.Parent.Plans.RedtideHoldBulge),
	} :: { [string]: { { Size: Vector3, Position: Vector3, Yaw: number } } },
	-- Garis pantainya untuk buih (Client/Shore/ShoreFoam): satu daftar per lingkaran.
	Coasts = {
		T2_Harbor = require(script.Parent.Plans.AbandonedHarborCoast),
		T3_CorsairsHollow = require(script.Parent.Plans.CorsairsHollowCoast),
		T3_TimberfallChute = require(script.Parent.Plans.TimberfallChuteCoast),
		T3_FloodgateValley = require(script.Parent.Plans.FloodgateValleyCoast),
		T3_PinewatchFort = require(script.Parent.Plans.PinewatchFortCoast),
		DS1_SignalCove = require(script.Parent.Plans.SignalCoveCoast),
		DS2_Havenbrook = require(script.Parent.Plans.HavenbrookCoast),
		DS3_RedtideHold = require(script.Parent.Plans.RedtideHoldCoast),
	} :: { [string]: { { { number } } } },
	IslandTones = {
		T1_MossyHollow = MISTY_FOREST,
		T1_OldCampsite = MISTY_FOREST,
		T2_ShipbreakerYard = MISTY_FOREST,
		T2_SailorsRest = MISTY_FOREST,
		T1_VerdantGorge = GREEN_GORGE,
		T1_MistyPines = PINE_FOREST,
		T2_Outpost = PINE_FOREST,
		T1_AmberMeadow = BIRCH_MEADOW,
		T2_Lighthouse = BIRCH_MEADOW,
		T2_Harbor = themed({ CanvasDark = Color3.fromRGB(112, 88, 72) }), -- atap gudang & kantor
		T2_SmugglersDen = GREEN_GORGE,
		T3_TimberfallChute = REDWOOD_FOREST,
		T3_FloodgateValley = GREEN_GORGE,
		T3_PinewatchFort = PINE_FORT,
		DS1_SignalCove = PINE_FORT,
		DS2_Havenbrook = HAVEN,
		DS3_RedtideHold = RAIDER_FORT,
		T2_ShipbreakerYard_Old = MISTY_FOREST,
		T2_Lighthouse_Old = BIRCH_MEADOW,
	} :: { [string]: { [string]: Color3 } },
	NoCollide = {
		PalmLeaves = true,
		SmallPalmLeaves = true,
		TreeLeaves = true,
		Stream = true,
		TentDoor = true,
		-- Timberfall Chute: barikade & pasak belum ada kodenya, jadi masih bisa ditembus
		Barricade = true,
		Wedge = true,
		Switch = true,
		Cable = true,
		ChuteRail = true,
		-- Floodgate Valley: air (World/Floodgates)
		Lake = true,
		Falls = true,
		Runoff = true,
		-- Pinewatch Fort
		Flag = true,
		-- Distress Signal: gerbang belum ada kodenya, jadi masih bisa ditembus
		GateOuter = true,
		GateInner = true,
		GateHold = true,
	} :: { [string]: boolean }, -- hanya tampilan
	-- Batu yang tidak boleh dipijak: AI tidak bisa ke sana, jadi puncaknya ditutup penghalang tak terlihat.
	-- Hanya batu yang menonjol >= MinHeight (studs); batu serendah langkah tetap bisa diinjak.
	NoStand = {
		Names = {
			Peak = true,
			Corner = true,
			BendRock = true,
			Boulder = true,
			Root = true,
			Stump = true,
			LogRoof = true,
			LogWall = true,
			TreeTrunk = true,
			TentBody = true,
			TentWall = true,
			TentRoof = true,
			Hull = true,
			HullWall = true,
			HullRib = true,
			Mast = true,
			Post = true,
			ShedRoof = true,
			Palisade = true,
			Armory = true,
			Crane = true,
			LogPile = true,
			LiftPost = true,
			-- Raider Outpost
			HallWall = true,
			HallRoof = true,
			HallCore = true,
			Cage = true,
			CageDoor = true,
			ArmoryDoor = true,
			BellFrame = true,
			Hearth = true,
			Workbench = true,
			Crates = true,
			GemShrine = true,
			WarTable = true,
			Bunks = true,
			WeaponRack = true,
			SawRack = true,
			BoatRack = true,
			FishRack = true,
			Cannon = true,
			-- Lighthouse Point
			Railing = true, -- balkon mercusuar: pemain tidak bisa melompat keluar
			LampStand = true,
			BellPost = true,
			Pillar = true,
			FirePedestal = true,
			RuinWall = true,
			LampPost = true,
			-- Abandoned Harbor
			HouseWall = true,
			Salvage = true,
			Prop = true,
			-- Sailor's Rest
			GraveMarker = true, -- nisan batu bergores garis
			Chest = true, -- Timberfall Chute
			Canal = true, -- Floodgate Valley: dinding kanal
			ClockTower = true,
			Watchtower = true, -- Pinewatch Fort
			WallOuter = true, -- Havenbrook
			WallInner = true,
			WallTower = true,
			TownHall = true,
			FortWall = true, -- Redtide Hold
			FortUpper = true,
			UpperProp = true,
			FortRoof = true,
		} :: { [string]: boolean },
		MinHeight = 5,
		Height = 40, -- tinggi penghalang di atas puncak (studs)
		-- Batu yang menempel tebing di jalur lompat turun: penghalangnya hanya sampai bibir teras di sebelahnya.
		Flush = { T2_SailorsRest = { BendRock = true } } :: { [string]: { [string]: boolean } },
		FlushReach = 1.5, -- jarak mencari teras di sekeliling batu (studs)
	},
	-- Bangunan berlantai banyak: musuh baru melihat pemain bila beda tingginya kurang dari ini (studs), jadi tidak menembus lantai.
	SightHeight = { DS3_RedtideHold = 12 } :: { [string]: number },
	-- Balok `Lantern` di layout polos ikut menerangi ruangannya (World_Art_Rules 6).
	Lantern = { Color = Color3.fromRGB(255, 214, 170), Range = 44, Brightness = 0.55 },
	-- Pulau dengan dua wujud (World/IslandDress): `Ruin` sampai Beacon-nya menyala, lalu `Rebuilt` beserta warganya.
	Dress = {
		DS2_Havenbrook = {
			Ruin = require(script.Parent.Plans.HavenbrookRuinPlan),
			Rebuilt = require(script.Parent.Plans.HavenbrookRebuiltPlan),
			People = 50, -- warga bila quest belum mengisi Attribute `Villagers`
			PeoplePerNpc = 5,
		},
	},
	-- Terrace & Overhead setinggi ini ke atas = kulit batu cliff_kit; sama dengan CLIFF_FROM di source/island_extra_<Nama>.py.
	CliffFrom = {
		T2_ShipbreakerYard = 5.6,
		T2_Lighthouse = 13,
		T2_SailorsRest = 7.4,
		T3_CorsairsHollow = 17,
		T2_SmugglersDen = 6,
		T3_TimberfallChute = 19,
		T3_FloodgateValley = 19,
		T3_PinewatchFort = 13.7,
	} :: { [string]: number },
	-- Setelah model pulau terpasang: balok menjadi kolisi tak terlihat + inti yang lebih kecil di dalam mesh (PlanCore).
	Core = {
		Color = Color3.fromRGB(150, 134, 110),
		Inset = 0.2,
		MinSize = 1,
		RampDrop = 1.2,
		-- Tebing cliff_kit: kulit batunya membulat di bawah bibir rumput & di sudut, jadi intinya lebih kecil dan lebih rendah.
		-- Leher gelap yang lebih menjorok ke dalam menutup sela di antaranya.
		Cliff = { Inset = 0.6, Drop = 2.4, NeckInset = 1.6, NeckColor = Color3.fromRGB(70, 66, 58) },
		-- Tidak dibungkus mesh padat: pelat tipis & batang palem.
		Hidden = {
			Bulge = true, -- tonjolan batu & kaki mercusuar
			Pad = true,
			Flank = true, -- bukit di samping tanjakan (source/natural_slope.py mound)
			PalmTrunk = true,
			PalmTrunkTop = true,
			PalmLeaves = true,
			SmallPalmTrunk = true,
			SmallPalmTrunkTop = true,
			SmallPalmLeaves = true,
			-- Kayu Mossy Hollow: mesh-nya bulat, lebih kecil dari sudut baloknya.
			Root = true,
			LowRoot = true,
			Stump = true,
			TreeTrunk = true,
			-- Batu alam (source/natural_rock.py): sudut & puncaknya terpahat, lebih kecil dari baloknya.
			Peak = true,
			Corner = true,
			BendRock = true,
			Boulder = true,
			TreeLeaves = true,
			Stream = true,
			-- Kapal terjepit Smuggler's Den (source/island_extra_SmugglersDen.py)
			Keel = true,
			Sail = true,
			Yard = true,
			TentBody = true,
			TentWall = true,
			TentRoof = true,
			TentDoor = true,
			TentPole = true,
			CampLog = true,
			FirePit = true,
			CampFire = true, -- Signal Cove (source/island_extra_SignalCove.py)
			-- Havenbrook (source/island_extra_Havenbrook.py)
			WallOuter = true,
			WallInner = true,
			WallTower = true,
			TownHall = true,
			GateOuter = true,
			GateInner = true,
			-- Redtide Hold (source/island_extra_RedtideHold.py)
			FortBase = true,
			FortWall = true,
			FortUpper = true,
			FortRoof = true,
			UpperDeck = true,
			UpperRamp = true,
			UpperPost = true,
			UpperProp = true,
			GateHold = true,
			Lantern = true, -- lampunya diganti LIGHTS di generators/Island.luau
			-- Shipbreaker Yard (source/island_extra_ShipbreakerYard.py)
			Hull = true,
			HullWall = true,
			HullRib = true,
			Hold = true,
			Mast = true,
			Post = true,
			ShedRoof = true,
			Palisade = true,
			Armory = true,
			Crane = true,
			CraneArm = true,
			LogPile = true,
			-- Floodgate Valley: lift bergerak bersama mesh-nya (World/CargoLifts)
			LiftCar = true,
			LiftWeight = true,
			LiftPost = true,
			LiftFrame = true,
			Culvert = true,
			Stair = true,
			-- Raider Outpost (source/island_extra_RaiderOutpost.py)
			Bridge = true,
			Platform = true,
			ArmoryRoof = true,
			TowerDeck = true,
			Cage = true,
			CageDoor = true,
			ArmoryDoor = true,
			BellFrame = true,
			Hearth = true,
			Workbench = true,
			Crates = true,
			GemShrine = true,
			WarTable = true,
			Bunks = true,
			WeaponRack = true,
			SawRack = true,
			BoatRack = true,
			FishRack = true,
			Cannon = true,
			-- Lighthouse Point (source/island_extra_LighthousePoint.py)
			Dais = true,
			Pillar = true,
			FirePedestal = true,
			RuinWall = true,
			LampPost = true,
			GardenBed = true,
			SpiralStep = true,
			TowerFloor = true,
			Gallery = true,
			Railing = true,
			DomePost = true,
			LampStand = true,
			BellBase = true,
			BellPost = true,
			-- Abandoned Harbor (OURS di source/island_extra_AbandonedHarbor.py)
			Dock = true,
			Stage = true,
			DockRamp = true,
			LoftRamp = true,
			Loft = true,
			Quay = true,
			HouseWall = true,
			Salvage = true,
			ShipHold = true,
			ShipDeck = true,
			ShipRail = true,
			ShipWall = true,
			ShipStair = true,
			ShipProp = true,
			Prop = true, -- kotak pas tiap benda (kemudi, peti, meriam, tiang), diukur dari mesh-nya
			-- Sailor's Rest (source/island_extra_SailorsRest.py)
			GraveMarker = true,
			GraveMound = true,
			-- Timberfall Chute (source/island_extra_TimberfallChute.py)
			LookoutDeck = true,
			Cable = true,
			ChuteRail = true,
			Switch = true,
			Buoy = true,
			Wedge = true,
			Barricade = true,
			Chest = true,
			LogWall = true,
			LogRoof = true,
			-- Floodgate Valley & Pinewatch Fort (MINE di source/island_extra_<Nama>.py)
			Lake = true,
			Falls = true,
			Runoff = true,
			Floodgate = true,
			Sluice = true,
			GateFrame = true,
			Boat = true,
			Awning = true,
			Canal = true,
			ClockTower = true,
			Watchtower = true,
			Portcullis = true,
			Flag = true,
		} :: { [string]: boolean },
	},
	-- Balok struktur padat yang masuk Core.Hidden (kolisi transparan) dan tetap harus menahan kamera agar tidak tembus dinding/lantai.
	-- Tiang/pagar tipis & prop kecil sengaja tidak dimasukkan supaya kamera tidak tersentak-sentak.
	CameraWalls = {
		HouseWall = true,
		ShipWall = true,
		HullWall = true,
		ShipDeck = true,
		ShipHold = true,
		Quay = true,
		Dock = true,
		Loft = true,
		Hull = true,
		Salvage = true,
		ShedRoof = true,
		WallOuter = true,
		WallInner = true,
		WallTower = true,
		TownHall = true,
		FortBase = true,
		FortWall = true,
		FortUpper = true,
		FortRoof = true,
		UpperDeck = true,
		RuinWall = true,
		TowerFloor = true,
		Armory = true,
		Palisade = true,
		LogWall = true,
		LogRoof = true,
	} :: { [string]: boolean },
	-- Balok ber-Tone "Grass" setebal > MinHeight dibangun sebagai batu + pelat rumput menjorok.
	Cap = { Thickness = 1.4, Overhang = 0.55, MinHeight = 2 },
}
