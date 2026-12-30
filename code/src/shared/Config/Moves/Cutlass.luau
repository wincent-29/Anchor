--!strict
-- Gerak Cutlass: combo 3 tebasan cepat satu tangan (kanan ke kiri, kiri ke kanan, naik). Skill-nya Slash Dash
-- (ToolSkillsConfig), jadi `Skill` di sini kosong. Arti tiap isian: Moves/init.
-- Waktu = BEATS di assets/animations/stage/clips/Blade/CutlassSlash*.py.

local STEEL = Color3.fromRGB(240, 245, 250)
local EDGE = Color3.fromRGB(62, 74, 92) -- abu kebiruan gelap: membuat sabitnya terbaca di atas pasir & langit

-- Sabit angin (Client/Vfx/BladeArc). Path = ujung bilah di ruang root pada awal, tengah, akhir ayunan (diukur di Play;
-- klip diganti = ukur ulang). Lean = derajat lapisan condong ke arah kamera belakang.
local function arc(grow: number, width: number, lean: number, path: { Vector3 })
	return {
		Path = path,
		Grow = grow,
		Sweep = 0.1,
		Hold = 0.12,
		Fade = 0.24,
		Layers = {
			-- Garis tepi gelap, muka sabit, lalu lapisan rebah yang mengisi dari atas & samping.
			{ Width = width * 1.12, Lean = lean, Out = 0.3, Depth = -0.3, Color = EDGE, Transparency = 0.15 },
			{ Width = width, Lean = lean, Color = STEEL, Transparency = 0.05, Emission = 0.2 },
			{ Width = width * 0.9, Lean = lean * 0.2, Color = STEEL, Transparency = 0.45, Emission = 0.1 },
		},
	}
end

local function cut(size: number, shards: number)
	return {
		Size = size,
		Life = 0.2,
		Color = Color3.fromRGB(255, 250, 240),
		Edge = EDGE,
		Shards = {
			Count = shards,
			Speed = 24,
			Spread = 28,
			Size = 0.9,
			Life = 0.28,
			Transparency = 0.1,
			Color = STEEL,
			Drag = 4,
			Fall = 30,
		},
	}
end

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
		Arcs = {
			Slash1 = arc(
				1.2,
				0.75,
				62,
				{ Vector3.new(3.6, 2.9, 2), Vector3.new(3, 1.3, -4.3), Vector3.new(-2.5, 1.7, -3) }
			),
			Slash2 = arc(
				1.25,
				0.75,
				62,
				{ Vector3.new(-2.8, 1.4, 0.8), Vector3.new(0.6, 1.1, -3.9), Vector3.new(4.6, 2.8, 0) }
			),
			Slash3 = arc(
				1.35,
				0.9,
				60,
				{ Vector3.new(1, -2.6, -2.2), Vector3.new(1.8, -0.4, -4.9), Vector3.new(2.8, 3, -3.2) }
			),
		},
		Trail = {
			Portion = 0.35, -- bagian bilah dari ujung
			Info = {
				Color = ColorSequence.new(STEEL),
				Transparency = NumberSequence.new(0.55, 1),
				Lifetime = 0.1,
				LightEmission = 0.1,
				WidthScale = NumberSequence.new(1, 0.1),
			},
		},
		Cuts = { Basic = cut(2.6, 4), Last = cut(3.6, 7) },
		-- Arah garis sayatan di ruang root, sama dengan arah ayunannya.
		CutAim = {
			Slash1 = Vector3.new(-1, -0.25, 0),
			Slash2 = Vector3.new(1, 0.3, 0),
			Slash3 = Vector3.new(0.3, 1, 0),
		},
		-- Tebasan naik: goresan angin ke atas & debu di kaki.
		Rise = {
			Offset = Vector3.new(1.2, -2.2, -3),
			Aim = Vector3.new(0.25, 1, -0.35),
			Lines = {
				Count = 6,
				Speed = 26,
				Spread = 16,
				Size = 2.2,
				Life = 0.26,
				Transparency = 0.25,
				Color = STEEL,
				Drag = 5,
			},
			Dust = { Count = 4, Speed = 9, Size = 1.6, Life = { 0.3, 0.5 }, Transparency = 0.3 },
		},
		Feel = { Slash1 = "Light", Slash2 = "Light", Slash3 = "Finisher" }, -- Config.HitFeedback.Feels
	},
}
