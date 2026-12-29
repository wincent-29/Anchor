--!strict
-- Gerak Boarding Axe: 3 pukulan beruntun (ke-3 hantaman dari atas kepala), skill Cleave Down (bacokan lurus ke satu musuh).
-- Arti tiap isian: Moves/init. Waktu = BEATS di assets/animations/stage/clips/Heavy/BoardingAxe*.py (kaki terkunci).

local Weapons = require(script.Parent.Parent.Balancing.Weapons)

local STEEL = Color3.fromRGB(226, 230, 234)
local EMBER = Color3.fromRGB(255, 196, 128)

-- Pukulan biasa tidak mendorong & tidak menyentak musuh (user 2026-12-29): dorongan sekecil apa pun membatalkan serangannya.
-- Hanya Cleave Down yang menyentak. Pukulan 1 & 2 berangka sama, hanya arahnya yang berbeda.
local function chop(animation: string)
	return {
		Animation = animation,
		Length = 0.92,
		FadeIn = 0.1,
		FadeOut = 0.15,
		Walk = true,
		LockAt = 0.17,
		CancelAt = 0.55, -- jarak ke pukulan berikutnya
		Motion = {},
		Hits = {
			{
				From = 0.23,
				To = 0.31,
				Shape = "Cone",
				Range = 6,
				Degrees = 45,
				MaxTargets = 1,
			},
		},
	}
end

return {
	Grip = CFrame.new(0, 0, 0.65), -- tangan kanan di tengah gagang, tangan kiri di pangkalnya (dibaca juga oleh weapons.py)
	FreeWeapon = true,
	Idle = "rbxassetid://110536125954364",
	Walk = "rbxassetid://103568585596656",
	Sprint = "rbxassetid://109629108243604",
	Air = "rbxassetid://137842521550941",
	Combo = { "Swing1", "Swing2", "Swing3" },
	ComboReset = 0.1, -- sesudah klipnya habis kapak kembali siaga, jadi mulai dari pukulan 1 lagi

	Skill = {
		DisplayName = "Cleave Down",
		Move = "CleaveDown",
		Cooldown = Weapons.BoardingAxe.Skill.Cooldown,
		Damage = Weapons.BoardingAxe.Skill.Damage,
	},

	Moves = {
		Swing1 = chop("rbxassetid://137848771247332"), -- kanan atas ke kiri bawah
		Swing2 = chop("rbxassetid://99908375625942"), -- balik ke kanan, mata kapak dibalik
		-- Diangkat ke atas kepala lalu dihantam lurus ke bawah: lebih sempit, lebih sakit.
		Swing3 = {
			Animation = "rbxassetid://124459872050944",
			Length = 1.13,
			FadeIn = 0.1,
			FadeOut = 0.2,
			Walk = true,
			LockAt = 0.22,
			CancelAt = 0.7,
			Motion = {},
			Hits = {
				{
					From = 0.3,
					To = 0.38,
					Shape = "Cone",
					Range = 6.5,
					Degrees = 35,
					MaxTargets = 1,
					Damage = 1.4,
				},
			},
		},
		CleaveDown = {
			Animation = "rbxassetid://91691425301236",
			Length = 1.5,
			FadeIn = 0.1,
			FadeOut = 0.2,
			Walk = false,
			LockAt = 0.6,
			CancelAt = 1.3,
			Motion = { { From = 0.66, To = 0.78, Distance = 1.5, Ease = 1.5 } },
			Hits = {
				{
					From = 0.73, -- kapak sudah turun setinggi kepala
					To = 0.83,
					Shape = "Line",
					Range = 7,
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
			Swing1 = { Swish = 0.16, On = 0.19, Off = 0.32 },
			Swing2 = { Swish = 0.16, On = 0.19, Off = 0.32 },
			Swing3 = { Swish = 0.22, On = 0.26, Off = 0.37, Dust = 0.33, Shake = 0.33 },
			CleaveDown = {
				Lift = 0.04,
				Lamp = 0.25,
				Glint = 0.57,
				Release = 0.66,
				Swish = 0.66,
				On = 0.7,
				Land = 0.79,
				Off = 0.84,
				Shake = 0.79,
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
