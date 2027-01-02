--!strict
-- Senjata: meriam kapal, senjata genggam, dan pukulan jarak dekat (vault Design/Ship_and_Fortress bagian 4,
-- Design/Entities_and_AI bagian 3). Damage per tool ada di ToolsConfig; musuh di EnemiesConfig. Angka awal *(AI)*.

local PlayerShip = require(script.Parent.Balancing.PlayerShip)
local Weapons = require(script.Parent.Balancing.Weapons)

return {
	AttackSpeed = Weapons.AttackSpeed,
	AttackSpeedByWeapon = Weapons.AttackSpeedByWeapon,
	-- Semua serangan yang boleh sambil jalan: kuda-kuda klipnya ditahan, badan melambat, dan kaki melangkah
	-- kecil-kecil searah gerak (user 2026-12-23). Diam = kaki benar-benar terkunci. Pelaksana: GameShared/AttackStepSimulation.
	-- Per gerak bisa diganti: WalkScale & LegsFreeAt di Config/Moves/<Tool>.
	AttackWalk = {
		Scale = Weapons.AttackWalkScale, -- senjata jarak dekat; senjata api: AimConfig.WalkScale. Bagian kecepatan jalan biasa (1 = tidak melambat, 0 = berhenti)
		BackScale = Weapons.AttackBackScale, -- pengali tambahan khusus arah mundur (1 = secepat arah lain, 0 = tidak bisa mundur; user 2026-12-29)
		SlowRate = 16, -- seberapa cepat badan melambat dari lari ke kecepatan di atas (per detik); makin kecil makin meluncur
		ReturnTurn = 12, -- sesudah tebasan skill, seberapa cepat badan berputar balik ke arah kamera (per detik)
		LegsDelay = 0.3, -- dtk sesudah CancelAt sebelum kaki berjalan lagi, supaya combo tidak terputus langkah
		-- Kuda-kuda semua serangan (juga saat diam): ditegakkan dari klipnya supaya lutut tidak terlalu menekuk.
		Stance = {
			KeepCrouch = 0.2, -- bagian jongkok klip yang dipertahankan (0 = berdiri tegak, 1 = sedalam klip)
			KeepLunge = 0.3, -- bagian dorongan pinggul ke depan/samping yang dipertahankan
			Spread = 0.45, -- setengah jarak kaki depan-belakang saat diam (studs)
			MaxStretch = 0.98, -- kaki paling lurus (1 = lurus penuh)
		},
		-- Langkah kecil saat menyerang sambil bergerak. Telapak tidak meluncur bila
		-- 2 x Along = kecepatan x CycleTime x GroundShare (kecepatan = 16 x Scale).
		Steps = {
			CycleTime = 0.52, -- dtk untuk satu langkah kanan + kiri; makin besar makin pelan & sedikit langkahnya
			GroundShare = 0.5, -- bagian waktu telapak menapak
			Reach = { Along = 0.5, Side = 0.4 }, -- setengah panjang langkah (studs): maju-mundur & ke samping
			Spread = 0.08, -- setengah jarak kaki depan-belakang selama melangkah (studs)
			Lift = 0.14, -- tinggi telapak terangkat (studs)
			Follow = 14, -- seberapa cepat langkah mulai, berhenti, & berganti arah (per detik)
		},
	},

	-- Peluru meriam (pemain & kapal musuh): melengkung, dihitung server, digambar klien.
	Cannonball = {
		Speed = 130, -- kecepatan datar (studs/dtk)
		Gravity = 70, -- studs/dtk²; makin besar, makin melengkung
		Radius = 1.2, -- ukuran peluru (studs)
		MaxFlightTime = 6, -- dtk
	},

	Cannon = {
		Damage = PlayerShip.Cannon.Damage,
		LandDamage = PlayerShip.Cannon.LandDamage,
		AmmoPerShot = PlayerShip.Cannon.AmmoPerShot,
		ReloadTime = PlayerShip.Cannon.ReloadTime,
		MinRange = PlayerShip.Cannon.MinRange,
		MaxRange = PlayerShip.Cannon.MaxRange,
		ConeDegrees = PlayerShip.Cannon.ConeDegrees,
		ActivationDistance = 5.5,
		ReachTolerance = 3, -- kru AI: selisih titik yang masih dihitung terjangkau (studs)

		-- Timing bar: penanda bolak-balik 0..1. Pusat zona di 0.5; lebar dalam fraksi bar.
		Timing = {
			Period = PlayerShip.Cannon.Timing.Period,
			PerfectWidth = PlayerShip.Cannon.Timing.PerfectWidth,
			NormalWidth = PlayerShip.Cannon.Timing.NormalWidth,
			LatencyTolerance = 1, -- selisih waktu klien yang masih diterima server (dtk)
		},
		Zones = PlayerShip.Cannon.Zones, -- pengali damage tiap zona
		MissScatter = PlayerShip.Cannon.MissScatter,

		Camera = {
			Height = 42,
			Distance = 34, -- di belakang meriam
			LookAhead = 70, -- titik yang dilihat di depan laras
			Smoothness = 10,
			TransitionTime = 0.4,
			SailTransparency = 0.85, -- layar kapal sendiri selama membidik, supaya tidak menutupi pandangan
		},

		-- Ukuran greybox meriam (bila model CannonId belum ada) & letak kursi penembak (studs).
		Build = {
			BaseSize = Vector3.new(3.4, 1.4, 3.4),
			BarrelLength = 6.6,
			BarrelDiameter = 1.8,
			BarrelHeight = 2.3, -- di atas dek
			SeatBack = 2.7, -- kursi di belakang pusat meriam; di kapal awal dua penembak duduk saling membelakangi (jarak 1,6)
			SeatSize = Vector3.new(2, 1, 2),
			JumpRestoreDelay = 0.15, -- dtk
		},

		-- Bidikan & HUD klien.
		Aim = {
			MarkerSize = 10, -- diameter penanda jatuh peluru
			MarkerHeight = 0.4, -- di atas permukaan laut
			TrajectoryDots = 10,
			DotSize = 0.9,
			PadAngleSpeed = 50, -- derajat/dtk (stik kanan)
			PadRangeSpeed = 80, -- studs/dtk (stik kanan)
			PadDeadzone = 0.25,
			ExitDebounce = 0.5, -- dtk sejak duduk sebelum E/Space boleh turun
			ExitDuration = 0.4,
		},
		Hud = { ResultSeconds = 0.9, ResultPop = 1.35 }, -- lama & lonjakan tulisan hasil tembakan
	},

	-- Senjata genggam (Flintlock, ...).
	Ranged = {
		AimTolerance = 3.5, -- tembakan tetap kena bila bidikan sedekat ini dari musuh (studs), menutup latensi
		TouchAssistDegrees = Weapons.TouchAssistDegrees, -- layar sentuh & gamepad: otomatis membidik musuh di sekitar tengah layar
		MouseAssistDegrees = Weapons.MouseAssistDegrees,
		CooldownSlack = 0.85, -- server menerima tembakan bila jeda >= UseCooldown x ini (toleransi latensi)
		MaxCastPasses = 8, -- berapa kali sinar dilanjutkan melewati benda tak terlihat / lantai dek sendiri
		InvisibleTransparency = 0.95, -- bagian yang setransparan ini dianggap tak terlihat & ditembus peluru
		DeckNormalY = 0.6, -- permukaan datar (dek) milik kapal pemain ditembus supaya tembakan dari dek tidak mentok
		AimSense = 1000, -- klien: jarak titik bidik bila tidak mengenai apa pun (studs)
	},

	Melee = {
		HitsShips = false, -- false = kapal musuh kebal pukulan jarak dekat
		MaxTargets = 1, -- musuh yang kena per ayunan (terdekat dulu)
		ConeDegrees = 50, -- ke kiri & kanan arah hadap pemain
		RangeSlack = 1, -- server menerima sasaran sedikit lebih jauh dari Range (latensi)
		PointBlank = 1.5, -- sasaran sedekat ini (datar) selalu kena, tanpa cek arah
		CooldownSlack = 0.85,
		ClientSenseExtra = 6, -- klien baru mengirim ayunan bila ada musuh sejauh Range + ini
	},

	-- Tulisan damage & bar HP musuh.
	Feedback = {
		NumberLifetime = 0.8, -- dtk
		HealthBarDistance = 90, -- bar HP musuh darat terlihat dari jarak ini (studs)
		ShipHealthBarDistance = 320,
		HealthBarNearDistance = 40, -- musuh darat yang belum terluka baru tampil bila sedekat ini
		ShipHealthBarNearDistance = 120,
		BarUpdateInterval = 0.1, -- dtk
		BarBaseOffset = 1.5, -- jarak bar di atas puncak musuh darat (studs)
		ShipBarBaseOffset = 4, -- di atas tiang kapal
		ShipBarMaxHeight = 26, -- paling tinggi sekian stud di atas lambung (tiang kapal besar melewati layar)
		NumberRise = 3.5, -- studs naik
		NumberJitter = 1.2, -- sebaran sisi kiri/kanan
		NumberSize = 22, -- px
		KillNumberSize = 34,
		TracerLifetime = 0.12, -- dtk
		TracerWidth = 0.15,
		SmokeLifetime = 0.9,
	},
}
