--!strict
-- FINAL SIEGE: gelombang armada Skeleton & Drowned serta pasukan darat yang menyerang Fortress.
-- Final Boss belum dibuat; saat ini kemenangan diraih dengan menumpas semua gelombang Final Siege.
-- Angka awal *(AI)*.

export type Group = { Id: string, Count: number }
export type WaveSpec = {
	Name: string,
	Ships: { Group },
	Land: { Group },
	LandDelay: number, -- dtk setelah armada kapal muncul sebelum pasukan darat mendarat di pantai
	LandSides: number, -- berapa sisi pantai Fortress (1..4) yang didarati sekaligus
}

local MODES: { [string]: { WaveSpec } } = {
	Easy = {
		{
			Name = "Vanguard of the Fog",
			Ships = {
				{ Id = "SkeletonSloop", Count = 1 },
				{ Id = "DrownedSloop", Count = 1 },
			},
			Land = {
				{ Id = "Skeleton", Count = 2 },
				{ Id = "SkeletonGunner", Count = 1 },
				{ Id = "Drowned", Count = 2 },
				{ Id = "DrownedHarpooner", Count = 1 },
			},
			LandDelay = 4,
			LandSides = 1,
		},
		{
			Name = "Relentless Tide",
			Ships = {
				{ Id = "SkeletonBrigantine", Count = 1 },
				{ Id = "DrownedBrigantine", Count = 1 },
				{ Id = "SkeletonSloop", Count = 1 },
			},
			Land = {
				{ Id = "ArmoredSkeleton", Count = 2 },
				{ Id = "ArmoredSkeletonGunner", Count = 1 },
				{ Id = "BarnacledDrowned", Count = 2 },
				{ Id = "BarnacledHarpooner", Count = 1 },
			},
			LandDelay = 4,
			LandSides = 2,
		},
		{
			Name = "Dread Armada",
			Ships = {
				{ Id = "SkeletonGalleon", Count = 1 },
				{ Id = "DrownedGalleon", Count = 1 },
				{ Id = "DrownedBrigantine", Count = 1 },
			},
			Land = {
				{ Id = "FogCaptain", Count = 1 },
				{ Id = "FogCaptainArbalest", Count = 1 },
				{ Id = "AbyssalDrowned", Count = 1 },
				{ Id = "AbyssalHarpooner", Count = 1 },
				{ Id = "BoneWarden", Count = 1 },
			},
			LandDelay = 5,
			LandSides = 2,
		},
	},
	Medium = {
		{
			Name = "Vanguard of the Fog",
			Ships = {
				{ Id = "SkeletonSloop", Count = 2 },
				{ Id = "DrownedBrigantine", Count = 1 },
			},
			Land = {
				{ Id = "Skeleton", Count = 2 },
				{ Id = "ArmoredSkeleton", Count = 1 },
				{ Id = "SkeletonGunner", Count = 1 },
				{ Id = "Drowned", Count = 2 },
				{ Id = "BarnacledHarpooner", Count = 1 },
			},
			LandDelay = 4,
			LandSides = 2,
		},
		{
			Name = "Relentless Tide",
			Ships = {
				{ Id = "SkeletonBrigantine", Count = 1 },
				{ Id = "DrownedBrigantine", Count = 1 },
				{ Id = "SkeletonGalleon", Count = 1 },
			},
			Land = {
				{ Id = "ArmoredSkeleton", Count = 2 },
				{ Id = "ArmoredSkeletonGunner", Count = 2 },
				{ Id = "BarnacledDrowned", Count = 2 },
				{ Id = "BarnacledHarpooner", Count = 2 },
			},
			LandDelay = 4,
			LandSides = 2,
		},
		{
			Name = "Dread Armada",
			Ships = {
				{ Id = "SkeletonGalleon", Count = 1 },
				{ Id = "DrownedGalleon", Count = 1 },
				{ Id = "SkeletonManOWar", Count = 1 },
			},
			Land = {
				{ Id = "FogCaptain", Count = 2 },
				{ Id = "FogCaptainArbalest", Count = 1 },
				{ Id = "AbyssalDrowned", Count = 2 },
				{ Id = "AbyssalHarpooner", Count = 1 },
				{ Id = "BoneWarden", Count = 1 },
				{ Id = "TideWarden", Count = 1 },
			},
			LandDelay = 5,
			LandSides = 3,
		},
	},
	Hard = {
		{
			Name = "Vanguard of the Fog",
			Ships = {
				{ Id = "SkeletonBrigantine", Count = 2 },
				{ Id = "DrownedBrigantine", Count = 2 },
			},
			Land = {
				{ Id = "ArmoredSkeleton", Count = 3 },
				{ Id = "ArmoredSkeletonGunner", Count = 2 },
				{ Id = "BarnacledDrowned", Count = 3 },
				{ Id = "BarnacledHarpooner", Count = 2 },
			},
			LandDelay = 4,
			LandSides = 2,
		},
		{
			Name = "Relentless Tide",
			Ships = {
				{ Id = "SkeletonGalleon", Count = 2 },
				{ Id = "DrownedGalleon", Count = 2 },
			},
			Land = {
				{ Id = "FogCaptain", Count = 2 },
				{ Id = "FogCaptainArbalest", Count = 2 },
				{ Id = "AbyssalDrowned", Count = 2 },
				{ Id = "AbyssalHarpooner", Count = 2 },
				{ Id = "BoneWarden", Count = 1 },
			},
			LandDelay = 4,
			LandSides = 3,
		},
		{
			Name = "Dread Armada",
			Ships = {
				{ Id = "SkeletonManOWar", Count = 1 },
				{ Id = "DrownedManOWar", Count = 1 },
				{ Id = "SkeletonGalleon", Count = 1 },
				{ Id = "DrownedGalleon", Count = 1 },
			},
			Land = {
				{ Id = "FogCaptain", Count = 3 },
				{ Id = "FogCaptainArbalest", Count = 2 },
				{ Id = "AbyssalDrowned", Count = 3 },
				{ Id = "AbyssalHarpooner", Count = 2 },
				{ Id = "BoneWarden", Count = 1 },
				{ Id = "TideWarden", Count = 1 },
			},
			LandDelay = 5,
			LandSides = 4,
		},
	},
	Extreme = {
		{
			Name = "Vanguard of the Fog",
			Ships = {
				{ Id = "SkeletonBrigantine", Count = 2 },
				{ Id = "DrownedBrigantine", Count = 2 },
				{ Id = "SkeletonGalleon", Count = 1 },
			},
			Land = {
				{ Id = "ArmoredSkeleton", Count = 3 },
				{ Id = "FogCaptain", Count = 2 },
				{ Id = "ArmoredSkeletonGunner", Count = 2 },
				{ Id = "BarnacledDrowned", Count = 3 },
				{ Id = "AbyssalDrowned", Count = 2 },
				{ Id = "BarnacledHarpooner", Count = 2 },
			},
			LandDelay = 4,
			LandSides = 3,
		},
		{
			Name = "Relentless Tide",
			Ships = {
				{ Id = "SkeletonGalleon", Count = 2 },
				{ Id = "DrownedGalleon", Count = 2 },
				{ Id = "DrownedManOWar", Count = 1 },
			},
			Land = {
				{ Id = "FogCaptain", Count = 3 },
				{ Id = "FogCaptainArbalest", Count = 2 },
				{ Id = "AbyssalDrowned", Count = 3 },
				{ Id = "AbyssalHarpooner", Count = 2 },
				{ Id = "BoneWarden", Count = 1 },
				{ Id = "TideWarden", Count = 1 },
			},
			LandDelay = 4,
			LandSides = 3,
		},
		{
			Name = "Dread Armada",
			Ships = {
				{ Id = "SkeletonManOWar", Count = 2 },
				{ Id = "DrownedManOWar", Count = 2 },
				{ Id = "SkeletonGalleon", Count = 1 },
			},
			Land = {
				{ Id = "FogCaptain", Count = 3 },
				{ Id = "FogCaptainArbalest", Count = 3 },
				{ Id = "AbyssalDrowned", Count = 3 },
				{ Id = "AbyssalHarpooner", Count = 3 },
				{ Id = "BoneWarden", Count = 2 },
				{ Id = "TideWarden", Count = 2 },
			},
			LandDelay = 5,
			LandSides = 4,
		},
	},
}

return {
	-- Efek menyalakan Beacon Final Island sebelum Final Siege dimulai (keputusan user 2026-12-15).
	FinalBeaconWeakening = {
		HealthScale = 0.8, -- HP armada & pasukan darat x 0.8
		DamageScale = 0.8, -- damage armada & pasukan darat x 0.8
	},
	WarningSeconds = 8, -- jeda peringatan sebelum gelombang pertama muncul
	WaveDelaySeconds = 10, -- jeda antar gelombang setelah gelombang sebelumnya tumpas
	Modes = MODES,
}
