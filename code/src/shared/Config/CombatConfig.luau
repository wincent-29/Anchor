--!strict
-- Senjata: meriam kapal, senjata genggam, dan pukulan jarak dekat (vault Design/Ship_and_Fortress bagian 4,
-- Design/Entities_and_AI bagian 3). Damage per tool ada di ToolsConfig; musuh di EnemiesConfig. Angka awal *(AI)*.

return {
	-- Semua serangan yang boleh sambil jalan: kuda-kuda klipnya ditahan, badan melambat, dan kaki melangkah
	-- kecil-kecil searah gerak (user 2026-12-23). Diam = kaki benar-benar terkunci. Pelaksana: GameShared/AttackStepSimulation.
	-- Per gerak bisa diganti: WalkScale & LegsFreeAt di Config/Moves/<Tool>.
	AttackWalk = {
		Scale = 0.55, -- bagian kecepatan jalan biasa (1 = tidak melambat, 0 = berhenti)
		LegsDelay = 0.15, -- dtk sesudah CancelAt sebelum kaki melangkah lagi, supaya combo tidak terputus langkah
		Steps = {
			CycleTime = 0.32, -- dtk untuk satu langkah kanan + kiri; makin kecil makin cepat
			GroundShare = 0.5, -- bagian waktu telapak menapak. Tidak meluncur bila 2 x Along = laju badan x CycleTime x ini
			Reach = { Along = 0.7, Side = 0.5 }, -- setengah panjang langkah (studs): maju-mundur & ke samping
			Gather = 0.2, -- kuda-kuda dirapatkan sebanyak ini (0..1) selama melangkah, supaya kaki depan tidak terentang lurus
			Lift = 0.2, -- tinggi telapak terangkat (studs)
			HipDrop = 0.08, -- pinggul turun sedikit supaya kaki depan tetap sampai ke tanah (studs)
			MaxStretch = 0.95, -- kaki paling lurus (1 = lurus penuh); makin besar makin mudah lututnya menyentak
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
		Damage = 60, -- ke kapal musuh, sebelum dikali zona timing bar
		LandDamage = 20, -- ke musuh darat, sebelum dikali zona timing bar
		AmmoPerShot = 1, -- Cannonball dari Backpack
		ReloadTime = 3, -- dtk
		MinRange = 40,
		MaxRange = 240, -- studs
		ConeDegrees = 40, -- batas bidik ke kiri & kanan laras
		ActivationDistance = 7,
		ReachTolerance = 3, -- kru AI: selisih titik yang masih dihitung terjangkau (studs)

		-- Timing bar: penanda bolak-balik 0..1. Pusat zona di 0.5; lebar dalam fraksi bar.
		Timing = {
			Period = 1.8, -- dtk untuk satu kali bolak-balik
			PerfectWidth = 0.14,
			NormalWidth = 0.62, -- termasuk zona Sempurna; di luarnya = meleset
			LatencyTolerance = 1, -- selisih waktu klien yang masih diterima server (dtk)
		},
		-- Pengali damage tiap zona: Balancing.CannonZones.
		MissScatter = { Min = 22, Max = 36 }, -- tembakan meleset jatuh sejauh ini di samping bidikan (studs)

		Camera = {
			Height = 42,
			Distance = 34, -- di belakang meriam
			LookAhead = 70, -- titik yang dilihat di depan laras
			Smoothness = 10,
			TransitionTime = 0.4,
		},

		-- Ukuran greybox meriam (bila model CannonId belum ada) & letak kursi penembak (studs).
		Build = {
			BaseSize = Vector3.new(3, 1, 3),
			BarrelLength = 5,
			BarrelDiameter = 1.4,
			BarrelHeight = 1.6, -- di atas dek
			SeatBack = 2.5, -- kursi di belakang pusat meriam; dua meriam sejajar = jangan sampai kursinya bertumpuk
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
		Hud = {
			BarWidth = 380,
			BarHeight = 28,
			BottomOffset = 96, -- jarak bar dari tepi bawah (di atas Hotbar)
			ResultSeconds = 0.9,
		},
	},

	-- Senjata genggam (Flintlock, ...).
	Ranged = {
		AimTolerance = 3.5, -- tembakan tetap kena bila bidikan sedekat ini dari musuh (studs), menutup latensi
		TouchAssistDegrees = 22, -- layar sentuh & gamepad: otomatis membidik musuh di sekitar tengah layar
		MouseAssistDegrees = 2,
		CooldownSlack = 0.85, -- server menerima tembakan bila jeda >= UseCooldown x ini (toleransi latensi)
		MaxCastPasses = 8, -- berapa kali sinar dilanjutkan melewati benda tak terlihat / lantai dek sendiri
		InvisibleTransparency = 0.95, -- bagian yang setransparan ini dianggap tak terlihat & ditembus peluru
		DeckNormalY = 0.6, -- permukaan datar (dek) milik kapal pemain ditembus supaya tembakan dari dek tidak mentok
		AimSense = 1000, -- klien: jarak titik bidik bila tidak mengenai apa pun (studs)
	},

	Melee = {
		HitsShips = false, -- false = kapal musuh kebal pukulan jarak dekat
		ConeDegrees = 70, -- ke kiri & kanan arah hadap pemain
		RangeSlack = 2, -- server menerima sasaran sedikit lebih jauh dari Range (latensi)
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
		NumberRise = 3.5, -- studs naik
		NumberJitter = 1.2, -- sebaran sisi kiri/kanan
		NumberSize = 22, -- px
		KillNumberSize = 34,
		TracerLifetime = 0.12, -- dtk
		TracerWidth = 0.15,
		SmokeLifetime = 0.9,
	},
}
