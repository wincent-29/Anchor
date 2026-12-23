--!strict
-- Gerak Boarding Axe: 3 pukulan beruntun (ke-3 hantaman dari atas kepala), skill Cleave Down (bacokan lurus ke satu musuh).
-- Arti tiap isian: Moves/init. Waktu = BEATS di assets/animations/stage/clips/BoardingAxe*_v6.py & *_v7.py (kaki terkunci).
-- Length Swing3 & CleaveDown lebih pendek daripada klipnya: sisanya membaur ke pose siaga supaya kendali cepat kembali.

local STEEL = Color3.fromRGB(226, 230, 234)
local EMBER = Color3.fromRGB(255, 196, 128)

return {
	Grip = CFrame.new(0, 0, 0.9), -- tangan kanan di bawah kepala kapak, tangan kiri di pangkal gagang (= HOLD di pose_check.py)
	Idle = "rbxassetid://107204988776154",
	Walk = "rbxassetid://88085553865579",
	Sprint = "rbxassetid://131612300800750",
	Stride = "rbxassetid://127474154769989",
	Air = "rbxassetid://119547998102546",
	Combo = { "Swing1", "Swing2", "Swing3" },
	ComboReset = 0.1, -- sesudah klipnya habis kapak kembali siaga, jadi mulai dari pukulan 1 lagi

	Skill = {
		DisplayName = "Cleave Down",
		Move = "CleaveDown",
		Cooldown = 8,
		Damage = { [1] = 56, [2] = 74, [3] = 96, [4] = 124 }, -- 2x pukulan biasa
	},

	Moves = {
		-- Bacokan miring, kanan atas ke kiri bawah.
		Swing1 = {
			Animation = "rbxassetid://119562343035539",
			Length = 1.3,
			FadeIn = 0.08,
			FadeOut = 0.2,
			Walk = true,
			LockAt = 0.37,
			CancelAt = 0.8,
			Motion = { { From = 0.38, To = 0.58, Distance = 2, Ease = 2 } },
			Hits = {
				{
					From = 0.5,
					To = 0.6,
					Shape = "Cone",
					Range = 8,
					Degrees = 60,
					MaxTargets = 3,
					Push = 1.5,
					PushTime = 0.12,
				},
			},
		},
		-- Ayunan balik naik, kiri bawah ke bahu kanan; ujungnya langsung menjadi ancang-ancang Swing3.
		Swing2 = {
			Animation = "rbxassetid://138434150788156",
			Length = 1.15,
			FadeIn = 0.14, -- klik telat: kapak yang sudah mulai pulang membaur lembut ke sambungan
			FadeOut = 0.2,
			Walk = true,
			LockAt = 0.27,
			CancelAt = 0.7,
			Motion = { { From = 0.28, To = 0.48, Distance = 1.5, Ease = 2 } },
			Hits = {
				{
					From = 0.4,
					To = 0.5,
					Shape = "Cone",
					Range = 8,
					Degrees = 60,
					MaxTargets = 3,
					Push = 1.5,
					PushTime = 0.12,
				},
			},
		},
		-- Diangkat ke atas bahu lalu dihantam ke tanah: lebih sempit, lebih sakit.
		Swing3 = {
			Animation = "rbxassetid://118189660504043",
			Length = 1.3,
			FadeIn = 0.16,
			FadeOut = 0.3,
			Walk = true,
			LockAt = 0.4,
			CancelAt = 1.15,
			Motion = { { From = 0.46, To = 0.7, Distance = 3.5, Ease = 2 } },
			Hits = {
				{
					From = 0.6,
					To = 0.72,
					Shape = "Cone",
					Range = 9,
					Degrees = 45,
					Damage = 1.4,
					Push = 4,
					PushTime = 0.2,
				},
			},
		},
		CleaveDown = {
			Animation = "rbxassetid://90558415678083",
			Length = 1.4,
			FadeIn = 0.1,
			FadeOut = 0.3,
			Walk = false,
			LockAt = 0.6,
			CancelAt = 1.3,
			Motion = { { From = 0.7, To = 0.84, Distance = 3, Ease = 1.5 } },
			Hits = {
				{
					From = 0.78, -- kapak sudah turun setinggi kepala
					To = 0.88,
					Shape = "Line",
					Range = 9,
					Width = 1.6,
					MaxTargets = 1,
					Push = 2,
					PushTime = 0.15,
					Stagger = 0.8,
				},
			},
		},
	},

	Extra = {
		RefillTier = 4, -- Mastery: Cleave Down yang membunuh mengisi penuh skill sejak tier ini
	},

	Effects = {
		-- Detik klip untuk efek.
		Times = {
			Swing1 = { Swish = 0.42, On = 0.47, Off = 0.63 },
			Swing2 = { Swish = 0.32, On = 0.36, Off = 0.55 },
			Swing3 = { Swish = 0.5, On = 0.53, Off = 0.7, Dust = 0.66, Shake = 0.67 },
			CleaveDown = {
				Lift = 0.04,
				Lamp = 0.25,
				Glint = 0.6,
				Release = 0.7,
				Swish = 0.68,
				On = 0.74,
				Land = 0.84,
				Off = 0.89,
				Shake = 0.9,
			},
		},
		Range = { Basic = 60, Skill = 110 }, -- jarak suara (studs)
		Pitch = 0.06,
		Sounds = {
			Swing1 = { { Asset = "rbxassetid://124225518096608", Volume = 0.5 } },
			Swing2 = { { Asset = "rbxassetid://125675663952435", Volume = 0.5 } },
			Swing3 = { { Asset = "rbxassetid://83514320707324", Volume = 0.6 } },
			Lift = { { Asset = "rbxassetid://104207377911525", Volume = 0.6 } },
			Cleave = { { Asset = "rbxassetid://83514320707324", Volume = 0.8 } },
			Hit = {
				{ Asset = "rbxassetid://87861704246608", Volume = 0.75 },
				{ Asset = "rbxassetid://95091526212179", Volume = 0.75 },
			},
			HeavyHit = { { Asset = "rbxassetid://111968259233838", Volume = 0.9 } },
			CleaveHit = { { Asset = "rbxassetid://115490497785315", Volume = 1 } },
		},
		Trail = {
			Portion = 1, -- seluruh mata kapak
			Basic = {
				Color = ColorSequence.new(STEEL),
				Transparency = NumberSequence.new(0.8, 1),
				Lifetime = 0.1,
				LightEmission = 0.05,
			},
			Heavy = {
				Color = ColorSequence.new(STEEL),
				Transparency = NumberSequence.new(0.7, 1),
				Lifetime = 0.14,
				LightEmission = 0.1,
			},
			Skill = {
				Color = ColorSequence.new(Color3.fromRGB(255, 244, 224), EMBER),
				Transparency = NumberSequence.new(0.5, 1),
				Lifetime = 0.15,
				LightEmission = 0.2,
			},
		},
		Light = { Level = 2, Color = EMBER, Lift = 1, Charge = 0.2, Dip = 0.1 }, -- Charge/Dip: 0..1 dari puncak
		Glint = { Color = Color3.fromRGB(255, 240, 214), Size = 0.6, Life = 0.12 },
		Glow = { Color = EMBER, Size = 6, Life = 0.3 },
		Cut = { Color = Color3.fromRGB(255, 248, 232), Size = 1.5, Squash = 2.6, Life = 0.1 },
		Embers = { Color = EMBER, Count = 14, Speed = 16, Size = 0.3, Life = 0.55 },
		Sparks = { Basic = 5, Heavy = 9, Skill = 14 },
		Dust = {
			Step = { Count = 6, Speed = 6, Size = 1.6 },
			Cleave = { Count = 14, Speed = 11, Size = 2.6 },
		},
		Shake = { Swing3 = { 0.1, 0.16 }, CleaveDown = { 0.28, 0.25 } }, -- studs, dtk
		Fov = { Degrees = 5, Time = 0.16 },
	},
}
