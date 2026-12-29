--!strict
-- Captain's Greatsword: 3 pukulan beruntun (sapuan, sapuan balik, hantaman dari atas kepala), Lion Leap (salto lalu
-- membanting), Mastery Tier 4 (tekan lagi = sapuan mendatar). Waktu = assets/animations/stage/clips/Heavy/; bila diubah
-- di sini, klipnya harus dibuat ulang. Tinggi salto ada di animasi, jadi Motion tidak memakai Rise.

local Weapons = require(script.Parent.Parent.Balancing.Weapons)

local function cue(id: number, volume: number)
	return { Asset = `rbxassetid://{id}`, Volume = volume }
end

return {
	Grip = CFrame.new(0, -0.158, -0.7), -- digenggam di tengah gagang (dibaca juga oleh weapons.py), supaya pommel tidak menembus perut
	FreeWeapon = true,
	Idle = "rbxassetid://92497333497217",
	Walk = "rbxassetid://121837275299772",
	Sprint = "rbxassetid://98985572870435",
	Air = "rbxassetid://115180518864222",
	Legs = { -- dada tetap menyerong, supaya bilah di bahu tetap lurus ke belakang saat melangkah menyamping
		StrafeRight = "rbxassetid://81572753035472",
		StrafeLeft = "rbxassetid://140120136325720",
		DiagRight = "rbxassetid://136581074328802",
		DiagLeft = "rbxassetid://101794880424019",
	},
	Combo = { "Slash", "Slash2", "Slash3" },
	ComboReset = 0.3,

	Skill = {
		DisplayName = "Lion Leap",
		Move = "Leap",
		Cooldown = Weapons.CaptainsGreatsword.Skill.Cooldown,
		Damage = Weapons.CaptainsGreatsword.Skill.Damage,
	},

	Moves = {
		Slash = {
			Animation = "rbxassetid://125717226761093",
			Length = 1.53,
			FadeIn = 0.1,
			Walk = true,
			LockAt = 0.44,
			CancelAt = 0.95,
			Motion = { { From = 0.5, To = 0.76, Distance = 3.5, Ease = 1.6 } },
			Hits = {
				{
					From = 0.62,
					To = 0.76,
					Shape = "Cone",
					Range = 7,
					Degrees = 45,
					MaxTargets = 1,
					Push = 0.5,
					PushTime = 0.15,
					Stagger = 0.35,
				},
			},
		},
		-- Sapuan balik kiri ke kanan: lebih cepat keluar karena badan sudah terputar.
		Slash2 = {
			Animation = "rbxassetid://71225920760520",
			Length = 1.3,
			FadeIn = 0.1,
			Walk = true,
			LockAt = 0.34,
			CancelAt = 0.86,
			Motion = { { From = 0.4, To = 0.62, Distance = 3, Ease = 1.6 } },
			Hits = {
				{
					From = 0.48,
					To = 0.62,
					Shape = "Cone",
					Range = 7,
					Degrees = 45,
					MaxTargets = 1,
					Push = 0.5,
					PushTime = 0.15,
					Stagger = 0.35,
				},
			},
		},
		-- Penutup: hantaman lurus ke tanah. Lebih sempit, tetapi paling sakit dan paling lama membuat musuh terhuyung.
		Slash3 = {
			Animation = "rbxassetid://114798531637149",
			Length = 1.85,
			FadeIn = 0.1,
			Walk = true,
			LockAt = 0.54,
			CancelAt = 1.3,
			Motion = { { From = 0.58, To = 0.8, Distance = 3.5, Ease = 1.6 } },
			Hits = {
				{
					From = 0.72,
					To = 0.84,
					Shape = "Line",
					Range = 7.5,
					Width = 1.8,
					MaxTargets = 1,
					Damage = 1.5,
					Push = 0.5,
					PushTime = 0.2,
					Stagger = 0.7,
				},
			},
		},
		Leap = {
			Animation = "rbxassetid://118001432381572",
			Length = 2.03,
			FadeIn = 0.1,
			Walk = false,
			LockAt = 0.36,
			CancelAt = 1.45,
			Motion = { { From = 0.36, To = 0.98, Distance = 14, Ease = 1.15 } },
			Hits = {
				{
					From = 0.94,
					To = 1.02,
					Shape = "Circle",
					Ahead = 6,
					Range = 6.5,
					Push = 4,
					PushTime = 0.25,
					Lift = 20,
					Stagger = 0.9,
				},
			},
			Recast = { From = 1, To = 1.5, Move = "Sweep", MinTier = 4 },
		},
		Sweep = {
			Animation = "rbxassetid://74760599813300",
			Length = 1.5,
			FadeIn = 0.12,
			Walk = false,
			LockAt = 0.36,
			CancelAt = 1,
			Motion = { { From = 0.4, To = 0.66, Distance = 3, Ease = 1.4 } },
			Hits = {
				{
					From = 0.48,
					To = 0.66,
					Shape = "Cone",
					Range = 11,
					Degrees = 100,
					Damage = 0.7,
					Push = 9,
					PushTime = 0.3,
					Stagger = 0.5,
				},
			},
		},
	},

	Effects = {
		SoundRange = 90,
		SlamRange = 160,
		PitchVariation = 0.05,
		Sounds = {
			Swings = { cue(133742985705103, 0.7), cue(110954304444444, 0.7) }, -- puncaknya 0,13 dtk setelah dimulai
			Leap = cue(103873250016874, 0.6),
			Fall = cue(123505308915220, 0.75),
			Slam = cue(100521049002940, 1.1),
			Drag = cue(116056439768891, 0.5),
			Hits = { cue(84255715460401, 0.85), cue(127886983604881, 0.85) },
		},

		-- Detik klip. Suara ayunan dimulai 0,13 dtk sebelum tengah tebasan.
		Beats = {
			SlashSwing = 0.54,
			SlashStep = 0.66,
			Slash2Swing = 0.41,
			Slash2Step = 0.56,
			Slash3Swing = 0.6,
			Slash3Land = 0.81,
			LeapPush = 0.36,
			LeapFall = 0.74,
			LeapLand = 0.98,
			LeapShake = 1,
			LeapDebris = 1.06,
			SweepDrag = 0.04,
			SweepSwing = 0.43,
			SweepDust = 0.52,
		},

		-- Jejak bilah: hanya selama From..To. Portion = bagian bilah dari ujung.
		Trails = {
			Slash = { From = 0.62, To = 0.76, Portion = 0.4, Lifetime = 0.1, Transparency = 0.8 },
			Slash2 = { From = 0.47, To = 0.62, Portion = 0.4, Lifetime = 0.1, Transparency = 0.8 },
			Slash3 = { From = 0.64, To = 0.79, Portion = 0.45, Lifetime = 0.12, Transparency = 0.75 },
			Leap = { From = 0.84, To = 0.98, Portion = 0.65, Lifetime = 0.15, Transparency = 0.6 },
			Sweep = { From = 0.48, To = 0.66, Portion = 0.55, Lifetime = 0.14, Transparency = 0.65 },
		},
		TrailTip = Color3.fromRGB(246, 242, 232),
		TrailEnd = Color3.fromRGB(196, 190, 176),
		TrailGlow = 0.1,

		-- Kilau baja yang mengikuti bilah selama jejak jurus (bukan tebasan biasa).
		BladeLight = { Level = 2, Strength = 0.25, Color = Color3.fromRGB(255, 226, 184) },

		Step = { Count = 5, Speed = 6, Size = 1.6 },
		Push = { Count = 10, Speed = 9, Size = 2.2 },
		-- Hantaman Slash3: debu dan getar kecil saja, supaya Lion Leap tetap yang terbesar.
		Chop = { Count = 9, Speed = 10, Size = 2.4, Ahead = 6, Volume = 0.55, Shake = { Studs = 0.12, Time = 0.18 } },
		SweepDust = { Count = 8, Speed = 9, Size = 2.2, Ahead = 4.5, Side = 3.5 },

		Slam = {
			Ahead = 6, -- sama dengan Hits.Ahead di Leap
			Probe = 1, -- mulai mencari tanah dari sini di atas pusat badan (studs)
			LightLevel = 2,
			LightHeight = 1.6,
			LightLife = 0.5,
			Color = Color3.fromRGB(255, 214, 158),
			GlowSize = 8,
			GlowLife = 0.35,
			SparkCount = 14,
			Dust = Color3.fromRGB(206, 190, 160), -- dicampur dengan warna permukaan
			DustBlend = 0.45,
			RingCount = 22, -- debu menyapu keluar di permukaan
			RingSpeed = 26,
			RingSize = 3.4,
			PlumeCount = 9, -- kepulan naik di titik banting
			PlumeSpeed = 13,
			PlumeSize = 4.5,
			ChunkCount = 12, -- serpihan permukaan
			ChunkSpeed = 24,
			ChunkSize = 0.45,
			Crack = "rbxassetid://132361721487933",
			CrackSize = 9,
			CrackLife = 3,
			Shake = { Studs = 0.3, Time = 0.35 },
			Fov = { Degrees = 5, Time = 0.16 },
		},

		HitSparks = 6,
		HitSparksSkill = 12,
	},
}
