--!strict
-- Gerak Dual Dagger: combo 3 pukulan cepat (kanan, kiri, dua bilah membuka), bonus dari belakang; Crosscut Vault (tebas
-- silang + salto mundur) lalu tekan lagi untuk Pounce. Arti tiap isian: Moves/init.
-- Waktu = CLIPS di assets/animations/source/dual_dagger_moves.py. Pose siap Crosscut Vault ada di dalam klipnya (0,94-1,68):
-- tidak ditekan = berdiri santai lagi.

local Weapons = require(script.Parent.Parent.Balancing.Weapons)

local BEHIND = 1.75 -- pengali tebasan biasa dari belakang musuh
local BONE = Color3.fromRGB(236, 238, 236)
local STEEL = Color3.fromRGB(255, 236, 206)
local EMBER = Color3.fromRGB(232, 178, 122)
local ARC = "rbxassetid://88203089411772" -- assets/vfx/SlashArc.png

-- Pukulan biasa tidak mendorong & tidak membuat musuh terhenti; itu hanya dari skill (keputusan user).
local function slash(animation: string, length: number)
	return {
		Animation = animation,
		Length = length,
		FadeIn = 0.07,
		FadeOut = 0.15,
		Walk = true,
		LockAt = 0.08,
		CancelAt = 0.32, -- jarak antar pukulan; awal klip berikutnya = pose di detik ini
		Motion = {},
		Hits = {
			{
				From = 0.13,
				To = 0.2,
				Shape = "Cone",
				Range = 5,
				Degrees = 45,
				MaxTargets = 1,
				BehindBonus = BEHIND,
			},
		},
	}
end

-- Kemiringan senjata di genggaman (derajat): 0 = tegak lurus lengan bawah, 90 = meneruskan lengan. Tetap selama bermain karena
-- pergelangan tidak dianimasikan. Mengubahnya = jalankan ulang assets/animations/source/no_wrist.py & unggah klipnya.
local TILT = 45

return {
	Grip = CFrame.new(0, -0.158, 0) * CFrame.Angles(math.rad(-TILT), 0, 0),
	Idle = "rbxassetid://75581005848629",
	Walk = "rbxassetid://73519867419621",
	Sprint = "rbxassetid://137394749044766",
	Air = "rbxassetid://81228449866917",
	Combo = { "Slash1", "Slash2", "Slash3" },
	ComboReset = 0.1, -- sesudah klipnya habis tangan kembali siaga, jadi mulai dari kanan lagi

	Skill = {
		DisplayName = "Crosscut Vault",
		Move = "CrosscutVault",
		Cooldown = Weapons.DualDagger.Skill.Cooldown,
		Damage = Weapons.DualDagger.Skill.Damage,
	},

	Moves = {
		Slash1 = slash("rbxassetid://71742890522312", 0.75),
		Slash2 = slash("rbxassetid://96851561621524", 0.85),
		Slash3 = slash("rbxassetid://96319909613123", 0.8),
		CrosscutVault = {
			Animation = "rbxassetid://75269052794066",
			Length = 2.05,
			FadeIn = 0.07,
			FadeOut = 0.2,
			Walk = false,
			LockAt = 0.15,
			CancelAt = 0.94, -- sejak pose siap
			-- Tinggi salto ada di animasi.
			Motion = {
				{ From = 0.31, To = 0.76, Distance = -9 },
				{ From = 0.76, To = 0.9, Distance = -1, Ease = 2 },
			},
			Hits = {
				{
					From = 0.18,
					To = 0.25,
					Shape = "Cone",
					Range = 8.5,
					Degrees = 70,
					Damage = 0.5,
					Push = 2,
					PushTime = 0.15,
					Stagger = 0.4,
				},
			},
			Recast = { From = 0.92, To = 1.68, Move = "Pounce" },
		},
		Pounce = {
			Animation = "rbxassetid://126719043701122",
			Length = 0.95,
			FadeIn = 0.05,
			FadeOut = 0.2,
			Walk = false,
			LockAt = 0.05,
			CancelAt = 0.5,
			Motion = {
				{ From = 0.06, To = 0.33, Distance = 17, Ease = 1.3 },
				{ From = 0.33, To = 0.47, Distance = 1, Ease = 2 },
			},
			Hits = {
				{
					From = 0.08,
					To = 0.35,
					Shape = "Path",
					Range = 3.5,
					Ahead = 2,
					Push = 3,
					PushTime = 0.15,
					Stagger = 0.4,
					SingleBelowTier = 4, -- Mastery: menembus semua musuh di jalur
				},
			},
		},
	},

	Effects = {
		-- Bunyi: At = detik klip saat diputar.
		Pitch = 0.05,
		Range = { Basic = 60, Skill = 100 },
		Sounds = {
			Swish = {
				{ Asset = "rbxassetid://85851635271000", Volume = 0.45 },
				{ Asset = "rbxassetid://108919765215591", Volume = 0.45 },
			},
			Hit = {
				{ Asset = "rbxassetid://97174874951458", Volume = 0.75 },
				{ Asset = "rbxassetid://87007696411666", Volume = 0.75 },
			},
			SkillHit = { { Asset = "rbxassetid://101960500313687", Volume = 1 } },
			Cross = { { Asset = "rbxassetid://111357464764914", Volume = 0.75 } },
			Vault = { { Asset = "rbxassetid://75551458948254", Volume = 0.6 } },
			Pounce = { { Asset = "rbxassetid://122370636803346", Volume = 0.8 } },
		},
		-- Detik tiap kejadian (jejak hanya menyala selama bilah terayun).
		Times = {
			Slash1 = { Swish = 0.08, On = 0.09, Off = 0.21 },
			Slash2 = { Swish = 0.07, On = 0.08, Off = 0.21 },
			Slash3 = { Swish = 0.08, On = 0.09, Off = 0.21 },
			CrosscutVault = {
				Swish = 0.13,
				On = 0.15,
				Arc = 0.16,
				Hit = 0.21,
				Off = 0.28,
				Shake = 0.21,
				Leap = 0.31,
				Land = 0.76,
				Ready = 0.92,
			},
			Pounce = { Start = 0, Leap = 0.05, On = 0.1, Rip = 0.2, Shake = 0.24, Off = 0.29, Skid = 0.34 },
		},
		-- Jejak bilah: pukulan biasa bertekstur goresan, Pounce garis tipis polos. X tidak memakainya: sudah ada dua sabit.
		Trail = {
			Portion = { Basic = 0.7, Dash = 0.17 }, -- bagian bilah dari ujung yang meninggalkan jejak
			Basic = {
				Texture = ARC,
				TextureMode = Enum.TextureMode.Stretch,
				Color = ColorSequence.new(BONE),
				Transparency = NumberSequence.new(0.3, 0.8),
				Lifetime = 0.13,
				LightEmission = 0.1,
				Brightness = 1,
			},
			-- Pounce: badan melaju 60+ studs/dtk, jadi umur ini = dua garis sejajar +-15 studs.
			Dash = {
				Color = ColorSequence.new(STEEL, EMBER),
				Transparency = NumberSequence.new(0.4, 1),
				WidthScale = NumberSequence.new(1, 0),
				Lifetime = 0.28,
				LightEmission = 0.3,
				Brightness = 1,
			},
		},
		-- Dua sabit silang tebasan X (Vfx/SlashArc). Tilt = kemiringan (derajat), Lift & Ahead = pusatnya dari pusat badan
		-- (studs), Delay = sabit kiri menyusul (dtk). Diukur dari jalur ujung bilah di klipnya.
		Arc = {
			Image = ARC,
			Color = BONE,
			Edge = EMBER,
			Radius = 5,
			Width = 1.7,
			Depth = 0.7,
			Degrees = 140,
			Sweep = 0.07,
			Fade = 0.16,
			Transparency = 0.1,
			Emission = 0.35,
			Tilt = 36,
			Lift = 1.2,
			Ahead = 0.6,
			Delay = 0.015,
		},
		Light = { Color = STEEL, Level = 2, Lift = 0.5 }, -- lampu yang mengikuti kedua bilah saat jurus
		Glow = { Color = EMBER, Size = 6, Life = 0.22 }, -- cap cahaya di tanah
		-- Garis sayatan miring sesaat di tiap musuh yang kena jurus. Ahead = titik cahaya lantai di depan badan.
		Cut = { Color = STEEL, HitSize = 1.2, Squash = 2.6, Life = 0.1, Ahead = 3, Tilt = 48 },
		Glint = { Color = BONE, Size = 0.6, Life = 0.12 }, -- kilau di ujung bilah = tanda boleh tekan lagi
		-- Bayangan di tanah selama salto (assets/vfx/Glow.png); Shrink = mengecil di puncak.
		Shadow = { Image = "rbxassetid://134387116015875", Size = 5, Transparency = 0.6, Shrink = 0.35 },
		Sparks = { Basic = 4, Skill = 12 },
		Dust = {
			Leap = { Count = 10, Speed = 9, Size = 2.2 },
			Land = { Count = 14, Speed = 11, Size = 2.6 },
			Dash = { Count = 18, Speed = 13, Size = 3 },
			Skid = { Count = 12, Speed = 9, Size = 2.4 },
		},
		-- Garis angin sejajar arah gerak: melesat (Dash), dan tipis saat salto (Vault). Radius = sebarannya di sekitar badan.
		Wind = {
			Dash = { Count = 10, Speed = 42, Life = 0.22, Radius = 2.6 },
			Vault = { Count = 4, Speed = 24, Life = 0.25, Radius = 2.2 },
		},
		Shake = { Cross = { 0.14, 0.18 }, Pounce = { 0.22, 0.22 } }, -- studs, dtk
		Fov = { Degrees = 6, Time = 0.25 },
	},
}
