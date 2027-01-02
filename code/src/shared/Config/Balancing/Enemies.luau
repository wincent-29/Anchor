--!strict
-- MUSUH DARAT: satu baris per musuh. Tampilannya di EnemiesConfig, bentuk pelurunya di EnemyShotsConfig.
-- Musuh baru = 1 baris di sini + 1 entri di EnemiesConfig.Land. Angka awal *(AI)*.

-- Health = HP di layer 2 | Damage = per pukulan (musuh ranged: pukulan popor) | WalkSpeed = studs/dtk
-- AttackRange = studs | AttackWindup = dtk ancang-ancang, waktu untuk menghindar | AttackCooldown = dtk
-- DetectRange = mulai mengejar (studs) | LeashRange = berhenti mengejar sejauh ini dari tempat asalnya
-- Gold = untuk seluruh kru, dibagi rata | LootChance = 0..1 | KnockTaken = pengali dorongan yang diterima
-- stylua: ignore
local LAND = {
	Skeleton              = { Health = 90,  Damage = 12, WalkSpeed = 11.25, AttackRange = 5,  AttackWindup = 0.385, AttackCooldown = 1.155, DetectRange = 38, LeashRange = 120, Gold = 10,  LootChance = 0.5 },
	SkeletonGunner        = { Health = 90,  Damage = 12, WalkSpeed = 11.25, AttackRange = 5,  AttackWindup = 0.385, AttackCooldown = 1.155, DetectRange = 50, LeashRange = 120, Gold = 10,  LootChance = 0.5 },
	ArmoredSkeleton       = { Health = 130, Damage = 16, WalkSpeed = 11.25, AttackRange = 7,  AttackWindup = 0.462, AttackCooldown = 1.265, DetectRange = 38, LeashRange = 120, Gold = 18,  LootChance = 0.7 },
	ArmoredSkeletonGunner = { Health = 130, Damage = 16, WalkSpeed = 11.25, AttackRange = 5,  AttackWindup = 0.385, AttackCooldown = 1.155, DetectRange = 50, LeashRange = 120, Gold = 18,  LootChance = 0.7 },
	FogCaptain            = { Health = 200, Damage = 22, WalkSpeed = 12,    AttackRange = 6,  AttackWindup = 0.385, AttackCooldown = 1.045, DetectRange = 38, LeashRange = 120, Gold = 30,  LootChance = 0.9 },
	FogCaptainArbalest    = { Health = 200, Damage = 22, WalkSpeed = 11.25, AttackRange = 6,  AttackWindup = 0.385, AttackCooldown = 1.155, DetectRange = 54, LeashRange = 120, Gold = 30,  LootChance = 0.9 },
	BoneWarden            = { Health = 850, Damage = 30, WalkSpeed = 10.5,  AttackRange = 9,  AttackWindup = 0.66,  AttackCooldown = 1.485, DetectRange = 38, LeashRange = 120, Gold = 150, LootChance = 1,   KnockTaken = 0.2 },
	Drowned               = { Health = 90,  Damage = 16, WalkSpeed = 9.75,  AttackRange = 5,  AttackWindup = 0.495, AttackCooldown = 1.375, DetectRange = 34, LeashRange = 120, Gold = 10,  LootChance = 0.5, KnockTaken = 0.4 },
	DrownedHarpooner      = { Health = 90,  Damage = 16, WalkSpeed = 9.75,  AttackRange = 5,  AttackWindup = 0.495, AttackCooldown = 1.375, DetectRange = 34, LeashRange = 120, Gold = 10,  LootChance = 0.5, KnockTaken = 0.4 },
	BarnacledDrowned      = { Health = 130, Damage = 22, WalkSpeed = 9.75,  AttackRange = 7,  AttackWindup = 0.572, AttackCooldown = 1.485, DetectRange = 34, LeashRange = 120, Gold = 18,  LootChance = 0.7, KnockTaken = 0.3 },
	BarnacledHarpooner    = { Health = 130, Damage = 22, WalkSpeed = 9.75,  AttackRange = 5,  AttackWindup = 0.495, AttackCooldown = 1.375, DetectRange = 34, LeashRange = 120, Gold = 18,  LootChance = 0.7, KnockTaken = 0.3 },
	AbyssalDrowned        = { Health = 200, Damage = 26, WalkSpeed = 10.5,  AttackRange = 8,  AttackWindup = 0.495, AttackCooldown = 1.265, DetectRange = 34, LeashRange = 120, Gold = 30,  LootChance = 0.9, KnockTaken = 0.4 },
	AbyssalHarpooner      = { Health = 200, Damage = 26, WalkSpeed = 9.75,  AttackRange = 6,  AttackWindup = 0.495, AttackCooldown = 1.32,  DetectRange = 34, LeashRange = 120, Gold = 30,  LootChance = 0.9, KnockTaken = 0.4 },
	TideWarden            = { Health = 850, Damage = 34, WalkSpeed = 9,     AttackRange = 10, AttackWindup = 0.715, AttackCooldown = 1.65,  DetectRange = 34, LeashRange = 120, Gold = 150, LootChance = 1,   KnockTaken = 0.12 },
	Pirate                = { Health = 90,  Damage = 10, WalkSpeed = 12.75, AttackRange = 5,  AttackWindup = 0.352, AttackCooldown = 0.99,  DetectRange = 42, LeashRange = 120, Gold = 10,  LootChance = 0.5 },
	PirateGunner          = { Health = 90,  Damage = 10, WalkSpeed = 12.75, AttackRange = 5,  AttackWindup = 0.352, AttackCooldown = 0.99,  DetectRange = 42, LeashRange = 120, Gold = 10,  LootChance = 0.5 },
	Marauder              = { Health = 130, Damage = 14, WalkSpeed = 12.75, AttackRange = 5,  AttackWindup = 0.352, AttackCooldown = 0.935, DetectRange = 42, LeashRange = 120, Gold = 18,  LootChance = 0.7 },
	MarauderGunner        = { Health = 130, Damage = 14, WalkSpeed = 12,    AttackRange = 5,  AttackWindup = 0.352, AttackCooldown = 0.99,  DetectRange = 42, LeashRange = 120, Gold = 18,  LootChance = 0.7 },
	Corsair               = { Health = 200, Damage = 20, WalkSpeed = 13.5,  AttackRange = 7,  AttackWindup = 0.352, AttackCooldown = 0.88,  DetectRange = 42, LeashRange = 120, Gold = 30,  LootChance = 0.9 },
	CorsairGunner         = { Health = 200, Damage = 20, WalkSpeed = 12.75, AttackRange = 5,  AttackWindup = 0.352, AttackCooldown = 0.935, DetectRange = 42, LeashRange = 120, Gold = 30,  LootChance = 0.9 },
	BroadsideCaptain      = { Health = 850, Damage = 30, WalkSpeed = 11.25, AttackRange = 10, AttackWindup = 0.605, AttackCooldown = 1.43,  DetectRange = 42, LeashRange = 120, Gold = 150, LootChance = 1,   KnockTaken = 0.2 },
}

-- Senjata jarak jauh. Lebih mudah dihindari: naikkan Aim & Lock, turunkan Speed.
-- Damage = per peluru | Near = sasaran lebih dekat dari ini: ia mundur | Min..Max = jarak yang disukai
-- Range = paling jauh yang masih ditembak | Aim = dtk membidik | Lock = dtk terakhir bidikan, arahnya sudah terkunci
-- Reload = dtk mengisi | Speed = studs/dtk | Spread = derajat meleset | Radius = setengah lebar peluru (studs)
-- Pellets = peluru sekali tembak | Burst = tembakan beruntun
-- stylua: ignore
local SHOTS = {
	SkeletonGunner        = { Damage = 14, Near = 15, Min = 22, Max = 32, Range = 45, Aim = 0.75, Lock = 0.18, Reload = 2.2, Speed = 95,  Spread = 1.4, Radius = 0.5,  Pellets = 1, Burst = 1, BurstInterval = 0 },
	ArmoredSkeletonGunner = { Damage = 19, Near = 15, Min = 22, Max = 32, Range = 45, Aim = 0.72, Lock = 0.16, Reload = 2.0, Speed = 105, Spread = 1,   Radius = 0.5,  Pellets = 1, Burst = 1, BurstInterval = 0 },
	FogCaptainArbalest    = { Damage = 32, Near = 17, Min = 26, Max = 36, Range = 50, Aim = 0.95, Lock = 0.2,  Reload = 2.5, Speed = 125, Spread = 0.6, Radius = 0.65, Pellets = 1, Burst = 1, BurstInterval = 0 },
	DrownedHarpooner      = { Damage = 18, Near = 10, Min = 16, Max = 24, Range = 30, Aim = 0.78, Lock = 0.12, Reload = 2.4, Speed = 62,  Spread = 2,   Radius = 0.7,  Pellets = 1, Burst = 1, BurstInterval = 0 },
	BarnacledHarpooner    = { Damage = 24, Near = 10, Min = 16, Max = 24, Range = 30, Aim = 0.78, Lock = 0.12, Reload = 2.4, Speed = 66,  Spread = 1.6, Radius = 0.75, Pellets = 1, Burst = 1, BurstInterval = 0 },
	AbyssalHarpooner      = { Damage = 30, Near = 11, Min = 17, Max = 25, Range = 32, Aim = 0.8,  Lock = 0.12, Reload = 2.3, Speed = 74,  Spread = 1.2, Radius = 0.9,  Pellets = 1, Burst = 1, BurstInterval = 0 },
	PirateGunner          = { Damage = 10, Near = 9,  Min = 14, Max = 22, Range = 28, Aim = 0.6,  Lock = 0.12, Reload = 1.7, Speed = 120, Spread = 2.5, Radius = 0.45, Pellets = 1, Burst = 1, BurstInterval = 0 },
	MarauderGunner        = { Damage = 6,  Near = 5,  Min = 8,  Max = 14, Range = 18, Aim = 0.65, Lock = 0.12, Reload = 2.2, Speed = 100, Spread = 9,   Radius = 0.4,  Pellets = 6, Burst = 1, BurstInterval = 0 },
	CorsairGunner         = { Damage = 14, Near = 8,  Min = 12, Max = 20, Range = 26, Aim = 0.58, Lock = 0.12, Reload = 1.9, Speed = 125, Spread = 2,   Radius = 0.45, Pellets = 1, Burst = 2, BurstInterval = 0.28 },
}

return {
	Land = LAND,
	Shots = SHOTS,

	-- Pengali HP musuh per layer. Layer tanpa angka memakai layer di bawahnya.
	LayerHealth = { [2] = 1, [3] = 1.3, [4] = 1.6 },

	-- Pengali stat musuh darat per mode permainan.
	-- Health = HP maksimum | Damage = pukulan melee & tembakan | AttackSpeed = kecepatan serang (>1 lebih cepat) | ChaseSpeed = kecepatan jalan/mengejar
	ModeScaling = {
		Easy = { Health = 1, Damage = 1, AttackSpeed = 1, ChaseSpeed = 1 },
		Medium = { Health = 1.2, Damage = 1.15, AttackSpeed = 1.1, ChaseSpeed = 1.05 },
		Hard = { Health = 1.45, Damage = 1.35, AttackSpeed = 1.2, ChaseSpeed = 1.1 },
		Extreme = { Health = 1.75, Damage = 1.6, AttackSpeed = 1.35, ChaseSpeed = 1.15 },
	},

	BrokenAim = 0.8, -- bidikan batal (tersentak, sasaran terhalang): jeda sebelum membidik lagi

	-- ===== Mengejar & muncul lagi =====
	LayoutLeash = 130, -- pengganti LeashRange di pulau bertingkat (studs): mengejar ke seluruh pulau Tipe 1
	LeashKeepRatio = 1.3, -- target lama tetap dikejar sampai DetectRange x ini
	AlertSeconds = 8, -- setelah diserang dari jauh, mengejar penyerang selama ini
	AttackReachBonus = 1.5, -- toleransi jarak saat pukulan mendarat (studs)
	RespawnSeconds = 240, -- setelah mati
	RespawnClearDistance = 90, -- hanya muncul lagi bila tidak ada pemain sedekat ini (studs)
}
