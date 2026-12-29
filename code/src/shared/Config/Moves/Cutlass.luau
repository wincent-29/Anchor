--!strict
-- Gerak Cutlass: combo 3 tebasan cepat satu tangan (kanan ke kiri, kiri ke kanan, naik). Skill-nya Slash Dash
-- (ToolSkillsConfig), jadi `Skill` di sini kosong. Arti tiap isian: Moves/init.
-- Waktu = BEATS di assets/animations/stage/clips/Blade/CutlassSlash*.py.

local STEEL = Color3.fromRGB(226, 230, 234)

local function slash(animation: string, length: number, push: number)
	return {
		Animation = animation,
		Length = length,
		FadeIn = 0.05,
		FadeOut = 0.15,
		Walk = true,
		LockAt = 0.15,
		CancelAt = 0.42, -- jarak antar pukulan
		Motion = {},
		Hits = {
			{
				From = 0.2,
				To = 0.27,
				Shape = "Cone",
				Range = 6,
				Degrees = 45,
				MaxTargets = 1,
				Push = push,
				PushTime = 0.1,
			},
		},
	}
end

return {
	Idle = "rbxassetid://107286357587771",
	Walk = "rbxassetid://134695670056364",
	Sprint = "rbxassetid://115527733320716",
	Air = "rbxassetid://109854500689209",
	Combo = { "Slash1", "Slash2", "Slash3" },
	ComboReset = 0.1,

	Moves = {
		Slash1 = slash("rbxassetid://135669515299557", 0.75, 0.2),
		Slash2 = slash("rbxassetid://127199082165094", 0.75, 0.2),
		Slash3 = slash("rbxassetid://125526870122452", 0.8, 0.4),
	},

	Effects = {
		-- Detik klip untuk efek.
		Times = {
			Slash1 = { Swish = 0.13, On = 0.16, Off = 0.28 },
			Slash2 = { Swish = 0.13, On = 0.16, Off = 0.28 },
			Slash3 = { Swish = 0.13, On = 0.16, Off = 0.28 },
		},
		Range = 60, -- jarak suara (studs)
		Pitch = 0.08,
		Sounds = {
			Swish = {
				{ Asset = "rbxassetid://85851635271000", Volume = 0.5 },
				{ Asset = "rbxassetid://108919765215591", Volume = 0.5 },
			},
			Hit = {
				{ Asset = "rbxassetid://97174874951458", Volume = 0.8 },
				{ Asset = "rbxassetid://87007696411666", Volume = 0.8 },
			},
			LastHit = { { Asset = "rbxassetid://101960500313687", Volume = 0.9 } },
		},
		Trail = {
			Portion = 0.8, -- bagian bilah dari ujung
			Info = {
				Color = ColorSequence.new(STEEL),
				Transparency = NumberSequence.new(0.75, 1),
				Lifetime = 0.09,
				LightEmission = 0.05,
			},
		},
		Sparks = { Basic = 4, Last = 7 },
	},
}
