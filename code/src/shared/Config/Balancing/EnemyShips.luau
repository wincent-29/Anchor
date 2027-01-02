--!strict
-- KAPAL MUSUH: satu baris per kapal. Tampilannya di EnemiesConfig.Ships. Angka awal *(AI)*.

-- Damage = per peluru | ReloadTime = dtk antar salvo | SalvoInterval = dtk antar peluru dalam satu salvo
-- Spread = peluru jatuh paling jauh sekian stud dari sasaran | FireRange = jarak tembak (studs)
-- FireArcDegrees = lebar sudut tembak dari samping | PreferredRange = jarak yang dijaga saat menembak
-- PatrolSpeed & ChaseSpeed = studs/dtk | TurnSpeed = rad/dtk | DetectRange & LoseRange = mulai & berhenti mengejar (studs)
-- stylua: ignore
local SHIPS = {
	PirateSloop        = { Health = 300,  Damage = 20, ReloadTime = 7,   SalvoInterval = 0.25, Spread = 14, FireRange = 190, FireArcDegrees = 42, PreferredRange = 110, PatrolSpeed = 18, ChaseSpeed = 40, TurnSpeed = 0.34, DetectRange = 450,  LoseRange = 700,  Gold = 60 },
	PirateBrigantine   = { Health = 600,  Damage = 22, ReloadTime = 7.5, SalvoInterval = 0.25, Spread = 15, FireRange = 190, FireArcDegrees = 42, PreferredRange = 120, PatrolSpeed = 17, ChaseSpeed = 37, TurnSpeed = 0.28, DetectRange = 450,  LoseRange = 700,  Gold = 120 },
	PirateGalleon      = { Health = 1000, Damage = 24, ReloadTime = 8,   SalvoInterval = 0.25, Spread = 16, FireRange = 190, FireArcDegrees = 42, PreferredRange = 130, PatrolSpeed = 15, ChaseSpeed = 34, TurnSpeed = 0.22, DetectRange = 450,  LoseRange = 700,  Gold = 220 },
	PirateManOWar      = { Health = 1600, Damage = 26, ReloadTime = 9,   SalvoInterval = 0.25, Spread = 17, FireRange = 190, FireArcDegrees = 42, PreferredRange = 140, PatrolSpeed = 13, ChaseSpeed = 31, TurnSpeed = 0.17, DetectRange = 450,  LoseRange = 700,  Gold = 400 },
	RaiderSloop        = { Health = 300,  Damage = 18, ReloadTime = 6,   SalvoInterval = 0.25, Spread = 16, FireRange = 190, FireArcDegrees = 42, PreferredRange = 110, PatrolSpeed = 24, ChaseSpeed = 54, TurnSpeed = 0.40, DetectRange = 3000, LoseRange = 5000, Gold = 90 },
	SkeletonSloop      = { Health = 300,  Damage = 20, ReloadTime = 7,   SalvoInterval = 0.25, Spread = 14, FireRange = 190, FireArcDegrees = 42, PreferredRange = 75,  PatrolSpeed = 15, ChaseSpeed = 34, TurnSpeed = 0.30, DetectRange = 450,  LoseRange = 700,  Gold = 60 },
	SkeletonBrigantine = { Health = 600,  Damage = 22, ReloadTime = 7.5, SalvoInterval = 0.25, Spread = 15, FireRange = 190, FireArcDegrees = 42, PreferredRange = 85,  PatrolSpeed = 14, ChaseSpeed = 31, TurnSpeed = 0.24, DetectRange = 450,  LoseRange = 700,  Gold = 120 },
	SkeletonGalleon    = { Health = 1000, Damage = 24, ReloadTime = 8,   SalvoInterval = 0.25, Spread = 16, FireRange = 190, FireArcDegrees = 42, PreferredRange = 100, PatrolSpeed = 12, ChaseSpeed = 28, TurnSpeed = 0.19, DetectRange = 450,  LoseRange = 700,  Gold = 220 },
	SkeletonManOWar    = { Health = 1600, Damage = 26, ReloadTime = 9,   SalvoInterval = 0.25, Spread = 17, FireRange = 190, FireArcDegrees = 42, PreferredRange = 115, PatrolSpeed = 11, ChaseSpeed = 25, TurnSpeed = 0.15, DetectRange = 450,  LoseRange = 700,  Gold = 400 },
	DrownedSloop       = { Health = 300,  Damage = 20, ReloadTime = 7,   SalvoInterval = 0.25, Spread = 14, FireRange = 190, FireArcDegrees = 42, PreferredRange = 95,  PatrolSpeed = 15, ChaseSpeed = 36, TurnSpeed = 0.30, DetectRange = 450,  LoseRange = 700,  Gold = 60 },
	DrownedBrigantine  = { Health = 600,  Damage = 22, ReloadTime = 7.5, SalvoInterval = 0.25, Spread = 15, FireRange = 190, FireArcDegrees = 42, PreferredRange = 105, PatrolSpeed = 14, ChaseSpeed = 33, TurnSpeed = 0.24, DetectRange = 450,  LoseRange = 700,  Gold = 120 },
	DrownedGalleon     = { Health = 1000, Damage = 24, ReloadTime = 8,   SalvoInterval = 0.25, Spread = 16, FireRange = 190, FireArcDegrees = 42, PreferredRange = 120, PatrolSpeed = 12, ChaseSpeed = 30, TurnSpeed = 0.19, DetectRange = 450,  LoseRange = 700,  Gold = 220 },
	DrownedManOWar     = { Health = 1600, Damage = 26, ReloadTime = 9,   SalvoInterval = 0.25, Spread = 17, FireRange = 190, FireArcDegrees = 42, PreferredRange = 135, PatrolSpeed = 11, ChaseSpeed = 27, TurnSpeed = 0.15, DetectRange = 450,  LoseRange = 700,  Gold = 400 },
}

return {
	Ships = SHIPS,

	-- ===== Kemunculan =====
	ChancePerCell = { [2] = 0.8, [3] = 0.8, [4] = 0.85 },
	MaxPerLayer = { [2] = 5, [3] = 8, [4] = 10 },
	-- Bobot undian kelas kapal per layer.
	ClassWeights = {
		[2] = { SkeletonSloop = 3, DrownedSloop = 3, PirateSloop = 4 },
		[3] = {
			SkeletonSloop = 2,
			SkeletonBrigantine = 2,
			DrownedSloop = 2,
			DrownedBrigantine = 2,
			PirateSloop = 2,
			PirateBrigantine = 2,
		},
		[4] = {
			SkeletonBrigantine = 2,
			SkeletonGalleon = 1,
			DrownedBrigantine = 2,
			DrownedGalleon = 1,
			PirateBrigantine = 2,
			PirateGalleon = 1,
		},
	},
	RespawnSeconds = 300,
	RespawnClearDistance = 700,
	FirstShotDelay = { Min = 1.5, Max = 3.5 }, -- jeda sebelum tembakan pertama setelah menemukan target (dtk)

	-- Musuh memilih sasaran di antara kapal kru.
	EnemyTargeting = { Keep = 80, Crowded = 250, MaxShare = 0.6 }, -- paling banyak 60% mengincar kapal yang sama

	-- Peluru kabut spesial kapal Skeleton & Drowned (meledak jadi awan kabut & memunculkan pasukan darat).
	FogCannonball = {
		Chance = 0.28, -- peluang tembakan kapal Skeleton/Drowned menjadi Fog Cannonball
		Count = { Min = 2, Max = 4 }, -- jumlah musuh yang muncul dari kabut per peluru
		Radius = 16, -- radius awan kabut & sebaran spawn (studs)
		Duration = 6, -- lama awan kabut bertahan (dtk)
		PinewatchBurst = { Min = 2, Max = 3 }, -- jumlah peluru kabut beruntun di Pinewatch Fort
		PinewatchInterval = { Min = 14, Max = 20 }, -- jeda antar salvo kabut di Pinewatch Fort (dtk)
		PinewatchSpawnPerBall = 2, -- jumlah Skeleton per Fog Cannonball di Pinewatch Fort
	},
}
