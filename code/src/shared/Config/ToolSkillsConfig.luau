--!strict
-- Active Skill milik tool (dirujuk ToolsConfig.Tools[id].Skill). Gerak & waktunya dijalankan DashSkillSimulation, damage
-- oleh ToolSkillService, suara & efek oleh ToolSkillController. Angka awal *(AI)*.
-- `Clip` = letak ketukan di dalam animasi (dtk); hanya diubah bila animasinya dibuat ulang (assets/animations).

local Weapons = require(script.Parent.Balancing.Weapons)

local STEEL = Color3.fromRGB(240, 245, 250)
local EDGE = Color3.fromRGB(62, 74, 92)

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
	Vfx: { [string]: any }, -- bentuk tiap bagian: Client/Skills/DashVfx, Vfx/BladeArc, Vfx/ThrustWind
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
			-- Menahan: goresan angin terhisap ke bilah dari bola beradius Radius.
			Gather = {
				Radius = 3.2,
				Rate = 26,
				Lines = {
					Count = 0,
					Speed = 9,
					Spread = 0,
					Size = 1.5,
					Life = 0.36,
					Transparency = 0.25,
					Color = STEEL,
				},
			},
			-- Lampu di ujung bilah; Charged = terang saat tahanan penuh (1 = saat melesat).
			Light = { Level = 2, Charged = 0.35, Lift = 0.8, Color = Color3.fromRGB(214, 230, 255) },
			Star = { Size = 1.8, Life = 0.26, Color = Color3.fromRGB(255, 252, 244) },

			Trails = {
				{ Portion = 0.75, Lifetime = 0.3, Transparency = 0.5, Emission = 0, Color = EDGE },
				{ Portion = 0.45, Lifetime = 0.22, Transparency = 0.2, Emission = 0.2, Color = STEEL },
			},
			TrailAt = 0.215, -- detik phase Dash; sebelum ini bilah melompat di klipnya, jejaknya jadi bidang bersudut
			TrailLinger = 0.1, -- dtk jejak tetap menyala setelah dash
			SlashAt = 0.19, -- detik phase Dash saat bilah menebas
			-- Path = ujung bilah di ruang root (diukur di Play).
			Arc = {
				Path = { Vector3.new(1, 4.3, -1), Vector3.new(3.6, 1.2, -3.9), Vector3.new(-2.4, 0.2, -4) },
				Grow = 1.7,
				Sweep = 0.1,
				Hold = 0.2,
				Fade = 0.26,
				Layers = {
					{ Width = 0.72, Lean = -40, Out = 0.45, Depth = -0.3, Color = EDGE, Transparency = 0.1 },
					{ Width = 0.64, Lean = -40, Color = STEEL, Transparency = 0, Emission = 0.25 },
					{ Width = 0.6, Lean = 5, Color = STEEL, Transparency = 0.4, Emission = 0.1 },
				},
			},
			Wind = {
				Count = 2,
				Speed = 7,
				Spread = 3,
				Size = 2.4,
				Slim = 1.2,
				Life = 0.32,
				Transparency = 0.3,
				Color = STEEL,
			},
			WindEvery = 0.03,
			WindRadius = 2.8,
			Launch = { Count = 5, Speed = 13, Size = 1.6, Life = { 0.35, 0.6 }, Transparency = 0.35 },
			Wake = { Count = 1, Speed = 7, Size = 1.4, Life = { 0.25, 0.45 }, Transparency = 0.4 },
			WakeEvery = 0.045,
			Land = { Count = 3, Speed = 14, Size = 1.7, Life = { 0.4, 0.75 }, Transparency = 0.2 },
			LandAhead = 3.5,
			Scar = { Length = 9, Width = 2.6, Life = 1.6, Transparency = 0.25, Color = Color3.fromRGB(58, 48, 40) },
			Cut = {
				Size = 4.2,
				Life = 0.24,
				Color = Color3.fromRGB(255, 250, 240),
				Edge = EDGE,
				Shards = {
					Count = 9,
					Speed = 32,
					Spread = 32,
					Size = 1.2,
					Life = 0.34,
					Transparency = 0.05,
					Color = STEEL,
					Drag = 4,
					Fall = 34,
				},
			},
			HitSparks = 0, -- diganti serpihan sesuai bahan musuh (Feel)
		},

		Feel = "Dash",
		-- Hanya layar pemain yang menebas.
		Camera = { FovKick = 6, FovSpeed = 10, ShakeStuds = 0.25, ShakeTime = 0.25, ShakeFrequency = 34 },
	},
} :: { [string]: DashSkill }
