--!strict
-- Gerak Dual Dagger: kanan-kiri tercepat, bonus dari belakang; Crosscut Vault (tebas silang + salto mundur) lalu tekan
-- lagi untuk Pounce. Arti tiap isian: Moves/init. Waktu = assets/animations/stage/clips/TwinBlades/DualDagger*_v6.py.
-- Pose siap Crosscut Vault ada di dalam klipnya (1,10-2,00): tidak ditekan = berdiri lagi sampai 2,30.

local Weapons = require(script.Parent.Parent.Balancing.Weapons)

local BEHIND = 1.75 -- pengali tebasan biasa dari belakang musuh
local BONE = Color3.fromRGB(236, 238, 236)
local STEEL = Color3.fromRGB(255, 236, 206)
local EMBER = Color3.fromRGB(232, 178, 122)

local function slash(animation: string, length: number, from: number, to: number)
	return {
		Animation = animation,
		Length = length,
		FadeIn = 0.1,
		FadeOut = 0.15,
		Walk = true,
		LockAt = from - 0.1,
		CancelAt = to, -- tangan yang lain langsung menyambung
		Motion = {},
		Hits = {
			{
				From = from,
				To = to,
				Shape = "Cone",
				Range = 5,
				Degrees = 45,
				MaxTargets = 1,
				BehindBonus = BEHIND,
				Push = 0.2,
				PushTime = 0.1,
			},
		},
	}
end

-- Kemiringan senjata di genggaman (derajat): 0 = tegak lurus lengan bawah, 90 = meneruskan lengan. Tetap selama bermain karena
-- pergelangan tidak dianimasikan. Mengubahnya = jalankan ulang assets/animations/source/no_wrist.py & unggah klipnya.
local TILT = 45

return {
	Grip = CFrame.new(0, -0.158, 0) * CFrame.Angles(math.rad(-TILT), 0, 0),
	Idle = "rbxassetid://135564630895919",
	Walk = "rbxassetid://82530174830909",
	Sprint = "rbxassetid://137751074292052",
	Air = "rbxassetid://102080362949124",
	Combo = { "SlashR", "SlashL" },
	ComboReset = 0.1, -- sesudah klipnya habis tangan kembali siaga, jadi mulai dari kanan lagi

	Skill = {
		DisplayName = "Crosscut Vault",
		Move = "CrosscutVault",
		Cooldown = Weapons.DualDagger.Skill.Cooldown,
		Damage = Weapons.DualDagger.Skill.Damage,
	},

	Moves = {
		SlashR = slash("rbxassetid://108094281584333", 0.85, 0.33, 0.4),
		SlashL = slash("rbxassetid://72285038702757", 0.8, 0.26, 0.33),
		CrosscutVault = {
			Animation = "rbxassetid://108087944154647",
			Length = 2.3,
			FadeIn = 0.08,
			FadeOut = 0.2,
			Walk = false,
			LockAt = 0.26,
			CancelAt = 1.1, -- sejak pose siap
			-- Tinggi salto ada di animasi.
			Motion = {
				{ From = 0.47, To = 0.92, Distance = -9 },
				{ From = 0.92, To = 1.1, Distance = -1, Ease = 2 },
			},
			Hits = {
				{
					From = 0.36,
					To = 0.43,
					Shape = "Cone",
					Range = 8.5,
					Degrees = 70,
					Damage = 0.5,
					Push = 2,
					PushTime = 0.15,
					Stagger = 0.4,
				},
			},
			Recast = { From = 1.05, To = 2, Move = "Pounce" },
		},
		Pounce = {
			Animation = "rbxassetid://133289409030269",
			Length = 1.06,
			FadeIn = 0.05,
			FadeOut = 0.2,
			Walk = false,
			LockAt = 0.05,
			CancelAt = 0.62,
			Motion = {
				{ From = 0.06, To = 0.34, Distance = 17, Ease = 1.3 },
				{ From = 0.34, To = 0.48, Distance = 1, Ease = 2 },
			},
			Hits = {
				{
					From = 0.08,
					To = 0.36,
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
		-- Detik tiap kejadian (jejak hanya menyala selama hitbox aktif).
		Times = {
			SlashR = { Swish = 0.29, On = 0.33, Off = 0.41 },
			SlashL = { Swish = 0.22, On = 0.26, Off = 0.34 },
			CrosscutVault = {
				Swish = 0.3,
				On = 0.32,
				Hit = 0.37,
				Off = 0.44,
				Shake = 0.45,
				Leap = 0.5,
				Land = 0.92,
				Ready = 1.1,
			},
			Pounce = { Start = 0, Leap = 0.05, On = 0.17, Rip = 0.18, Shake = 0.27, Off = 0.29, Skid = 0.38 },
		},
		Trail = {
			Portion = 0.7, -- bagian bilah dari ujung yang meninggalkan jejak
			Basic = {
				Color = ColorSequence.new(BONE),
				Transparency = NumberSequence.new(0.8, 1),
				WidthScale = NumberSequence.new(1, 0.4),
				Lifetime = 0.09,
				LightEmission = 0.05,
				Brightness = 1,
			},
			Skill = {
				Color = ColorSequence.new(STEEL, EMBER),
				Transparency = NumberSequence.new(0.55, 1),
				WidthScale = NumberSequence.new(1, 0.25),
				Lifetime = 0.15,
				LightEmission = 0.2,
				Brightness = 1,
			},
		},
		Light = { Color = STEEL, Level = 2, Lift = 0.5 }, -- lampu yang mengikuti kedua bilah saat jurus
		Glow = { Color = EMBER, Size = 6, Life = 0.22 }, -- cap cahaya di tanah
		-- Garis sayatan miring sesaat: X di depan badan saat menyilang, satu garis di tiap musuh yang kena jurus.
		Cut = { Color = STEEL, Size = 1.6, HitSize = 1.2, Squash = 2.6, Life = 0.1, Ahead = 3, Tilt = 48 },
		Glint = { Color = BONE, Size = 0.6, Life = 0.12 }, -- kilau di ujung bilah = tanda boleh tekan lagi
		Sparks = { Basic = 4, Skill = 12 },
		Dust = {
			Leap = { Count = 10, Speed = 9, Size = 2.2 },
			Land = { Count = 14, Speed = 11, Size = 2.6 },
			Dash = { Count = 18, Speed = 13, Size = 3 },
			Skid = { Count = 12, Speed = 9, Size = 2.4 },
		},
		Wind = { Count = 10, Speed = 42, Life = 0.22, Spread = 6 }, -- garis angin saat melesat
		Shake = { Cross = { 0.14, 0.18 }, Pounce = { 0.22, 0.22 } }, -- studs, dtk
		Fov = { Degrees = 6, Time = 0.25 },
	},
}
