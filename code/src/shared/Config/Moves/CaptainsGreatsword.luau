--!strict
-- Captain's Greatsword: satu tebasan lebar yang berat, Lion Leap (salto lalu membanting), Mastery Tier 4 (tekan lagi =
-- sapuan mendatar). Waktu = BEAT di assets/animations/source/captains_greatsword_moves.py; bila diubah di sini, klipnya
-- harus dibuat ulang. Tinggi salto ada di animasi, jadi Motion tidak memakai Rise.

local function cue(id: number, volume: number)
	return { Asset = `rbxassetid://{id}`, Volume = volume }
end

return {
	Idle = "rbxassetid://124815716450883",
	Walk = "rbxassetid://82964277521366",
	Air = "rbxassetid://103548664756268",
	Combo = { "Slash" },
	ComboReset = 1,

	Skill = {
		DisplayName = "Lion Leap",
		Move = "Leap",
		Cooldown = 10,
		Damage = { [1] = 66, [2] = 88, [3] = 114, [4] = 146 }, -- bantingan; sapuan memakai pengali di bawah
	},

	Moves = {
		Slash = {
			Animation = "rbxassetid://133289491867530",
			Length = 1.4,
			FadeIn = 0.1,
			Walk = false,
			LockAt = 0.44,
			CancelAt = 1.05,
			Motion = { { From = 0.48, To = 0.76, Distance = 3.5, Ease = 1.6 } },
			Hits = {
				{
					From = 0.62,
					To = 0.76,
					Shape = "Cone",
					Range = 10.5,
					Degrees = 75,
					Push = 5,
					PushTime = 0.22,
					Stagger = 0.35,
				},
			},
		},
		Leap = {
			Animation = "rbxassetid://98714581002599",
			Length = 1.95,
			FadeIn = 0.1,
			Walk = false,
			LockAt = 0.36,
			CancelAt = 1.45,
			Motion = { { From = 0.36, To = 0.98, Distance = 14, Ease = 1.15 } },
			Hits = {
				{
					From = 0.96,
					To = 1.04,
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
			Animation = "rbxassetid://76880524364464",
			Length = 1.35,
			FadeIn = 0.08,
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
			SlashSwing = 0.53,
			SlashStep = 0.66,
			LeapPush = 0.36,
			LeapFall = 0.74,
			LeapLand = 0.98,
			LeapShake = 1.02,
			LeapDebris = 1.08,
			SweepDrag = 0.04,
			SweepSwing = 0.41,
			SweepDust = 0.52,
		},

		-- Jejak bilah: hanya selama From..To. Portion = bagian bilah dari ujung.
		Trails = {
			Slash = { From = 0.62, To = 0.76, Portion = 0.4, Lifetime = 0.1, Transparency = 0.8 },
			Leap = { From = 0.84, To = 1, Portion = 0.65, Lifetime = 0.15, Transparency = 0.6 },
			Sweep = { From = 0.48, To = 0.66, Portion = 0.55, Lifetime = 0.14, Transparency = 0.65 },
		},
		TrailTip = Color3.fromRGB(246, 242, 232),
		TrailEnd = Color3.fromRGB(196, 190, 176),
		TrailGlow = 0.1,

		-- Kilau baja yang mengikuti bilah selama jejak jurus (bukan tebasan biasa).
		BladeLight = { Level = 2, Strength = 0.25, Color = Color3.fromRGB(255, 226, 184) },

		Step = { Count = 5, Speed = 6, Size = 1.6 },
		Push = { Count = 10, Speed = 9, Size = 2.2 },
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
