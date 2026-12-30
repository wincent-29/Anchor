--!strict
-- Active Skill milik tool (dirujuk ToolsConfig.Tools[id].Skill). Gerak & waktunya dijalankan DashSkillSimulation, damage
-- oleh ToolSkillService, suara & efek oleh ToolSkillController. Angka awal *(AI)*.
-- `Clip` = letak ketukan di dalam animasi (dtk); hanya diubah bila animasinya dibuat ulang (assets/animations).

local Weapons = require(script.Parent.Balancing.Weapons)

local VfxConfig = require(script.Parent.VfxConfig)

-- Warna jurus Dual Dagger.
local BONE = Color3.fromRGB(236, 238, 236)
local STEEL = Color3.fromRGB(255, 236, 206)
local EMBER = Color3.fromRGB(232, 178, 122)

export type Cue = { Asset: string, Volume: number }
export type DashSkill = {
	DisplayName: string,
	Damage: { [number]: number }, -- per tier tool
	Cooldown: number,
	ChargeTime: number,
	Distance: number,
	DashTime: number,
	DashDelay: number,
	Recovery: number,
	HitRadius: number,
	HitAhead: number,
	TurnSpeed: number,
	MaxForce: number,
	MaxRise: number,
	Animation: string,
	Clip: { Start: number, Charged: number, FadeIn: number, FadeOut: number },
	Sound: {
		Range: number,
		PitchVariation: number,
		ChargeFade: number,
		Charge: Cue,
		Dash: { Cue },
		Hit: { Cue }, -- urut musuh ke-1, 2, 3+ dalam satu dash
	},
	Vfx: { [string]: any }, -- bentuk tiap bagian: Client/Skills/DashVfx, Vfx/SlashArc, Vfx/BladeFx
	Feel: string?, -- Config.HitFeedback.Feels
	Camera: { FovKick: number, FovSpeed: number, ShakeStuds: number, ShakeTime: number, ShakeFrequency: number },
}

return {
	-- Cutlass: tahan untuk mengangkat pedang, lepas untuk menebas lurus menembus semua musuh di jalur.
	SlashDash = {
		DisplayName = "Slash Dash",
		Damage = Weapons.Cutlass.Skill.Damage,
		Cooldown = Weapons.Cutlass.Skill.Cooldown, -- dtk sejak dilepas
		ChargeTime = 0.7, -- dtk minimal menahan; dilepas lebih cepat = tetap menebas begitu penuh
		Distance = 28, -- studs
		DashTime = 0.36, -- dtk menempuh Distance
		DashDelay = 0.11, -- ancang-ancang setelah dilepas
		Recovery = 0.5, -- dtk membungkuk sebelum bisa jalan lagi
		HitRadius = 3.5, -- setengah lebar jalur tebasan (studs)
		HitAhead = 2, -- jangkauan bilah di depan badan
		TurnSpeed = 12, -- kecepatan badan berputar ke arah kamera saat menahan
		MaxForce = 1e6, -- cukup mengalahkan kontrol jalan Humanoid
		MaxRise = 30, -- kecepatan naik terbesar saat melesat (studs/dtk); menahan lontaran dari puing & tanjakan

		Animation = "rbxassetid://97443683099583",
		Clip = { Start = 0.15, Charged = 0.85, FadeIn = 0.1, FadeOut = 0.35 },

		Sound = {
			Range = 120, -- studs
			PitchVariation = 0.06, -- +/- acak tiap bunyi
			ChargeFade = 0.12, -- dtk memudar bila tahanan dibatalkan / dilepas
			Charge = { Asset = "rbxassetid://113528663909168", Volume = 0.7 },
			Dash = {
				{ Asset = "rbxassetid://132981739024425", Volume = 1 },
				{ Asset = "rbxassetid://139135971465839", Volume = 1 },
				{ Asset = "rbxassetid://83709760557497", Volume = 1 },
			},
			Hit = {
				{ Asset = "rbxassetid://77288892692365", Volume = 1 },
				{ Asset = "rbxassetid://84822575878113", Volume = 1 },
				{ Asset = "rbxassetid://131650013022362", Volume = 1 },
			},
		},

		Vfx = {
			-- Ukuran & lamanya disamakan dengan jurus Dual Dagger (Moves/DualDagger).
			-- Lampu di ujung bilah; Charged = terang saat tahanan penuh (1 = saat melesat).
			Light = { Level = 2, Charged = 0.35, Lift = 0.5, Color = STEEL },
			Glint = { Color = BONE, Size = 0.6, Life = 0.12 }, -- kilau tanda tahanan penuh
			Trail = {
				Portion = 0.17, -- bagian bilah dari ujung
				Info = {
					Color = ColorSequence.new(STEEL, EMBER),
					Transparency = NumberSequence.new(0.4, 1),
					WidthScale = NumberSequence.new(1, 0),
					Lifetime = 0.28,
					LightEmission = 0.3,
					Brightness = 1,
				},
			},
			TrailAt = 0.215, -- detik phase Dash; sebelum ini bilah melompat di klipnya, jejaknya jadi bidang bersudut
			TrailLinger = 0.1, -- dtk jejak tetap menyala setelah dash
			SlashAt = 0.19, -- detik phase Dash saat bilah menebas
			-- Sabit (Vfx/SlashArc) yang ikut badan. Tilt = kemiringan (derajat), Lift & Ahead = pusatnya dari pusat badan (studs).
			Arc = {
				Image = VfxConfig.SlashArc,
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
			},
			Wind = { Count = 10, Speed = 42, Life = 0.22, Radius = 2.6, Color = BONE },
			Dust = {
				Dash = { Count = 18, Speed = 13, Size = 3 },
				Skid = { Count = 12, Speed = 9, Size = 2.4 },
			},
			Glow = { Color = EMBER, Size = 6, Life = 0.22, Ahead = 3 }, -- cap cahaya di tanah saat mendarat
			Cut = { Color = STEEL, HitSize = 1.2, Squash = 2.6, Life = 0.1, Tilt = 48 }, -- garis sayatan di tiap musuh
		},

		Feel = "Dash",
		-- Hanya layar pemain yang menebas.
		Camera = { FovKick = 6, FovSpeed = 10, ShakeStuds = 0.25, ShakeTime = 0.25, ShakeFrequency = 34 },
	},
} :: { [string]: DashSkill }
