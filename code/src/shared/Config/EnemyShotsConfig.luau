--!strict
-- Senjata jarak jauh musuh darat, per EnemyId (vault Design/Entities_and_AI 3.1, Architecture/Dynamic_Algorithms 4.23).
-- Pelaksana: Server/Enemies/Shooter (membidik, menembak, mengisi) & Projectiles; gambarnya Client/Enemies/EnemyShots.
-- Tempat berdiri & siapa yang aktif menembak: SquadConfig.Shooter & Modes. Pukulan jarak dekatnya tetap EnemiesConfig.
-- Damage, jarak, & tempo: Balancing/Enemies.Shots.
-- Angka *(AI)*.

local Enemies = require(script.Parent.Balancing.Enemies)
local withStats = require(script.Parent.Parent.Utils.WithStats)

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
	Weapons = withStats("Enemies.Shots", {
		-- Skeleton d1-d2: busur silang. Jauh & cepat, mengisinya lama.
		SkeletonGunner = {
			Visual = "Bolt",
			Gravity = 14,
			Muzzle = CROSSBOW_MUZZLE,
		},
		ArmoredSkeletonGunner = {
			Visual = "Bolt",
			Gravity = 14,
			Muzzle = CROSSBOW_MUZZLE,
		},
		-- Fog Captain: paling jauh & paling sakit, bidikannya lama.
		FogCaptainArbalest = {
			Visual = "Bolt",
			Gravity = 10,
			Muzzle = CROSSBOW_MUZZLE,
		},
		-- Drowned: melempar harpun / trisula. Jarak sedang, melengkung & lebih lambat.
		DrownedHarpooner = {
			Visual = "Throw",
			Gravity = 45,
			Muzzle = THROW_MUZZLE,
		},
		BarnacledHarpooner = {
			Visual = "Throw",
			Gravity = 45,
			Muzzle = THROW_MUZZLE,
		},
		AbyssalHarpooner = {
			Visual = "Throw",
			Gravity = 40,
			Muzzle = THROW_MUZZLE,
		},
		-- Pirate: pistol & blunderbuss. Dekat, cepat, sering.
		PirateGunner = {
			Visual = "Ball",
			Gravity = 0,
			Muzzle = PISTOL_MUZZLE,
		},
		MarauderGunner = {
			Visual = "Ball",
			Gravity = 0,
			Muzzle = Vector3.new(0.12, 0.2, -0.45),
		},
		CorsairGunner = {
			Visual = "Ball",
			Gravity = 0,
			Muzzle = PISTOL_MUZZLE,
		},
	}, Enemies.Shots) :: { [string]: Shot },

	MaxFlight = 1.6, -- dtk sebelum peluru hilang
	BodyRadius = 1, -- setengah lebar badan sasaran (studs)
	BodyHalfHeight = 2.2, -- dari pusat badan ke atas & bawah
	BodyClear = 1.6, -- teman sedekat ini dari garis tembak = menghalangi (studs)
	AimHeight = -0.3, -- dibidik setinggi ini dari pusat badan (studs)
	BrokenAim = Enemies.BrokenAim,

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
