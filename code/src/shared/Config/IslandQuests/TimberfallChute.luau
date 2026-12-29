--!strict
-- Quest Timberfall Chute (alur: Server/Quests/TimberfallChute, vault Content_Lists/World_and_Enemies 2).
-- Vector3 = posisi Plan (relatif pusat permukaan tanah), dihitung dari Plans/TimberfallChutePlan. Balok dicari yang terdekat dari
-- titik ini, jadi geseran kecil di Studio tetap terpakai. Semua angka & teks *(AI)*.

local Quests = require(script.Parent.Parent.Balancing.Quests)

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

	-- ===== Babak 1: gerbang tebing =====
	-- Kerangka tiap gerbang = balok Barricade-nya: -Z ke arah pantai, +Z ke atas tebing, Y = 0 di lantai halaman.
	Gates = {
		{
			Barricade = Vector3.new(-61, 8, -163.3),
			BarricadeMesh = "Barricade1",
			Wedge = Vector3.new(-41.7, 8, -165.3),
			WedgeMesh = "Wedge1",
			Logs = {
				{ Position = Vector3.new(-85.9, 19.8, -127.1), Mesh = "DropLogs1" },
				{ Position = Vector3.new(-44.1, 19.8, -122.7), Mesh = "DropLogs2" },
			},
		},
		{
			Barricade = Vector3.new(155.7, 8, 112.4),
			BarricadeMesh = "Barricade2",
			Wedge = Vector3.new(149.7, 8, 130.8),
			WedgeMesh = "Wedge2",
			Logs = {
				{ Position = Vector3.new(133.1, 19.65, 75), Mesh = "DropLogs3" },
				{ Position = Vector3.new(112.1, 19.65, 111.4), Mesh = "DropLogs4" },
			},
		},
		{
			Barricade = Vector3.new(-159.6, 8, 115.1),
			BarricadeMesh = "Barricade3",
			Wedge = Vector3.new(-173.3, 8, 101.4),
			WedgeMesh = "Wedge3",
			Logs = {
				{ Position = Vector3.new(-115.5, 19.95, 111.6), Mesh = "DropLogs5" },
				{ Position = Vector3.new(-138.4, 19.95, 76.3), Mesh = "DropLogs6" },
			},
		},
	},
	-- Lintasan kayu gerbang dalam kerangka barikade (X dicerminkan untuk kayu di sisi kiri): bibir tanjakan -> kaki tanjakan -> barikade -> halaman.
	GateSlide = {
		Points = {
			Vector3.new(10.5, 12.8, 35.5),
			Vector3.new(7, 12.4, 27.7),
			Vector3.new(7, 0.2, 3.2),
			Vector3.new(6.5, 0, -1),
			Vector3.new(6, 0, -15),
		},
		HitIndex = 4, -- barikade hancur di titik ini
		Speed = 8, -- studs/dtk saat mulai
		Accel = 26,
		MaxSpeed = 46,
		FadeFrom = 0.86, -- mulai memudar di bagian akhir lintasan (0..1)
		Stagger = 0.3, -- kayu kedua menyusul (detik)
	},
	BarricadeWallHeight = 30, -- dinding tak terlihat di atas barikade supaya tidak bisa dilompati (studs)
	BarricadeFall = { Tilt = 82, Sink = 2.5, Seconds = 0.7 },
	-- Naik tebing lewat jalan lain juga dihitung: pusat badan di atas tinggi ini, di dalam persegi ini (studs dari pusat).
	Climbed = { Height = 21.5, HalfX = 165, HalfZ = 150 },
	-- Pasak latihan di pantai tempat datang: hanya memberi petunjuk.
	Practice = { Position = Vector3.new(28, 4, -252.2), Mesh = "Wedge6" },

	-- ===== Babak 2: menara derek =====
	TowersNeeded = 2,
	Towers = {
		{
			Position = Vector3.new(131, 19.7, -84),
			Group = "TowerNortheast",
			Mesh = "TowerNortheast",
			CableMesh = "CableNortheast",
			Cable = Vector3.new(64, 74, -60),
			Log = Vector3.new(142, 26.6, -20.1),
			LogMesh = "ChuteLog1",
			Switch = Vector3.new(153.8, 27, -28.2),
			SwitchMesh = "Switch1",
			SeaRail = Vector3.new(148.4, 27.05, -27.4),
		},
		{
			Position = Vector3.new(16, 19.55, 142),
			Group = "TowerSouth",
			Mesh = "TowerSouth",
			CableMesh = "CableSouth",
			Cable = Vector3.new(6.5, 74, 53),
			Log = Vector3.new(-48, 26.6, 144.2),
			LogMesh = "ChuteLog2",
			Switch = Vector3.new(-41.6, 27, 157),
			SwitchMesh = "Switch2",
			SeaRail = Vector3.new(-44.1, 27.05, 151.2),
		},
		{
			Position = Vector3.new(-118, 20.75, -96),
			Group = "TowerNorthwest",
			Mesh = "TowerNorthwest",
			CableMesh = "CableNorthwest",
			Cable = Vector3.new(-60.5, 74, -66),
			Log = Vector3.new(-144.2, 26.6, -30.4),
			LogMesh = "ChuteLog3",
			Switch = Vector3.new(-129.9, 27, -31.2),
			SwitchMesh = "Switch3",
			SeaRail = Vector3.new(-149.3, 27.05, -37.8),
		},
	},
	TowerRadius = 17, -- tiang & lantai sejauh ini dari sumbu menara ikut runtuh (studs)
	TowerFall = { Tilt = 22, Sink = 66, Seconds = 2.8 },
	CableFall = { Tilt = 50, Sink = 0, Seconds = 0.9 }, -- kabel putus: jatuh berayun dari puncak sangkar sambil memudar
	ChuteSlide = {
		Speed = 6,
		Accel = 20,
		MaxSpeed = 44,
		Radius = 2.6, -- jari-jari guling (studs)
		TraceStep = 3, -- jarak antar titik yang membaca tinggi lantai (studs)
		StopShort = 12, -- mengenai menara sejauh ini dari sumbunya
	},
	-- Rel belum dipindah: kayu meluncur ke arah laut dan jatuh dari tebing. X = maju, Y = naik dari letak semula.
	MissSlide = {
		Points = { Vector2.new(16, 0), Vector2.new(34, -7), Vector2.new(50, -24) },
		Speed = 6,
		Accel = 22,
		MaxSpeed = 44,
		FadeFrom = 0.8,
	},
	MissReplaceSeconds = 6,
	ReplaceClearance = 12, -- kayu pengganti belum padat bila ada pemain sedekat ini (studs)
	SwitchSeconds = 0.6,

	-- ===== Babak 3: kapten & sangkar =====
	Captain = { Spot = "E01", ReinforceAt = Quests.TimberfallChute.ReinforceAt }, -- bala bantuan datang saat HP kapten sebagian ini
	LastWedge = Vector3.new(-3, 44, -20),
	CageFall = { Tilt = 9, Sink = 44, Seconds = 2.4 },
	CageDust = Vector3.new(30, 4, 30),
	CageSettle = 0.4, -- jeda dari sangkar roboh sampai Beacon terbuka (detik)

	-- ===== Babak 4: peti & kabel turun =====
	Chest = {
		Block = Vector3.new(19, 43.5, -34),
		Mesh = "LegendaryChest",
		Hop = 1.4,
		HopSeconds = 0.35,
		RewardDelay = 0.5,
		Color = Color3.fromRGB(255, 206, 110),
		LightRange = 22,
		LightBrightness = 1.6,
		SparkSeconds = 5,
		SparkRate = 18,
	},
	Ride = {
		MaxThickness = 1.45, -- kabel turun = balok Cable yang lebih tipis dari ini (kabel peluncur 1,6; kabel derek 1,8)
		Speed = 50,
		StartSpeed = 14,
		Accel = 30,
		StartAt = 5, -- lompati tiang di ujung atas (studs)
		EndBack = 4.5, -- turun sebelum tiang di ujung bawah (studs)
		Hang = 2.6, -- badan bergantung sejauh ini di bawah kabel
		Sag = 2.2, -- lendutan kabel di tengah, sama dengan mesh-nya
		Clearance = 3.6, -- tinggi badan paling rendah di atas atap / tumpukan kayu di bawah kabel
		Samples = 48,
		LiftStep = 1.1, -- perubahan tinggi terbesar antar titik lintasan (studs)
		Blend = 0.25, -- perpindahan halus dari tempat berdiri ke kabel (detik)
		PromptHeight = 3,
		TopFloor = 44,
	},

	-- ===== Side quest =====
	HailDistance = 45, -- NPC memanggil pemain sedekat ini
	GuardHeight = 2, -- titik pivot badan guard di atas lantai
	Bram = {
		Roof = Vector3.new(277.7, 18, -22.9), -- tepi atap Sawmill, terlihat dari halaman
		Path = { Vector3.new(278.3, 18, -16.4), Vector3.new(278.3, 4, -16.4) }, -- melewati bibir atap lalu turun
		LowerSeconds = 1.8,
		Rope = Vector3.new(282.1, 4, -18.6), -- kaki tali katrol di dinding selatan
		RopeHeight = 14.4,
		RopeWidth = 0.45,
		RopeColor = Color3.fromRGB(196, 170, 120),
		PegSize = Vector3.new(1.4, 1.6, 1.4),
		PegColor = Color3.fromRGB(104, 76, 54),
	},
	Mira = {
		Deck = Vector3.new(-127.5, 33.5, 217.9),
		Logs = {
			{
				Log = Vector3.new(-114.3, 10, 213.7),
				Mesh = "MiraLog1",
				Wedge = Vector3.new(-108.8, 10.5, 214.5),
				WedgeMesh = "Wedge4",
			},
			{
				Log = Vector3.new(-116, 10, 225.6),
				Mesh = "MiraLog2",
				Wedge = Vector3.new(-110.5, 10.5, 226.4),
				WedgeMesh = "Wedge5",
			},
		},
		Roll = { Length = 38, Speed = 3, Accel = 15, MaxSpeed = 30, Radius = 3.6, TraceStep = 3, FadeFrom = 0.8 },
		-- Tangga yang bisa dipanjat, dalam kerangka lantai menara (mesh tangganya di sisi +X).
		Ladder = { Offset = Vector3.new(10.6, -11, 0), Height = 24 },
		ComeDownAfter = 12, -- Mira turun sendiri bila belum ada yang naik (detik)
		Path = {
			Vector3.new(-119.1, 34.5, 219.1),
			Vector3.new(-115.1, 34.5, 219.6),
			Vector3.new(-115.1, 10.5, 219.6),
			Vector3.new(-112.6, 10.5, 220),
		},
		LowerSeconds = 3,
	},

	-- ===== Kayu & efek =====
	LogHit = { Radius = 8, Damage = Quests.TimberfallChute.LogDamage }, -- musuh yang tersapu kayu; pemain tidak pernah terluka
	TowerHit = { Radius = 26, Damage = Quests.TimberfallChute.TowerDamage }, -- musuh di bawah menara yang runtuh
	WedgePop = { Seconds = 0.9, Out = 16, Up = 9, Spin = 540 },
	CutHold = 1,
	SwitchHold = 0.5,
	LogPromptDistance = 11,
	Burst = {
		Seconds = 0.45, -- lama debu keluar
		Life = 1.6,
		Rate = 70,
		DustSize = 7,
		DustColor = Color3.fromRGB(168, 140, 112),
		Splinters = 9,
		SplinterSize = Vector3.new(0.45, 0.35, 2.6),
		SplinterColor = Color3.fromRGB(150, 104, 72),
		SplinterSpeed = 26,
		SplinterSeconds = 1.1,
		Gravity = 70,
	},
	FrameTime = 1 / 30, -- jeda antar langkah gerak benda (detik)
	TickInterval = 0.25, -- pemeriksaan kapten & pemain yang naik (detik)
	MarkerInterval = 2, -- penanda tujuan pindah ke yang terdekat (detik)

	-- ===== Teks pemain (bahasa Inggris; objective maksimal 50 huruf) =====
	Text = {
		Title = "Timberfall Chute",
		Objective = {
			Gate = "Fell a timber wedge to climb the bluff",
			Towers = "Redirect two chutes into the winch towers",
			Captain = "Defeat the Broadside Captain",
			Wedge = "Cut the last wedge to drop the cage",
			Beacon = "Light the Beacon at Timberfall Peak",
		},
		CutWedge = { Action = "Cut Wedge", Object = "Timber Wedge" },
		Switch = { Action = "Switch Track", Object = "Chute Lever" },
		Release = { Action = "Release Log", Object = "Chute Log" },
		LastWedge = { Action = "Cut Wedge", Object = "Last Wedge" },
		Ride = { Action = "Ride Chute", Object = "Zipline" },
		GateOpen = "The gate is smashed! Climb the bluff.",
		TowerDown = "A winch tower is down! One cable left.",
		TowersDown = "Both winch towers are down!",
		Reinforcements = "The captain calls for backup!",
		CaptainDown = "The captain is beaten! Cut the last wedge.",
		CaptainDownEarly = "The captain is beaten! Bring down the towers.",
		CageDown = "The cage is down! Light the Beacon.",
		Finished = "Timberfall is free! Ride a chute to the shore.",
		Practice = "Yellow wedges hold back timber. Cut one at a cliff gate!",
		Missed = "The log missed the tower. Switch the track first!",
		TrackSet = "The track now points at the tower.",
		Bram = {
			Title = "Free Sawyer Bram",
			Raiders = "Defeat the Raiders at the Sawmill Yard",
			Rope = "Cut the hoist rope to lower Bram",
			Talk = "Talk to Sawyer Bram",
			Hail = "Up here! The Raiders stranded me on this roof!",
			Busy = "Beat the Raiders in the yard first!",
			Lowered = "Solid ground at last! Come and see me.",
			Join = "I cut timber, and I can cut Raiders too. Count me in!",
			Cut = { Action = "Cut Rope", Object = "Hoist Rope" },
		},
		Mira = {
			Title = "Clear Mira's Tower",
			Wedges = "Cut two wedges to clear Mira's ladder",
			Talk = "Talk to Lookout Mira",
			Hail = "Hey! Those logs are blocking my ladder!",
			Clear = "The ladder is clear! Come on up!",
			Down = "Never mind, I'm coming down to you!",
			Join = "Nobody spots a sail before I do. I'm in!",
			Cut = { Action = "Cut Wedge", Object = "Ladder Wedge" },
		},
	},
}
