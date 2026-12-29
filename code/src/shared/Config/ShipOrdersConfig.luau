--!strict
-- Perintah kapal (Captain's Wheel): Sail to Mark, Combat, dan armada sekutu (vault Design/Ship_and_Fortress 7).
-- Pelaksana: ShipOrderService (perintah), Fleet/* (rute & sasaran), FleetService (kapal sekutu). Angka awal *(AI)*.

local EnemyShips = require(script.Parent.Balancing.EnemyShips)
local PlayerShip = require(script.Parent.Balancing.PlayerShip)
local Team = require(script.Parent.Balancing.Team)
local EnemiesTypes = require(script.Parent.EnemiesConfig)

export type Captain = {
	DisplayName: string, -- tampil di atas kapalnya
	Color: Color3, -- greybox: baju awaknya
}

return {
	ThinkInterval = 0.2, -- dtk antar keputusan
	-- Perintah baru berlaku sekian detik kemudian, supaya server & klien mulai membelok di langkah yang sama.
	ApplyDelay = 0.12,
	SteerFullAngle = 0.5, -- selisih arah (rad) yang membuat kemudi dibanting penuh
	SteerDamping = 0.45, -- meredam ayunan: makin besar makin cepat kemudi diluruskan

	Mark = { MaxDistance = 7000 }, -- jarak terjauh tanda dari pusat peta (studs)

	-- Autopilot menuju tanda.
	Sail = {
		CrewSpeedRatio = PlayerShip.CrewSpeedRatio,
		SoloSpeedRatio = PlayerShip.SoloSpeedRatio,
		TurningSpeedRatio = 0.25, -- kecepatan paling pelan saat berbelok tajam (fraksi kecepatan jelajah)
		SlowdownRate = 10, -- studs/dtk²; makin kecil makin awal kapal melambat sebelum tujuan
		WaypointReach = 50, -- titik rute dianggap tercapai (studs)
		SeaReach = 20, -- jarak berhenti dari tanda di laut
		ApproachReach = 25, -- jarak ke titik ancang-ancang sebelum merapat ke pulau
		OffCourseSeconds = 2, -- rute dihitung ulang bila terhalang selama ini
		StuckSeconds = 2, -- kandas selama ini = kru mendorong kapal sendiri
		MaxPushes = 3, -- kandas lebih dari ini = menyerah
		AvoidShipRange = 240, -- autopilot Sail to Mark mulai menghindari kapal lain sedekat ini (studs)
	},

	-- Lepas sandar: keluar lurus sejauh ini sebelum boleh berbelok (Fleet/Departure).
	Departure = {
		DockRadius = 45, -- sedekat ini dari dermaga Fort = sedang sandar
		DockDistance = 45,
		LandDistance = 30, -- sedekat ini dari pulau = sedang merapat
		ShoreDistance = 18,
		Speed = 22,
		TimeoutSeconds = 14,
	},

	-- Pulang ke dermaga Fort: masuk lurus menyusuri sisi jetty (studs dari titik spawn kapal).
	Docking = {
		SideOffset = 2, -- menjauhi jetty
		ApproachDistance = 80, -- titik ancang-ancang di laut
		Overrun = 18, -- titik bidik di belakang dermaga; kapal berhenti Sail.SeaReach sebelumnya
		Reach = 8, -- harus setepat ini di titik ancang-ancang
	},

	-- Merapat ke pulau setelah tiba di titik ancang-ancang: maju pelan sampai air dangkal.
	Landing = {
		Speed = 10,
		AlignDegrees = 20, -- arah kapal harus selurus ini dulu sebelum maju
		StopGap = 4, -- jarak haluan ke air dangkal saat berhenti (studs)
		HalfWidth = 6, -- jarak sinar pemeriksa kiri & kanan dari tengah haluan
		TimeoutSeconds = 45,
	},

	-- Peta pantai & karang asli (Fleet/ShallowMap), diukur sekali setelah peta jadi.
	Shallows = {
		CellSize = 10,
		Margin = 180, -- sejauh ini di luar tepi pulau masih diukur (karang lepas pantai)
		Reach = 60, -- jarak ke dangkal dicatat sejauh ini; minimal Route.SoftClearance
		RaysPerStep = 400, -- sinar per frame
	},

	-- Pencari rute di laut (Fleet/SeaRoute).
	Route = {
		CellSize = 60, -- makin kecil makin teliti & berat
		HardClearance = 24, -- lebih dekat dari ini ke daratan = tidak boleh dilewati (studs)
		SoftClearance = 60, -- sedekat ini masih boleh, tetapi dihindari
		SoftCost = 3, -- pengali ongkos di dekat daratan & kabut
		FreeRadius = 95, -- di sekitar titik mulai & tujuan hanya daratannya sendiri yang menghalangi
		LandMargin = 6, -- jarak daratan yang tetap menghalangi di dalam FreeRadius
		FogMargin = 90, -- jarak dari sel terkunci yang dihindari
		SampleStep = 10, -- kerapatan pemeriksaan garis lurus
		MaxNodes = 60000,
	},

	Combat = {
		SearchRadius = 700, -- musuh dicari sejauh ini dari kapal utama (studs)
		Leash = 1400, -- tidak mengejar musuh sejauh ini dari tempat perintah diberikan
		RetreatHealthRatio = 0.3, -- HP di bawah ini: kapal utama menjauh dulu
		ReturnHealthRatio = 0.5, -- HP segini: bertarung lagi
		RetreatRange = 450, -- menjauh sampai musuh terdekat sejauh ini
		-- Cara kapal utama bermanuver (ShipBrain). Menembaknya tetap oleh pemain & kru AI.
		Flagship = {
			DisplayName = "Flagship",
			Health = 0,
			PatrolSpeed = 18,
			ChaseSpeed = 50,
			TurnSpeed = 0.7,
			DetectRange = 700,
			LoseRange = 1400,
			PreferredRange = 115,
			FireRange = 0,
			FireArcDegrees = 0,
			ReloadTime = 0,
			Damage = 0,
			Spread = 0,
			Gold = 0,
			Color = Color3.new(1, 1, 1),
		} :: EnemiesTypes.ShipEnemy,
	},

	-- Skor memilih sasaran: jarak dikurangi bonus di bawah; terkecil menang.
	Targeting = {
		Keep = 80, -- sasaran yang sedang dilawan
		AttackingFlagship = 120, -- musuh yang mengincar kapal utama
		Weak = 60, -- HP musuh di bawah WeakRatio
		WeakRatio = 0.4,
		Taken = 600, -- sudah dilawan kapal lain: baru dikeroyok bila tidak ada musuh lain
	},
	EnemyTargeting = EnemyShips.EnemyTargeting,

	-- Kapal sekutu. Awaknya tetap di kapal mereka sendiri.
	-- Perbaikan kapal sekutu di dermaga Fortress, dibayar Gold (FleetRepairService). Di laut HP sekutu tidak pulih.
	FleetRepair = {
		GoldPerHealth = Team.AllyShips.GoldPerHealth,
		GoldPerPour = 5,
		PourInterval = 0.12, -- dtk antar tuangan selama tombol ditahan
		Radius = 450, -- sekutu harus sedekat ini dari dermaga (studs)
		CalmSeconds = 10, -- dtk sejak terakhir bertarung / tertembak
		RefreshInterval = 0.5,
		Post = {
			Position = Vector3.new(-5, 6, -138), -- tepi jetty, seberang kapal (dunia)
			Size = Vector3.new(1.5, 4, 1.5),
			Color = Color3.fromRGB(80, 170, 200),
			ActivationDistance = 8,
			LabelDistance = 90,
			LabelWidth = 18, -- muat satu baris nama kapten + HP
		},
	},

	Fleet = {
		StartingFleet = {} :: { string }, -- kunci Captains yang langsung ikut; kosong = lewat panel DEV sampai unlock Lobby ada
		MaxShips = Team.AllyShips.MaxShips,
		ShipId = "StarterShip", -- model & letak meriam (Config.Ships.Stats)
		Captains = {
			Mira = { DisplayName = "Captain Mira", Color = Color3.fromRGB(70, 160, 150) },
			Doyle = { DisplayName = "Captain Doyle", Color = Color3.fromRGB(214, 160, 70) },
		} :: { [string]: Captain },
		CaptainOrder = { "Mira", "Doyle" },

		Ship = {
			DisplayName = "Ally",
			Health = Team.AllyShips.Health,
			PatrolSpeed = Team.AllyShips.PatrolSpeed,
			ChaseSpeed = Team.AllyShips.ChaseSpeed,
			TurnSpeed = Team.AllyShips.TurnSpeed,
			DetectRange = 700,
			LoseRange = 1400,
			PreferredRange = Team.AllyShips.PreferredRange,
			FireRange = Team.AllyShips.FireRange,
			FireArcDegrees = 42,
			ReloadTime = Team.AllyShips.ReloadTime,
			Damage = Team.AllyShips.Damage,
			Spread = Team.AllyShips.Spread,
			SinkDepth = 40,
			SinkSeconds = 4,
			Gold = 0,
			Color = Color3.new(1, 1, 1),
		} :: EnemiesTypes.ShipEnemy,

		-- Tempat mengawal, lokal kapal utama (haluan = -Z). Dicoba berurutan sampai ada yang bebas daratan.
		EscortSlots = {
			Vector3.new(85, 0, 50),
			Vector3.new(-85, 0, 50),
			Vector3.new(0, 0, 125),
			Vector3.new(55, 0, 190),
			Vector3.new(-55, 0, 190),
		},
		EscortSeparation = 68, -- lebih dekat dari ini ke kapal kru lain = menyingkir dulu (studs)
		EscortSlotOrder = 40, -- tiap urutan slot berikutnya dianggap sejauh ini lebih jauh (studs)
		EscortSlotKeep = 60, -- pindah ke slot lain hanya bila sedekat ini lebih dekat (studs)
		LaneLength = 220, -- jalur di depan haluan kapal utama yang harus dikosongkan (studs)
		EscortReach = 22, -- sudah di tempatnya bila sedekat ini
		EscortCatchUp = 0.35, -- tambahan kecepatan per stud ketinggalan
		EscortMaxSpeed = 64, -- sedikit di atas kapal utama supaya bisa menyusul
		DefendRadius = 350, -- di luar Combat: hanya membalas musuh yang menyerang sedekat ini
		FightLeash = 800, -- tidak bertarung lebih jauh dari ini dari kapal utama
		TeleportDistance = 1100, -- tertinggal sejauh ini = dipindah ke belakang kapal utama
		TeleportBehind = { 260, 340, 420, 180 } :: { number },
		SpawnDistances = { 130, 190, 260 } :: { number },
		RetreatHealthRatio = Team.AllyShips.RetreatHealthRatio,
		ReturnHealthRatio = Team.AllyShips.ReturnHealthRatio,

		-- Greybox awak: berdiri di dek, tidak bisa turun. Titik pertama = juru mudi.
		CrewSpots = { Vector3.new(0, 3.5, 11), Vector3.new(-2, 3.5, 5), Vector3.new(2, 3.5, 5) },
		CrewSize = Vector3.new(2, 3, 1),
		CrewHeadSize = 1.3,
	},
}
