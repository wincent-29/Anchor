--!strict
-- DIBUAT OTOMATIS oleh assets/animations/source/grip_tracks.py. Jangan diedit dengan tangan.
-- Tangan kiri di gagang, per klip animasi: Offset = letaknya terhadap tangan kanan, Keys = { detik klip, bobot 0..1 }.

export type Track = { Offset: CFrame, Keys: { { number } } }

local tracks: { [string]: Track } = {
	["rbxassetid://71813410524767"] = { -- BlunderbussAim
		Offset = CFrame.new(-0.128, -0.049, -1.946, -0.428, -0.903, -0.035, 0.904, -0.427, -0.021, 0.004, -0.04, 0.999),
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
	["rbxassetid://139110097163660"] = { -- BlunderbussPowderKick_v6
		Offset = CFrame.new(-0.128, -0.049, -1.869, -0.525, -0.85, -0.038, 0.851, -0.525, -0.026, 0.002, -0.046, 0.999),
		Keys = { { 0, 1 }, { 1.35, 1 } },
	},
	["rbxassetid://75835091595707"] = { -- BlunderbussShoot_v6
		Offset = CFrame.new(-0.128, -0.049, -1.946, -0.428, -0.903, -0.035, 0.904, -0.427, -0.021, 0.004, -0.04, 0.999),
		Keys = {
			{ 0, 1 },
			{ 0.45, 1 },
			{ 0.467, 0.741 },
			{ 0.483, 0.259 },
			{ 0.5, 0 },
			{ 1.083, 0 },
			{ 1.1, 0.156 },
			{ 1.133, 0.844 },
			{ 1.15, 1 },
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
	["rbxassetid://113646684122049"] = { -- BoardingPikeCharge_v6
		Offset = CFrame.new(-0.157, -0.087, -1.728, 0.393, -0.919, -0, 0.919, 0.393, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.85, 1 } },
	},
	["rbxassetid://77724032332806"] = { -- BoardingPikeIdle
		Offset = CFrame.new(-0.156, -0.088, -1.813, 0.393, -0.919, -0, 0.919, 0.393, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 3.2, 1 } },
	},
	["rbxassetid://82688402934344"] = { -- BoardingPikeThrust_v6
		Offset = CFrame.new(-0.157, -0.087, -1.813, 0.393, -0.919, -0, 0.919, 0.393, -0, 0, -0, 1),
		Keys = { { 0, 1 }, { 1.15, 1 } },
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
	["rbxassetid://107870331921633"] = { -- CaptainsGreatswordLeap_v6
		Offset = CFrame.new(-0.098, -0.034, 0.998, 0.785, -0.619, -0, 0.619, 0.785, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.95, 1 } },
	},
	["rbxassetid://130547002471441"] = { -- CaptainsGreatswordSlash2_v6
		Offset = CFrame.new(-0.098, -0.033, 0.817, 0.785, -0.619, -0, 0.619, 0.785, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.3, 1 } },
	},
	["rbxassetid://112454862579234"] = { -- CaptainsGreatswordSlash3_v6
		Offset = CFrame.new(-0.098, -0.034, 0.954, 0.785, -0.619, 0, 0.619, 0.785, -0, -0, 0, 1),
		Keys = { { 0, 1 }, { 1.65, 1 } },
	},
	["rbxassetid://77682894761660"] = { -- CaptainsGreatswordSlash_v6
		Offset = CFrame.new(-0.098, -0.034, 0.809, 0.785, -0.619, -0, 0.619, 0.785, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.4, 1 } },
	},
	["rbxassetid://136645332289873"] = { -- CaptainsGreatswordSweep_v6
		Offset = CFrame.new(-0.098, -0.034, 0.886, 0.785, -0.619, -0, 0.619, 0.785, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 1.35, 1 } },
	},
	["rbxassetid://118888381980237"] = { -- CaptainsGreatswordWalk
		Offset = CFrame.new(-0.098, -0.034, 0.952, 0.785, -0.619, -0, 0.619, 0.785, -0, 0, 0, 1),
		Keys = { { 0, 1 }, { 0.617, 1 } },
	},
}

return tracks
