--!strict
-- Gerak Cutlass: combo 3 tebasan cepat satu tangan (kanan ke kiri, kiri ke kanan, naik). Skill-nya Slash Dash
-- (ToolSkillsConfig), jadi `Skill` di sini kosong. Arti tiap isian: Moves/init.
-- Waktu = BEATS di assets/animations/stage/clips/Blade/CutlassSlash*.py.

local STEEL = Color3.fromRGB(226, 230, 234)

local function slash(animation: string, length: number, push: number)
	return {
		Animation = animation,
		Length = length,
		FadeIn = 0.1,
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

-- Kemiringan senjata di genggaman (derajat): 0 = tegak lurus lengan bawah, 90 = meneruskan lengan. Tetap selama bermain karena
-- pergelangan tidak dianimasikan. Mengubahnya = jalankan ulang assets/animations/source/no_wrist.py & unggah klipnya.
local TILT = 50

return {
	Grip = CFrame.new(0, -0.158, 0) * CFrame.Angles(math.rad(-TILT), 0, 0),
	Idle = "rbxassetid://135841520439464",
	Walk = "rbxassetid://129568517099371",
	Sprint = "rbxassetid://133180191677353",
	Air = "rbxassetid://119350931353961",
	Combo = { "Slash1", "Slash2", "Slash3" },
	ComboReset = 0.1,

	Moves = {
		Slash1 = slash("rbxassetid://115327247028872", 0.75, 0.2),
		Slash2 = slash("rbxassetid://131425954725037", 0.75, 0.2),
		Slash3 = slash("rbxassetid://126636923868337", 0.8, 0.4),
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
