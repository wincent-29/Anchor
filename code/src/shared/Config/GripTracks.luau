--!strict
-- DIBUAT OTOMATIS oleh assets/animations/source/grip_tracks.py. Jangan diedit dengan tangan.
-- Tangan kiri di gagang, per klip animasi: Offset = letaknya terhadap tangan kanan, Keys = { detik klip, bobot 0..1, geseran di
-- sepanjang gagang (stud, kosong = 0) }.
-- Klip ber-MoveSet.FreeWeapon: Offset hanya titik di gagang (tangan kiri tidak ikut diputar).
-- Hold = senjata yang disandarkan di bahu: letaknya terhadap UpperTorso (posisi = bagian dari ukuran UpperTorso).

export type Track = { Offset: CFrame, Keys: { { number } }, Hold: CFrame? }

local tracks: { [string]: Track } = {
	["rbxassetid://71204377498447"] = { -- BlunderbussAim
		Offset = CFrame.new(0, -0.158, -1.6, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://122785181053614"] = { -- BlunderbussAimWalk
		Offset = CFrame.new(0, -0.158, -1.45, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://122880929602611"] = { -- BlunderbussAir
		Offset = CFrame.new(0, -0.158, -1.72, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://90004530061176"] = { -- BlunderbussIdle
		Offset = CFrame.new(0, -0.158, -1.72, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://84826204474549"] = { -- BlunderbussPowderKick_v7
		Offset = CFrame.new(0, -0.158, -1.648, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, -0.072 },
			{ 0.267, 1, 0.048 },
			{ 0.483, 1, -0.022 },
			{ 0.8, 1, 0.048 },
			{ 0.967, 1, 0.014 },
			{ 1.083, 1, -0.101 },
			{ 1.35, 1, -0.072 },
		},
	},
	["rbxassetid://109028914851949"] = { -- BlunderbussShoot_v7
		Offset = CFrame.new(0, -0.158, -1.661, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.061 },
			{ 0.383, 0.995, 0.05 },
			{ 0.4, 0.844, 0.048 },
			{ 0.433, 0.259, 0.043 },
			{ 0.45, 0.043, 0.041 },
			{ 0.5, 0, 0.034 },
			{ 1.133, 0.007, -0.052 },
			{ 1.15, 0.198, -0.054 },
			{ 1.183, 0.857, -0.059 },
			{ 1.2, 1, -0.061 },
			{ 1.5, 1, -0.059 },
		},
	},
	["rbxassetid://103077190914516"] = { -- BlunderbussSprint
		Offset = CFrame.new(0, -0.158, -1.72, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.467, 1 } },
	},
	["rbxassetid://134268917207132"] = { -- BlunderbussWalk
		Offset = CFrame.new(0, -0.158, -1.72, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.6, 1 } },
	},
	["rbxassetid://109817260471237"] = { -- BoardingAxeAir
		Offset = CFrame.new(0, 0, 0.823, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://121843459472634"] = { -- BoardingAxeCleaveDown
		Offset = CFrame.new(0, 0, 0.8, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.022 },
			{ 0.65, 1 },
			{ 0.683, 1, 0.12 },
			{ 0.733, 1, 0.12 },
			{ 0.75, 1, 0.014 },
			{ 1.467, 1, 0.032 },
			{ 1.533, 1, 0.022 },
		},
	},
	["rbxassetid://115756954172056"] = { -- BoardingAxeIdle
		Offset = CFrame.new(0, 0, 0.823, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://135668195733408"] = { -- BoardingAxeSprint
		Offset = CFrame.new(0, 0, 0.846, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.467, 1 } },
	},
	["rbxassetid://98203641306251"] = { -- BoardingAxeSwing1
		Offset = CFrame.new(0, 0, 0.812, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.01 },
			{ 0.2, 1, -0.012 },
			{ 0.233, 1, 0.108 },
			{ 0.267, 1, 0.101 },
			{ 0.283, 1, 0.013 },
			{ 0.65, 1, -0.012 },
			{ 0.733, 1, 0.101 },
			{ 0.95, 1, 0.01 },
		},
	},
	["rbxassetid://119659997465318"] = { -- BoardingAxeSwing2
		Offset = CFrame.new(0, 0, 0.802, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1 },
			{ 0.267, 1, 0.033 },
			{ 0.417, 1 },
			{ 0.517, 1, 0.102 },
			{ 0.667, 1, 0.099 },
			{ 0.767, 1 },
			{ 0.917, 1, 0.02 },
		},
	},
	["rbxassetid://81989683526824"] = { -- BoardingAxeSwing3
		Offset = CFrame.new(0, 0, 0.8, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.106 },
			{ 0.083, 1 },
			{ 0.233, 1 },
			{ 0.25, 1, 0.097 },
			{ 0.317, 1, 0.096 },
			{ 0.333, 1, 0.016 },
			{ 0.783, 1, 0.031 },
			{ 0.967, 1, 0.112 },
			{ 1.133, 1, 0.022 },
		},
	},
	["rbxassetid://90342447211139"] = { -- BoardingAxeWalk
		Offset = CFrame.new(0, 0, 0.839, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.6, 1 } },
	},
	["rbxassetid://93444331002023"] = { -- BoardingPikeAir
		Offset = CFrame.new(0, -0.158, -1.5, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://102795921868967"] = { -- BoardingPikeCharge_v6
		Offset = CFrame.new(0, -0.158, -1.5, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1 },
			{ 0.95, 1 },
			{ 0.967, 1, 0.081 },
			{ 1, 1, 0.39 },
			{ 1.033, 1, 0.473 },
			{ 1.25, 1, 0.441 },
			{ 1.317, 1, 0.283 },
			{ 1.383, 1 },
			{ 1.85, 1 },
		},
	},
	["rbxassetid://100619417179111"] = { -- BoardingPikeIdle
		Offset = CFrame.new(0, -0.158, -1.5, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://116676353753851"] = { -- BoardingPikeSprint
		Offset = CFrame.new(0, -0.158, -1.5, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.467, 1 } },
	},
	["rbxassetid://79611109647040"] = { -- BoardingPikeThrust_v6
		Offset = CFrame.new(0, -0.158, -1.5, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1 },
			{ 0.417, 1 },
			{ 0.45, 1, 0.45 },
			{ 0.667, 1, 0.462 },
			{ 0.7, 1, 0.424 },
			{ 0.767, 1, 0.046 },
			{ 0.8, 1 },
			{ 1.15, 1 },
		},
	},
	["rbxassetid://119082088586885"] = { -- BoardingPikeWalk
		Offset = CFrame.new(0, -0.158, -1.5, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.6, 1 } },
	},
	["rbxassetid://115180518864222"] = { -- CaptainsGreatswordAir
		Offset = CFrame.new(0, -0.158, 1.017, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
		Hold = CFrame.new(-0.015, 0.267, -1.149, 0.497, 0.468, -0.731, 0.259, -0.884, -0.389, -0.828, 0.004, -0.560),
	},
	["rbxassetid://92497333497217"] = { -- CaptainsGreatswordIdle
		Offset = CFrame.new(0, -0.158, 1.017, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
		Hold = CFrame.new(-0.015, 0.267, -1.149, 0.497, 0.468, -0.731, 0.259, -0.884, -0.389, -0.828, 0.004, -0.560),
	},
	["rbxassetid://118001432381572"] = { -- CaptainsGreatswordLeap_v9
		Offset = CFrame.new(0, -0.158, 0.852, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.21 },
			{ 0.333, 1 },
			{ 0.55, 1, 0.127 },
			{ 0.783, 1, -0.051 },
			{ 0.817, 1, -0.028 },
			{ 0.833, 1, 0.036 },
			{ 0.85, 1, -0.051 },
			{ 1.7, 1, -0.051 },
			{ 1.8, 1, 0.191 },
			{ 1.85, 1, 0.22 },
			{ 1.883, 1, 0.048 },
			{ 2.033, 1, 0.21 },
		},
	},
	["rbxassetid://71225920760520"] = { -- CaptainsGreatswordSlash2_v8
		Offset = CFrame.new(0, -0.158, 0.805, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1, -0.005 }, { 0.983, 1, 0.019 }, { 1.217, 1, 0.221 }, { 1.3, 1, 0.256 } },
	},
	["rbxassetid://114798531637149"] = { -- CaptainsGreatswordSlash3_v9
		Offset = CFrame.new(0, -0.158, 0.8, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.006 },
			{ 0.3, 1, 0.032 },
			{ 0.55, 1, 0.124 },
			{ 0.783, 1 },
			{ 1.433, 1, 0.024 },
			{ 1.55, 1, 0.008 },
			{ 1.667, 1, 0.219 },
			{ 1.683, 1, 0.225 },
			{ 1.717, 1, 0.1 },
			{ 1.85, 1, 0.261 },
		},
	},
	["rbxassetid://125717226761093"] = { -- CaptainsGreatswordSlash_v8
		Offset = CFrame.new(0, -0.158, 0.825, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, 0.236 },
			{ 0.167, 1, 0.154 },
			{ 0.317, 1, -0.02 },
			{ 0.65, 1 },
			{ 0.7, 1, 0.027 },
			{ 0.783, 1, -0.025 },
			{ 1.1, 1 },
			{ 1.5, 1, 0.235 },
			{ 1.533, 1, 0.236 },
		},
	},
	["rbxassetid://98985572870435"] = { -- CaptainsGreatswordSprint
		Offset = CFrame.new(0, -0.158, 0.99, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.467, 1 } },
		Hold = CFrame.new(-0.021, 0.280, -1.184, 0.497, 0.468, -0.731, 0.271, -0.884, -0.382, -0.824, -0.008, -0.566),
	},
	["rbxassetid://74760599813300"] = { -- CaptainsGreatswordSweep_v9
		Offset = CFrame.new(0, -0.158, 0.889, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = {
			{ 0, 1, -0.089 },
			{ 0.117, 1, -0.045 },
			{ 0.217, 1, 0.093 },
			{ 0.3, 1, 0.072 },
			{ 0.333, 1, -0.065 },
			{ 0.5, 1, -0.007 },
			{ 0.55, 1, 0.222 },
			{ 0.6, 1, 0.264 },
			{ 0.65, 1, -0.011 },
			{ 0.75, 1, 0.089 },
			{ 1.233, 1, -0.067 },
			{ 1.367, 1 },
			{ 1.5, 1, 0.172 },
		},
	},
	["rbxassetid://121837275299772"] = { -- CaptainsGreatswordWalk
		Offset = CFrame.new(0, -0.158, 1.007, 1, 0, 0, 0, 1, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.6, 1 } },
		Hold = CFrame.new(-0.018, 0.277, -1.160, 0.497, 0.468, -0.731, 0.271, -0.884, -0.381, -0.824, -0.008, -0.566),
	},
}

return tracks
