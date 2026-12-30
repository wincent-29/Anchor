--!strict
-- Gerak Cutlass: combo 3 tebasan cepat satu tangan (kanan ke kiri, kiri ke kanan, naik). Skill-nya Slash Dash
-- (ToolSkillsConfig), jadi `Skill` di sini kosong. Arti tiap isian: Moves/init.
-- Waktu = BEATS di assets/animations/stage/clips/Blade/CutlassSlash*.py.

local VfxConfig = require(script.Parent.Parent.VfxConfig)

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
	Idle = "rbxassetid://129819576826070",
	Walk = "rbxassetid://89718091870036",
	Sprint = "rbxassetid://137853918473272",
	Air = "rbxassetid://92592749991633",
	Combo = { "Slash1", "Slash2", "Slash3" },
	ComboReset = 0.1,

	Moves = {
		Slash1 = slash("rbxassetid://76076907762029", 0.75, 0.2),
		Slash2 = slash("rbxassetid://108894043291072", 0.75, 0.2),
		Slash3 = slash("rbxassetid://140121465008871", 0.8, 0.4),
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
		-- Jejak bertekstur goresan, sama dengan pukulan biasa Dual Dagger.
		Trail = {
			Portion = 0.7, -- bagian bilah dari ujung
			Info = {
				Texture = VfxConfig.SlashArc,
				TextureMode = Enum.TextureMode.Stretch,
				Color = ColorSequence.new(Color3.fromRGB(236, 238, 236)),
				Transparency = NumberSequence.new(0.3, 0.8),
				Lifetime = 0.13,
				LightEmission = 0.1,
				Brightness = 1,
			},
		},
		Feel = { Slash1 = "Light", Slash2 = "Light", Slash3 = "Finisher" }, -- Config.HitFeedback.Feels
	},
}
