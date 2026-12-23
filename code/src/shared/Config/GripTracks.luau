--!strict
-- DIBUAT OTOMATIS oleh assets/animations/source/grip_tracks.py. Jangan diedit dengan tangan.
-- Tangan kiri di gagang, per klip animasi: Offset = letaknya terhadap tangan kanan, Keys = { detik klip, bobot 0..1 }.

export type Track = { Offset: CFrame, Keys: { { number } } }

local tracks: { [string]: Track } = {
	["rbxassetid://102165389594524"] = { -- BlunderbussAim
		Offset = CFrame.new(-0.14, -0.23, -1.999, -0.533, -0.843, -0.069, 0.846, -0.53, -0.055, 0.01, -0.088, 0.996),
		Keys = { { 0, 1 } },
	},
	["rbxassetid://91357210896470"] = { -- BlunderbussAir
		Offset = CFrame.new(-0.148, -0.103, -2.301, 0.351, -0.936, 0, 0.936, 0.351, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://91830471344160"] = { -- BlunderbussIdle
		Offset = CFrame.new(-0.148, -0.103, -2.301, 0.351, -0.936, 0, 0.936, 0.351, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://80482468259421"] = { -- BlunderbussPowderKick
		Offset = CFrame.new(-0.137, -0.236, -1.726, -0.493, -0.868, -0.053, 0.87, -0.492, -0.046, 0.014, -0.068, 0.998),
		Keys = { { 0, 1 }, { 1.35, 1 } },
	},
	["rbxassetid://116262959592596"] = { -- BlunderbussShoot
		Offset = CFrame.new(-0.14, -0.23, -1.999, -0.533, -0.843, -0.069, 0.846, -0.53, -0.055, 0.01, -0.088, 0.996),
		Keys = {
			{ 0, 1 },
			{ 0.333, 1 },
			{ 0.4, 0.111 },
			{ 0.417, 0 },
			{ 1.333, 0 },
			{ 1.35, 0.111 },
			{ 1.417, 1 },
			{ 1.5, 1 },
		},
	},
	["rbxassetid://134903522138573"] = { -- BlunderbussWalk
		Offset = CFrame.new(-0.148, -0.103, -2.301, 0.351, -0.936, 0, 0.936, 0.351, 0, -0, 0, 1),
		Keys = { { 0, 1 }, { 0.617, 1 } },
	},
	["rbxassetid://119547998102546"] = { -- BoardingAxeAir
		Offset = CFrame.new(-0, 0, 1.003, 0.311, -0.951, 0, 0.951, 0.311, 0, -0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://90558415678083"] = { -- BoardingAxeCleaveDown_v6
		Offset = CFrame.new(0, -0, 1.004, 0.311, -0.95, -0, 0.95, 0.311, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.75, 1 } },
	},
	["rbxassetid://107204988776154"] = { -- BoardingAxeIdle
		Offset = CFrame.new(-0, 0, 1.003, 0.311, -0.951, 0, 0.951, 0.311, 0, -0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://119562343035539"] = { -- BoardingAxeSwing1_v7
		Offset = CFrame.new(-0, -0, 1.003, 0.311, -0.95, -0, 0.95, 0.311, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 1.3, 1 } },
	},
	["rbxassetid://138434150788156"] = { -- BoardingAxeSwing2_v7
		Offset = CFrame.new(-0, -0, 1.012, 0.311, -0.95, -0, 0.95, 0.311, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 1.15, 1 } },
	},
	["rbxassetid://118189660504043"] = { -- BoardingAxeSwing3_v7
		Offset = CFrame.new(0, -0, 1.056, 0.311, -0.951, 0, 0.951, 0.311, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.6, 1 } },
	},
	["rbxassetid://114084205315668"] = { -- BoardingAxeWalk
		Offset = CFrame.new(-0, -0, 1.003, 0.311, -0.951, 0, 0.951, 0.311, 0, -0, 0, 1),
		Keys = { { 0, 1 }, { 0.617, 1 } },
	},
	["rbxassetid://132781489517212"] = { -- BoardingPikeAir
		Offset = CFrame.new(-0.156, -0.088, -1.813, 0.393, -0.919, -0, 0.919, 0.393, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://73802239795203"] = { -- BoardingPikeCharge
		Offset = CFrame.new(-0.154, -0.192, -2.178, -0.066, -0.984, 0.167, 0.334, -0.18, -0.925, 0.94, -0.006, 0.34),
		Keys = { { 0, 1 }, { 1.85, 1 } },
	},
	["rbxassetid://77724032332806"] = { -- BoardingPikeIdle
		Offset = CFrame.new(-0.156, -0.088, -1.813, 0.393, -0.919, -0, 0.919, 0.393, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://104175407560705"] = { -- BoardingPikeThrust
		Offset = CFrame.new(-0.158, -0.147, -2.167, 0.084, -0.996, -0.001, 0.996, 0.084, -0.001, 0.001, -0.001, 1),
		Keys = {
			{ 0, 1 },
			{ 0.233, 0.941 },
			{ 0.283, 0.566 },
			{ 0.333, 0.125 },
			{ 0.383, 0.002 },
			{ 0.933, 0.024 },
			{ 1, 0.284 },
			{ 1.117, 0.931 },
			{ 1.15, 1 },
		},
	},
	["rbxassetid://113785470408335"] = { -- BoardingPikeWalk
		Offset = CFrame.new(-0.156, -0.088, -1.813, 0.393, -0.919, -0, 0.919, 0.393, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 0.617, 1 } },
	},
	["rbxassetid://129539122245403"] = { -- CaptainsGreatswordAir
		Offset = CFrame.new(-0.098, -0.034, 0.952, 0.785, -0.619, 0, 0.619, 0.785, -0, -0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://86992317292744"] = { -- CaptainsGreatswordIdle
		Offset = CFrame.new(-0.098, -0.034, 0.952, 0.785, -0.619, 0, 0.619, 0.785, -0, -0, 0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://137472151705904"] = { -- CaptainsGreatswordLeap
		Offset = CFrame.new(0.15, -0.088, 0.954, 0.62, 0.785, 0, -0.785, 0.62, -0, -0, -0, 1),
		Keys = { { 0, 1 }, { 2.05, 1 } },
	},
	["rbxassetid://96987292716279"] = { -- CaptainsGreatswordSlash
		Offset = CFrame.new(-0.115, -0.042, 0.956, 0.731, -0.682, 0, 0.682, 0.731, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.65, 1 } },
	},
	["rbxassetid://77967444297682"] = { -- CaptainsGreatswordSlash2
		Offset = CFrame.new(-0.074, -0.296, 0.952, -0.831, -0.556, -0, 0.556, -0.831, 0, -0, -0, 1),
		Keys = { { 0, 1 }, { 1.5, 1 } },
	},
	["rbxassetid://92656785067388"] = { -- CaptainsGreatswordSlash3
		Offset = CFrame.new(0.155, -0.132, 0.953, 0.282, 0.959, 0, -0.959, 0.282, -0, -0, -0, 1),
		Keys = { { 0, 1 }, { 1.8, 1 } },
	},
	["rbxassetid://88892538979439"] = { -- CaptainsGreatswordSweep
		Offset = CFrame.new(-0.142, -0.222, 0.952, -0.317, -0.948, 0, 0.948, -0.317, 0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.55, 1 } },
	},
	["rbxassetid://118888381980237"] = { -- CaptainsGreatswordWalk
		Offset = CFrame.new(-0.098, -0.034, 0.952, 0.785, -0.619, -0, 0.619, 0.785, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.617, 1 } },
	},
}

return tracks
