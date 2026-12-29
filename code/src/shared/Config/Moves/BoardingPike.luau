--!strict
-- Boarding Pike: tusuk, sapuan pinggang, tusukan panjang + skill Charge Forth (lari menusuk, musuh terbawa di ujung tombak).
-- Waktu = BEATS di assets/animations/stage/clips/Spear/BoardingPike*.py. Perilaku khusus: Server/Moves/BoardingPike.

local Weapons = require(script.Parent.Parent.Balancing.Weapons)

local RUN = { From = 0.45, To = 1.07 }
local SHOVE = 0.97

local STEEL = Color3.fromRGB(232, 236, 240)
local WIND = Color3.fromRGB(206, 216, 226)
local WARM = Color3.fromRGB(255, 226, 184)
local SMOKE = Color3.fromRGB(150, 156, 164)

-- Pukulan biasa tidak mendorong & tidak menyentak musuh (user 2026-12-29); hanya Charge Forth.
return {
	FreeWeapon = true,
	Idle = "rbxassetid://85785864025514",
	Walk = "rbxassetid://71330526388019",
	Sprint = "rbxassetid://107397225350429",
	Air = "rbxassetid://71907658653399",
	Combo = { "Thrust", "Sweep", "LongThrust" },
	ComboReset = 0.1, -- sesudah klipnya habis tombak kembali siaga, jadi mulai dari pukulan 1 lagi

	Skill = {
		DisplayName = "Charge Forth",
		Move = "ChargeForth",
		Cooldown = Weapons.BoardingPike.Skill.Cooldown,
		Damage = Weapons.BoardingPike.Skill.Damage,
	},

	Moves = {
		Thrust = {
			Animation = "rbxassetid://116625928471057",
			Length = 0.87,
			FadeIn = 0.1,
			FadeOut = 0.15,
			Walk = true,
			LockAt = 0.16,
			CancelAt = 0.5, -- jarak ke pukulan berikutnya
			Motion = {},
			Hits = {
				{
					From = 0.2,
					To = 0.28,
					Shape = "Line",
					Range = Weapons.BoardingPike.Range,
					Width = 1.5,
					MaxTargets = 1,
				},
			},
		},
		-- Mata tombak menyapu dari kanan ke kiri: lebih pendek, tapi lebih gampang kena.
		Sweep = {
			Animation = "rbxassetid://81964736746716",
			Length = 0.92,
			FadeIn = 0.1,
			FadeOut = 0.15,
			Walk = true,
			LockAt = 0.16,
			CancelAt = 0.52,
			Motion = {},
			Hits = {
				{ From = 0.2, To = 0.29, Shape = "Cone", Range = 7.5, Degrees = 50, MaxTargets = 1 },
			},
		},
		-- Penutup: tarikan paling dalam, satu langkah maju, jangkauan paling jauh.
		LongThrust = {
			Animation = "rbxassetid://88615086342323",
			Length = 1.13,
			FadeIn = 0.1,
			FadeOut = 0.2,
			Walk = true,
			LockAt = 0.26,
			CancelAt = 0.68,
			Motion = {},
			Hits = {
				{ From = 0.3, To = 0.38, Shape = "Line", Range = 9.5, Width = 1.6, MaxTargets = 1, Damage = 1.4 },
			},
		},
		-- Diketuk = ±17 studs. Ditahan = langkah larinya diulang, tiap ulangan ±8,6 studs (maks ±34).
		ChargeForth = {
			Animation = "rbxassetid://72335901473148",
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

		-- Kapan (detik klip). Desiran dimulai sedikit lebih awal: puncaknya jatuh di saat kena. Off = jejak & angin berhenti.
		Times = {
			Thrust = { Sound = 0.12, On = 0.18, Burst = 0.23, Off = 0.3 },
			Sweep = { Sound = 0.13, On = 0.18, Off = 0.31 },
			LongThrust = { Sound = 0.21, On = 0.27, Burst = 0.33, Off = 0.43 },
			Charge = {
				Brace = 0.28,
				Run = RUN.From,
				ShoveSound = 0.88,
				Shove = SHOVE,
				ShoveEnd = 1.12,
				Brake = 1.08,
			},
		},

		Steel = STEEL,
		Warm = WARM,

		-- Jejak bilah. Side = jejak melebar ke samping (tusukan bergerak searah bilahnya); Portion = seluas bagian bilah ini.
		Trails = {
			Thrust = { { Side = 0.4, Lifetime = 0.12, Transparency = 0.6, Color = STEEL } },
			LongThrust = { { Side = 0.55, Lifetime = 0.15, Transparency = 0.5, Color = STEEL } },
			-- Sabit dua lapis: inti tipis di ujung, tepi lebar yang tertinggal lebih lama.
			Sweep = {
				{ Portion = 0.5, Lifetime = 0.12, Transparency = 0.3, Color = STEEL },
				{ Portion = 1.8, Lifetime = 0.2, Transparency = 0.65, Color = WIND },
			},
			Charge = { { Side = 0.7, Lifetime = 0.2, Transparency = 0.6, Color = WARM } },
		},

		-- Selubung angin di sekitar mata tombak (Vfx/ThrustWind).
		Sheaths = {
			Thrust = {
				Grow = 0.05,
				Fade = 0.12,
				Layers = {
					{ Width = 2.2, Back = 4, Front = 1, Transparency = 0.55, Color = WIND },
					{ Width = 0.9, Back = 3, Front = 1.4, Transparency = 0.3, Color = STEEL },
				},
			},
			LongThrust = {
				Grow = 0.05,
				Fade = 0.16,
				Layers = {
					{ Width = 3.2, Back = 5.5, Front = 1.4, Transparency = 0.5, Color = WIND },
					{ Width = 1.3, Back = 4, Front = 2, Transparency = 0.25, Color = STEEL },
				},
			},
			Charge = {
				Grow = 0.15,
				Fade = 0.15,
				Layers = {
					{ Width = 4.4, Back = 5, Front = 1.4, Transparency = 0.5, Color = WIND },
					{ Width = 1.8, Back = 4, Front = 2, Transparency = 0.3, Color = WARM },
				},
			},
		},

		-- Semburan di ujung tombak saat tusukan sampai.
		Bursts = {
			Thrust = {
				RingColor = STEEL,
				Rings = {
					{ Ahead = -1.6, Size = 2.4, Life = 0.2, Transparency = 0.3 },
					{ Ahead = 0.2, Size = 1.5, Life = 0.16, Transparency = 0.2 },
				},
				Streaks = { Count = 6, Speed = 26, Spread = 10, Size = 0.45, Life = 0.18, Color = STEEL },
				Smoke = {
					Count = 4,
					Speed = 14,
					Spread = 12,
					Size = 1.8,
					Life = { 0.3, 0.5 },
					Transparency = 0.7,
					Color = SMOKE,
				},
			},
			LongThrust = {
				RingColor = STEEL,
				Rings = {
					{ Ahead = -2.8, Size = 3.8, Life = 0.28, Transparency = 0.25 },
					{ Ahead = -1, Size = 2.8, Life = 0.24, Transparency = 0.2 },
					{ Ahead = 0.8, Size = 1.8, Life = 0.18, Transparency = 0.1 },
				},
				Streaks = { Count = 10, Speed = 36, Spread = 9, Size = 0.6, Life = 0.22, Color = STEEL },
				Smoke = {
					Count = 8,
					Speed = 22,
					Spread = 13,
					Size = 2.6,
					Life = { 0.45, 0.8 },
					Transparency = 0.6,
					Color = SMOKE,
				},
			},
			Launch = {
				RingColor = WARM,
				Rings = { { Ahead = -1, Size = 3.6, Life = 0.3, Transparency = 0.2 } },
				Streaks = { Count = 8, Speed = 30, Spread = 16, Size = 0.6, Life = 0.25, Color = WARM },
			},
			-- Berulang selama berlari.
			Run = {
				RingColor = STEEL,
				Rings = { { Ahead = -1.5, Size = 3.4, Life = 0.22, Transparency = 0.45 } },
			},
			Shove = {
				RingColor = WARM,
				Rings = {
					{ Ahead = -2.5, Size = 7, Life = 0.34, Transparency = 0.15 },
					{ Ahead = 0, Size = 5, Life = 0.28, Transparency = 0.1 },
					{ Ahead = 2.5, Size = 3, Life = 0.22, Transparency = 0.1 },
				},
				Streaks = { Count = 16, Speed = 48, Spread = 14, Size = 0.8, Life = 0.28, Color = WARM },
				Smoke = {
					Count = 12,
					Speed = 32,
					Spread = 16,
					Size = 3.6,
					Life = { 0.6, 1 },
					Transparency = 0.5,
					Color = SMOKE,
				},
			},
		},
		-- Cincin kecil di titik kena.
		HitRing = {
			RingColor = STEEL,
			Rings = { { Ahead = 0, Size = 2, Life = 0.18, Transparency = 0.15 } },
		},

		-- Gumpalan debu yang tertinggal di belakang.
		Wakes = {
			Step = { Count = 3, Speed = 9, Size = 1.6, Life = { 0.4, 0.6 }, Transparency = 0.4 }, -- langkah tusukan panjang
			Launch = { Count = 9, Speed = 24, Size = 3, Life = { 0.5, 0.9 }, Transparency = 0.25 },
			Run = { Count = 3, Speed = 14, Size = 2.6, Life = { 0.5, 0.9 }, Transparency = 0.3 },
			Brake = { Count = 7, Speed = 18, Size = 2.6, Life = { 0.5, 0.9 }, Transparency = 0.3 },
		},
		WakeEvery = 0.07, -- dtk
		RingEvery = 0.12,
		StreakEvery = 0.05,
		RunStreaks = { Streaks = { Count = 3, Speed = 30, Spread = 14, Size = 0.5, Life = 0.24, Color = WIND } }, -- tertiup ke belakang

		-- Hentakan akhir di tanah: letaknya di depan badan, sebesar radius ini (hanya tampilan; damage-nya di Hits[2]).
		Shockwave = { Ahead = 7, Radius = 5 },

		SmallDust = { Count = 5, Speed = 6, Size = 1.6 },
		WallDust = { Count = 16, Speed = 14, Size = 3 },
		Sparks = { Basic = 6, Heavy = 10, Carry = 8, Shove = 20, Wall = 24 },
		RunLight = { Level = 2, Strength = 0.35, Lift = 1 }, -- lampu yang ikut ujung tombak
		HitLightLevel = 2,
		Glow = { Size = 6.5, Life = 0.35 },
		Fov = { Degrees = 6, Seconds = 0.45 },
		Shake = { Delay = 0.07, LongThrust = 0.08, Shove = 0.24, Wall = 0.3, Seconds = 0.25 },
	},
}
