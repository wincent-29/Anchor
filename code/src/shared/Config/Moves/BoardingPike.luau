--!strict
-- Boarding Pike: tusukan terjauh tapi sempit + skill Charge Forth (lari menusuk, musuh terbawa di ujung tombak).
-- Waktu = BEAT di assets/animations/stage/clips/Spear/BoardingPike*_v6.py. Perilaku khusus: Server/Moves/BoardingPike.

local Weapons = require(script.Parent.Parent.Balancing.Weapons)

local RUN = { From = 0.45, To = 1.07 }
local SHOVE = 0.97

return {
	FreeWeapon = true,
	Idle = "rbxassetid://100619417179111",
	Walk = "rbxassetid://119082088586885",
	Sprint = "rbxassetid://116676353753851",
	Air = "rbxassetid://93444331002023",
	Combo = { "Thrust" },
	ComboReset = 0.6,

	Skill = {
		DisplayName = "Charge Forth",
		Move = "ChargeForth",
		Cooldown = Weapons.BoardingPike.Skill.Cooldown,
		Damage = Weapons.BoardingPike.Skill.Damage,
	},

	Moves = {
		Thrust = {
			Animation = "rbxassetid://79611109647040",
			Length = 1.15,
			FadeIn = 0.12, -- tusukan beruntun: tombak tidak menoleh jauh ke pose siaga
			Walk = true,
			LockAt = 0.35,
			CancelAt = 0.85,
			SkillCancelAt = 0.8,
			Motion = { { From = 0.36, To = 0.52, Distance = 1.5, Ease = 1.5 } },
			Hits = {
				{
					From = 0.45,
					To = 0.55,
					Shape = "Line",
					Range = 8.5,
					Width = 1.5,
					MaxTargets = 1,
					Push = 0.3,
					PushTime = 0.12,
				},
			},
		},
		-- Diketuk = ±17 studs. Ditahan = langkah larinya diulang, tiap ulangan ±8,6 studs (maks ±34).
		ChargeForth = {
			Animation = "rbxassetid://102795921868967",
			Length = 1.85,
			Walk = false,
			LockAt = 0.42,
			CancelAt = 1.45,
			Motion = { { From = RUN.From, To = RUN.To, Distance = 16.7, Ease = 1 } },
			Loop = { From = 0.55, To = 0.87, MaxLoops = 2 },
			Hits = {
				-- [1] tertangkap ujung tombak selama berlari
				{
					From = RUN.From,
					To = SHOVE,
					Shape = "Path",
					Range = 2.2,
					Ahead = 7.7,
					MaxTargets = 3,
					Damage = 0.5,
				},
				-- [2] dorongan akhir (jaraknya di Extra supaya bisa menabrak dinding)
				{
					From = SHOVE,
					To = RUN.To,
					Shape = "Line",
					Range = 13,
					Width = 2.5,
					MaxTargets = 3,
					Damage = 0.8,
				},
			},
		},
	},

	Extra = {
		CarryHit = 1, -- nomor Hits yang membuat musuh terbawa
		ShoveHit = 2, -- nomor Hits dorongan akhir
		CarryMax = 3, -- musuh yang bisa dibawa sekaligus
		CarryAhead = 8.4, -- musuh dijaga sejauh ini di depan badan (studs)
		CarryPull = 6, -- seberapa cepat musuh menyusul ke titik itu (studs/dtk per stud)
		CarryMaxSpeed = 60, -- studs/dtk
		CarryTime = 0.2, -- lama satu dorongan pendek (dtk); diperbarui tiap langkah
		ShovePush = 12, -- studs
		ShoveTime = 0.4,
		ShoveStagger = 0.8,
		-- Mastery: musuh yang menabrak dinding saat terdorong kena damage tambahan, sekali per Charge Forth.
		WallTier = 4,
		WallDamage = 1, -- pengali Skill.Damage
		WallStagger = 1.2, -- dtk
		WallHitIndex = 0, -- penanda di siaran "MoveHit"
	},

	Effects = {
		SoundRange = 110, -- studs
		PitchVariation = 0.05,
		Thrust = {
			{ Asset = "rbxassetid://135039964770736", Volume = 0.8 },
			{ Asset = "rbxassetid://116586816612156", Volume = 0.8 },
			{ Asset = "rbxassetid://108256798600777", Volume = 0.8 },
		},
		Hit = {
			{ Asset = "rbxassetid://83388326054662", Volume = 1 },
			{ Asset = "rbxassetid://91569130851126", Volume = 1 },
			{ Asset = "rbxassetid://107088792081511", Volume = 1 },
		},
		Rush = { Asset = "rbxassetid://110087361344360", Volume = 0.9 },
		Shove = { Asset = "rbxassetid://79823290322654", Volume = 1.1 },
		RushFade = 0.1, -- dtk suara lari memudar

		-- Kapan (detik klip). Desiran dimulai sedikit lebih awal: puncaknya jatuh di saat kena.
		At = {
			ThrustSound = 0.36,
			ThrustTrailOn = 0.4,
			ThrustTrailOff = 0.52,
			ThrustDust = 0.47,
			Brace = 0.28,
			Run = RUN.From,
			ShoveSound = 0.88,
			Shove = SHOVE,
			ShoveEnd = 1.1,
			Brake = 1.08,
		},

		Steel = Color3.fromRGB(232, 236, 240),
		Warm = Color3.fromRGB(255, 226, 184),
		-- Jejak melebar ke samping mata tombak, karena tusukan bergerak searah bilahnya.
		ThrustTrail = { HalfWidth = 0.22, Lifetime = 0.1, Transparency = 0.8 },
		RunTrail = { HalfWidth = 0.6, Lifetime = 0.18, Transparency = 0.7 },
		StepDust = { Every = 0.16, Count = 5, Speed = 7, Size = 1.8 }, -- Every = jarak antar langkah (dtk)
		Streak = { Every = 0.05, Count = 2, Speed = 26, Spread = 9 }, -- garis angin dari ujung tombak
		SmallDust = { Count = 5, Speed = 6, Size = 1.6 },
		LaunchDust = { Count = 14, Speed = 13, Size = 2.8 },
		BrakeDust = { Count = 10, Speed = 9, Size = 2.4 },
		WallDust = { Count = 16, Speed = 14, Size = 3 },
		Sparks = { Thrust = 6, Carry = 8, Shove = 20, Wall = 24 },
		RunLight = { Level = 2, Strength = 0.25, Lift = 1 }, -- lampu yang ikut ujung tombak
		HitLightLevel = 2,
		Glow = { Size = 6.5, Life = 0.35 },
		Fov = { Degrees = 6, Seconds = 0.45 },
		Shake = { Delay = 0.07, Shove = 0.22, Wall = 0.3, Seconds = 0.25 },
	},
}
