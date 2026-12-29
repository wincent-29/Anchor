--!strict
-- Senjata jarak jauh musuh darat, per EnemyId (vault Design/Entities_and_AI 3.1, Architecture/Dynamic_Algorithms 4.23).
-- Pelaksana: Server/Enemies/Shooter (membidik, menembak, mengisi) & Projectiles; gambarnya Client/Enemies/EnemyShots.
-- Tempat berdiri & siapa yang aktif menembak: SquadConfig.Shooter & Modes. Pukulan jarak dekatnya tetap EnemiesConfig.
-- Musuh ranged lebih kuat: naikkan Damage / Speed, turunkan Reload / Aim. Lebih mudah dihindari: naikkan Aim & Lock.
-- Angka *(AI)*.

export type Shot = {
	Visual: string, -- "Bolt" (anak panah busur silang), "Throw" (senjatanya sendiri yang dilempar), "Ball" (peluru mesiu)
	Damage: number, -- per peluru
	Near: number, -- sasaran lebih dekat dari ini = mundur (studs)
	Min: number, -- jarak yang disukai
	Max: number,
	Range: number, -- paling jauh yang masih ditembak
	Aim: number, -- dtk membidik sebelum menembak
	Lock: number, -- dtk terakhir bidikan: arahnya sudah terkunci (saatnya menghindar)
	Reload: number, -- dtk mengisi; ia rentan & tidak menembak
	Speed: number, -- studs/dtk
	Gravity: number, -- studs/dtk²; makin besar makin melengkung
	Radius: number, -- setengah lebar peluru untuk mengenai badan (studs)
	Spread: number, -- derajat meleset paling jauh
	Pellets: number, -- peluru sekali tembak
	Burst: number, -- tembakan beruntun
	BurstInterval: number, -- dtk antar tembakan beruntun
	Muzzle: Vector3, -- ujung senjata dari pusat badan (x tinggi badan)
}

local CROSSBOW_MUZZLE = Vector3.new(0.12, 0.13, -0.4)
local THROW_MUZZLE = Vector3.new(0.26, 0.38, -0.4)
local PISTOL_MUZZLE = Vector3.new(0.2, 0.22, -0.35)

return {
	Weapons = {
		-- Skeleton d1-d2: busur silang. Jauh & cepat, mengisinya lama.
		SkeletonGunner = {
			Visual = "Bolt",
			Damage = 14,
			Near = 15,
			Min = 22,
			Max = 32,
			Range = 45,
			Aim = 0.95,
			Lock = 0.2,
			Reload = 2.8,
			Speed = 95,
			Gravity = 14,
			Radius = 0.5,
			Spread = 1.4,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = CROSSBOW_MUZZLE,
		},
		ArmoredSkeletonGunner = {
			Visual = "Bolt",
			Damage = 19,
			Near = 15,
			Min = 22,
			Max = 32,
			Range = 45,
			Aim = 0.9,
			Lock = 0.18,
			Reload = 2.6,
			Speed = 105,
			Gravity = 14,
			Radius = 0.5,
			Spread = 1,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = CROSSBOW_MUZZLE,
		},
		-- Fog Captain: paling jauh & paling sakit, bidikannya lama.
		FogCaptainArbalest = {
			Visual = "Bolt",
			Damage = 32,
			Near = 17,
			Min = 26,
			Max = 36,
			Range = 50,
			Aim = 1.2,
			Lock = 0.22,
			Reload = 3.3,
			Speed = 125,
			Gravity = 10,
			Radius = 0.65,
			Spread = 0.6,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = CROSSBOW_MUZZLE,
		},
		-- Drowned: melempar harpun / trisula. Jarak sedang, melengkung & lebih lambat.
		DrownedHarpooner = {
			Visual = "Throw",
			Damage = 18,
			Near = 10,
			Min = 16,
			Max = 24,
			Range = 30,
			Aim = 0.95,
			Lock = 0.12,
			Reload = 3.2,
			Speed = 62,
			Gravity = 45,
			Radius = 0.7,
			Spread = 2,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = THROW_MUZZLE,
		},
		BarnacledHarpooner = {
			Visual = "Throw",
			Damage = 24,
			Near = 10,
			Min = 16,
			Max = 24,
			Range = 30,
			Aim = 0.95,
			Lock = 0.12,
			Reload = 3.2,
			Speed = 66,
			Gravity = 45,
			Radius = 0.75,
			Spread = 1.6,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = THROW_MUZZLE,
		},
		AbyssalHarpooner = {
			Visual = "Throw",
			Damage = 30,
			Near = 11,
			Min = 17,
			Max = 25,
			Range = 32,
			Aim = 1,
			Lock = 0.12,
			Reload = 3,
			Speed = 74,
			Gravity = 40,
			Radius = 0.9,
			Spread = 1.2,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = THROW_MUZZLE,
		},
		-- Pirate: pistol & blunderbuss. Dekat, cepat, sering.
		PirateGunner = {
			Visual = "Ball",
			Damage = 10,
			Near = 9,
			Min = 14,
			Max = 22,
			Range = 28,
			Aim = 0.75,
			Lock = 0.12,
			Reload = 2.2,
			Speed = 120,
			Gravity = 0,
			Radius = 0.45,
			Spread = 2.5,
			Pellets = 1,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = PISTOL_MUZZLE,
		},
		MarauderGunner = {
			Visual = "Ball",
			Damage = 6,
			Near = 5,
			Min = 8,
			Max = 14,
			Range = 18,
			Aim = 0.8,
			Lock = 0.12,
			Reload = 2.8,
			Speed = 100,
			Gravity = 0,
			Radius = 0.4,
			Spread = 9,
			Pellets = 6,
			Burst = 1,
			BurstInterval = 0,
			Muzzle = Vector3.new(0.12, 0.2, -0.45),
		},
		CorsairGunner = {
			Visual = "Ball",
			Damage = 14,
			Near = 8,
			Min = 12,
			Max = 20,
			Range = 26,
			Aim = 0.7,
			Lock = 0.12,
			Reload = 2.4,
			Speed = 125,
			Gravity = 0,
			Radius = 0.45,
			Spread = 2,
			Pellets = 1,
			Burst = 2,
			BurstInterval = 0.28,
			Muzzle = PISTOL_MUZZLE,
		},
	} :: { [string]: Shot },

	MaxFlight = 1.6, -- dtk sebelum peluru hilang
	BodyRadius = 1, -- setengah lebar badan sasaran (studs)
	BodyHalfHeight = 2.2, -- dari pusat badan ke atas & bawah
	BodyClear = 1.6, -- teman sedekat ini dari garis tembak = menghalangi (studs)
	AimHeight = -0.3, -- dibidik setinggi ini dari pusat badan (studs)
	BrokenAim = 0.8, -- bidikan batal (tersentak, sasaran terhalang): jeda sebelum membidik lagi

	-- Gambar di klien.
	Effects = {
		Glint = 0.45, -- kilat di ujung senjata sekian dtk sebelum menembak
		GlintSize = 1.7,
		Catch = 0.12, -- dtk peluru bergeser dari ujung senjata yang terlihat ke jalur aslinya
		ReloadedAt = 0.8, -- bagian Reload saat anak panah / harpun terlihat lagi di senjatanya
		StickSeconds = 2.5, -- menancap di dinding & tanah
		StickDepth = 0.35, -- studs
		MaxDistance = 220, -- lebih jauh dari kamera: tidak digambar
		BallSize = 0.32,
		-- Warna kilat, jejak, dan cahayanya.
		Colors = {
			Skeleton = Color3.fromRGB(110, 195, 255),
			Drowned = Color3.fromRGB(110, 225, 215),
			Pirate = Color3.fromRGB(255, 196, 110),
		} :: { [string]: Color3 },
		Trail = {
			Bolt = { Width = 0.2, Life = 0.16, Transparency = 0.35 },
			Throw = { Width = 0.35, Life = 0.2, Transparency = 0.5 },
			Ball = { Width = 0.26, Life = 0.1, Transparency = 0.2 },
		} :: { [string]: { Width: number, Life: number, Transparency: number } },
		LightLevel = 1, -- cahaya yang ikut terbang (VfxConfig.Levels)
		LightStrength = 0.8,
	},
}
