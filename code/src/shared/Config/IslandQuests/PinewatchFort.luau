--!strict
-- Quest Pinewatch Fort (alur: Server/Quests/PinewatchFort + Pinewatch*, vault Content_Lists/World_and_Enemies 2).
-- Vector3 = posisi Plan (relatif pusat permukaan tanah, 4 stud di atas laut), dihitung dari Plans/PinewatchFortPlan. Balok dicari
-- yang terdekat dari titik ini, jadi geseran kecil di Studio tetap terpakai. Semua angka & teks *(AI)*.

local Quests = require(script.Parent.Parent.Balancing.Quests)

return {
	Module = "PinewatchFort",
	Groups = {
		Warden = {
			E01 = "BoneWarden",
			E02 = "FogCaptain",
			E03 = "FogCaptain",
			E04 = "ArmoredSkeletonGunner",
			E05 = "ArmoredSkeletonGunner",
		},
		BatteryWest = {
			E06 = "Skeleton",
			E07 = "Skeleton",
			E08 = "ArmoredSkeleton",
			E09 = "Skeleton",
			E10 = "SkeletonGunner",
			E11 = "ArmoredSkeletonGunner",
		},
		BatteryEast = {
			E12 = "Skeleton",
			E13 = "Skeleton",
			E14 = "ArmoredSkeleton",
			E15 = "Skeleton",
			E16 = "SkeletonGunner",
			E17 = "ArmoredSkeletonGunner",
		},
		BatterySouth = {
			E18 = "Skeleton",
			E19 = "Skeleton",
			E20 = "ArmoredSkeleton",
			E21 = "Skeleton",
			E22 = "SkeletonGunner",
			E23 = "ArmoredSkeletonGunner",
		},
		YardNorth = {
			E24 = "ArmoredSkeleton",
			E25 = "Skeleton",
			E26 = "Skeleton",
			E27 = "Skeleton",
			E28 = "SkeletonGunner",
			E29 = "SkeletonGunner",
		},
		YardSouth = {
			E30 = "ArmoredSkeleton",
			E31 = "Skeleton",
			E32 = "Skeleton",
			E33 = "Skeleton",
			E34 = "SkeletonGunner",
			E35 = "SkeletonGunner",
		},
	},
	Guards = {
		OldGunner = { Name = "Old Gunner", Spot = "G01" },
		FortPrisoner = { Name = "Fort Prisoner", Spot = "G02" },
	},
	Reward = { ToolId = "BlunderbussT3" }, -- Senjata khusus pulau ini belum dirancang.
	RewardSpot = Vector3.new(-18, 24.42, 0), -- halaman Beacon, antara gerbang utara dan Beacon

	-- ===== Babak 0: menara menembaki kapal =====
	TowerGuns = { -- meriam di atas menara; -Z baloknya = arah laut
		{ Block = Vector3.new(-184.2, 50.7, -54.8), Mesh = "TowerGun1" },
		{ Block = Vector3.new(179.9, 54.15, -71.6), Mesh = "TowerGun2" },
		{ Block = Vector3.new(199.4, 48.5, 42.9), Mesh = "TowerGun3" },
		{ Block = Vector3.new(-70.2, 52.55, 145.7), Mesh = "TowerGun4" },
	},
	TowerMuzzle = Vector3.new(0, 2.6, -5.9), -- moncong relatif tengah alas balok meriam menara
	TowerShot = {
		Range = Quests.PinewatchFort.TowerShot.Range,
		MinRange = Quests.PinewatchFort.TowerShot.MinRange,
		ArcDegrees = 54,
		Reload = Quests.PinewatchFort.TowerShot.Reload,
		WarnSeconds = Quests.PinewatchFort.TowerShot.WarnSeconds,
		Shots = Quests.PinewatchFort.TowerShot.Shots,
		ShotInterval = 0.35,
		Spread = Quests.PinewatchFort.TowerShot.Spread,
		Damage = Quests.PinewatchFort.TowerShot.Damage,
		MarkRadius = 9,
	},
	TowerGap = 1.5, -- jeda antar menara (detik)
	SafeShore = 45, -- kapal sedekat ini dari tepi kotak pulau tidak ditembak lagi (studs)
	-- Mendarat = berdiri di balok pulau (bukan di geladak) yang puncaknya setinggi ini ke atas.
	Landing = { MinHeight = -2.5, CastDown = 14 },

	-- ===== Babak 1: alarm & baterai =====
	Countdown = Quests.PinewatchFort.Countdown,
	ShortCountdown = Quests.PinewatchFort.ShortCountdown,
	Bell = {
		Frame = Vector3.new(28.5, 9.85, -84),
		Mesh = "AlarmBell",
		PivotHeight = 8.7,
		SwingDegrees = 32,
		Seconds = 0.32,
		Swings = 9,
	},
	Batteries = {
		{
			Name = "West Battery",
			Group = "BatteryWest",
			Place = "WestBattery",
			Guns = {
				{ Block = Vector3.new(-280.4, 14.4, -30.8), Mesh = "BatteryGun1" },
				{ Block = Vector3.new(-282.9, 14.4, -2.9), Mesh = "BatteryGun2" },
				{ Block = Vector3.new(-285.3, 14.4, 25), Mesh = "BatteryGun3" },
			},
			-- Kapal berputar pelan di depan baterai: Center = tengah lintasan yang dekat, Outward = arah laut lepas.
			Sea = { Center = Vector3.new(-478, 0, -20), Outward = Vector3.new(-1, 0, 0) },
		},
		{
			Name = "East Battery",
			Group = "BatteryEast",
			Place = "EastBattery",
			Guns = {
				{ Block = Vector3.new(281.8, 14.7, -12.5), Mesh = "BatteryGun4" },
				{ Block = Vector3.new(285.7, 14.7, 15.3), Mesh = "BatteryGun5" },
				{ Block = Vector3.new(289.6, 14.7, 43), Mesh = "BatteryGun6" },
			},
			Sea = { Center = Vector3.new(478, 0, -12), Outward = Vector3.new(1, 0, 0) },
		},
		{
			Name = "South Battery",
			Group = "BatterySouth",
			Place = "SouthBattery",
			Guns = {
				{ Block = Vector3.new(-59.3, 14.1, 234.5), Mesh = "BatteryGun7" },
				{ Block = Vector3.new(-31.3, 14.1, 236), Mesh = "BatteryGun8" },
				{ Block = Vector3.new(-3.3, 14.1, 237.4), Mesh = "BatteryGun9" },
			},
			Sea = { Center = Vector3.new(-41, 0, 428), Outward = Vector3.new(0, 0, 1) },
		},
	},
	-- Meriam rebutan. Mesh besarnya tetap terlihat; meriam yang bisa dipakai tidak terlihat dan menempel di belakangnya.
	Gun = {
		Stats = Quests.PinewatchFort.Gun,
		Mount = Vector3.new(0, 0.1, 4.5), -- letak meriam tak terlihat (kursinya 2,5 stud di belakangnya) dari tengah alas balok
		Muzzle = Vector3.new(0, 3.85, -7.2),
		PlateSize = Vector3.new(1, 0.2, 1),
	},
	Jam = {
		Radius = 8, -- peluru jatuh sedekat ini dari meriam = macet (studs)
		MaxPerBattery = Quests.PinewatchFort.Jam.MaxPerBattery,
		SafeSeconds = Quests.PinewatchFort.Jam.SafeSeconds,
		Hold = Quests.PinewatchFort.Jam.Hold,
		PromptDistance = 10,
		PromptOffset = Vector3.new(0, 2.5, 6.5),
		SmokeColor = Color3.fromRGB(70, 70, 74),
		SmokeRate = 14,
	},

	-- ===== Babak 2: dua Man o' War =====
	Fleet = {
		ShipId = "SkeletonManOWar",
		Ships = Quests.PinewatchFort.Fleet.Ships,
		TogetherFrom = Quests.PinewatchFort.Fleet.TogetherFrom,
		SecondDelay = Quests.PinewatchFort.Fleet.SecondDelay,
		NextDelay = Quests.PinewatchFort.Fleet.NextDelay,
		Health = Quests.PinewatchFort.Fleet.Health,
		HalfLength = 60, -- setengah panjang lintasan putar (studs)
		Depth = 84, -- lebar lintasan putar ke laut lepas
		-- Titik muncul: sejauh ini dari lintasannya (ke laut lepas, menyamping); dicoba berurutan sampai ada yang kosong.
		Spawn = {
			Out = { 300, 220, 150 } :: { number },
			Side = { 0, 170, -170 } :: { number },
		},
		RetryDelay = 5,
		Reach = 38,
		ArriveReach = 115, -- radius belok saat datang = SailSpeed / TurnSpeed (±96); lebih kecil = kapal berputar-putar
		SailSpeed = 25,
		PatrolSpeed = 11,
		Guns = Quests.PinewatchFort.Fleet.Guns,
		Spread = Quests.PinewatchFort.Fleet.Spread,
		ShipSpread = Quests.PinewatchFort.Fleet.ShipSpread,
		ShipDamage = Quests.PinewatchFort.Fleet.ShipDamage,
		-- Kapal kru hanya ditembak bila sedekat ini dan ada pemain di atasnya, jadi yang diparkir aman.
		ShipRange = 260,
		AboardDistance = 30,
		ShipShare = Quests.PinewatchFort.Fleet.ShipShare,
		BatteryPresence = 75, -- baterai ditembak bila ada pemain sedekat ini
		ImpactDamage = Quests.PinewatchFort.Fleet.ImpactDamage,
		ImpactRadius = Quests.PinewatchFort.Fleet.ImpactRadius,
		MarkRadius = 8,
		StuckSeconds = 60, -- belum sampai titik berikutnya selama ini: kapal dipindah
		PresenceDistance = 900, -- kapal baru datang bila ada pemain sejauh ini dari pulau (studs)
		TickInterval = 1,
	},
	ShowcaseSkipDelay = 3, -- contoh pulau tanpa laut: jeda sebelum lanjut ke Bone Warden (detik)

	-- ===== Babak 3: kapal kandas & Bone Warden =====
	Wreck = {
		Asset = "SkeletonManOWar",
		Position = Vector3.new(-4, 1, -346), -- pusat lambung, sama dengan contoh di WorldConfig.Showcase.Ships
		Yaw = 176,
		Pitch = 5,
		SlideFrom = Vector3.new(0, -3.2, 190), -- letak awal dari pose kandas, dalam kerangka kapal (haluan -Z)
		Seconds = 7,
		SeeDistance = 250, -- mulai saat ada pemain sedekat ini dari pantai, atau
		MaxWait = 45, -- setelah menunggu selama ini (detik)
		StartDelay = 3,
		Land = 1.2, -- jeda dari kandas sampai Bone Warden turun
		SameSpot = 60, -- contoh pulau sudah memajang kapal di titik ini
	},
	WardenSpot = "E01",

	-- ===== Babak 4: gerbang halaman Beacon =====
	Gates = {
		{ Mesh = "BeaconGateNorth", Block = Vector3.new(-11.7, 36.4, -16.4) },
		{ Mesh = "BeaconGateSouth", Block = Vector3.new(8.1, 36.4, 64.6) },
	},
	Gate = { Drop = 12.4, WallHeight = 14, OpenSeconds = 3 },

	-- ===== Side quest =====
	Fuse = {
		Position = Vector3.new(-160, 10.65, 2),
		Size = Vector3.new(1.2, 1.2, 2.4),
		Color = Color3.fromRGB(214, 170, 96),
	},
	Shot = { Position = Vector3.new(84, 14.6, 22), Size = Vector3.new(2.6, 2, 2.6), Color = Color3.fromRGB(70, 72, 78) },
	Cell = {
		Half = 4,
		Height = 8,
		BarGap = 1.6,
		BarWidth = 0.4,
		Color = Color3.fromRGB(66, 70, 78),
		OpenSeconds = 1,
		Drop = 8.6,
		Hold = 1,
		KeySpot = "E30",
	},
	TickInterval = 0.25,

	-- ===== Tanda peluru & kilat moncong di klien (QuestShellController) =====
	Shells = {
		MaxDistance = 900, -- dari kamera (studs)
		Lift = 0.6, -- di atas permukaan air / tanah
		Thickness = 0.2,
		RingColor = Color3.fromRGB(255, 96, 64),
		RingTransparency = 0.7,
		FillTransparency = 0.45,
		Glow = Color3.fromRGB(255, 150, 80),
		LightLevel = 2,
		FlashLevel = 3,
		FlashSize = 7,
		FlashSeconds = 0.18,
		ChargeSize = 2.2,
	},

	-- ===== Teks pemain (bahasa Inggris; objective maksimal 50 huruf) =====
	Text = {
		Title = "Pinewatch Fort",
		Objective = {
			Reach = "Reach the fort shore",
			Capture = "Capture the batteries",
			Sink = "Sink the Man o' War",
			Warden = "Defeat the Bone Warden",
			Beacon = "Light the Beacon",
		},
		Alarm = "Alarm! Skeleton reinforcements are coming!",
		Captured = "%s captured! Its cannons are yours.",
		AllCaptured = "All batteries captured! Man the cannons!",
		NoBattery = "The fleet is here! Capture a battery to fight back.",
		ShipComing = "Man o' War sailing toward the %s!",
		ShipSunk = "Man o' War sunk! One more to go.",
		FleetSunk = "The fleet is sunk!",
		ShowcaseSkip = "No open sea here: skipping the ship battle.",
		Wreck = "A third ship is running aground on the north beach!",
		WardenDown = "The Bone Warden is beaten! The Beacon gates are open.",
		Finished = "Pinewatch Fort is yours!",
		GunJammed = "A cannon is jammed! Repair it.",
		Repair = { Action = "Repair Cannon", Object = "Jammed Cannon" },
		Gunner = {
			Title = "Fuse and Shot",
			Collect = "Find a fuse and a crate of shot",
			Return = "Return to the Old Gunner",
			Ask = "I can still shoot! Bring me a fuse and a crate of shot.",
			Missing = "Still need that fuse and shot, friend!",
			Join = "Now we are talking! Count me in!",
			Fuse = { Action = "Pick Up", Object = "Cannon Fuse" },
			Shot = { Action = "Pick Up", Object = "Crate of Shot" },
			FuseFound = "You found the cannon fuse.",
			ShotFound = "You found the crate of shot.",
		},
		Prisoner = {
			Title = "The Fort Prisoner",
			Key = "Defeat the south yard guards for the key",
			Open = "Open the cell",
			Ask = "The guards in the south yard have the key!",
			KeyFound = "You found the cell key!",
			Join = "Freedom! I will guard your Fortress!",
			Cell = { Action = "Open the Cell", Object = "Prison Cell" },
		},
	},
}
