--!strict
-- Active Skill milik tool (dirujuk ToolsConfig.Tools[id].Skill). Gerak & waktunya dijalankan DashSkillSimulation, damage
-- oleh ToolSkillService, suara & efek oleh ToolSkillController. Angka awal *(AI)*.
-- `Clip` = letak ketukan di dalam animasi (dtk); hanya diubah bila animasinya dibuat ulang (assets/animations).

local Weapons = require(script.Parent.Balancing.Weapons)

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
	Vfx: {
		TrailLifetime: number,
		TrailLinger: number,
		TrailWidth: number,
		TrailTransparency: number,
		DustRate: number,
		DustLand: number,
		ReadySparks: number,
		HitSparks: number,
	},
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
			TrailLifetime = 0.16, -- dtk jejak bilah
			TrailLinger = 0.1, -- dtk jejak tetap menyala setelah dash
			TrailWidth = 0.45, -- bagian bilah dari ujung yang meninggalkan jejak (0..1)
			TrailTransparency = 0.45,
			DustRate = 45, -- partikel/dtk selama dash
			DustLand = 8, -- saat mendarat
			ReadySparks = 4, -- kilau bilah saat penuh
			HitSparks = 8,
		},

		-- Hanya layar pemain yang menebas.
		Camera = { FovKick = 6, FovSpeed = 10, ShakeStuds = 0.25, ShakeTime = 0.25, ShakeFrequency = 34 },
	},
} :: { [string]: DashSkill }
