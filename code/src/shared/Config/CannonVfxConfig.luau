--!strict
-- Tampilan VFX meriam & peluru per set (vault References/Ref_Cannon_VFX, Architecture/Combat_Feel_Rules 3 & 4.9).
-- Gaya semi-realistis terkendali: peluru tetap bola (r = BallConfig.Radius), letusan mesiu + asap + percikan + lampu L3.
-- Hanya tampilan: tidak mengubah radius kena, kecepatan, atau damage.

export type MuzzleLight = {
	Level: number,
	Color: Color3,
	Duration: number, -- dtk (<= 0.2 untuk kilat moncong singkat)
	ForwardOffset: number, -- studs di depan moncong agar dek & meriam ikut terang
}

export type MuzzleFlash = {
	Color: ColorSequence,
	Count: number,
	SizeStart: number,
	SizeEnd: number,
	SpeedMin: number,
	SpeedMax: number,
	LifeMin: number,
	LifeMax: number,
	Spread: number, -- derajat
	LightEmission: number,
}

export type MuzzleSmoke = {
	Color: ColorSequence,
	Count: number,
	SizeStart: number,
	SizeEnd: number,
	SpeedMin: number,
	SpeedMax: number,
	LifeMin: number,
	LifeMax: number,
	Spread: number,
	Drag: number,
	TransparencyStart: number,
}

export type MuzzleSparks = {
	Color: ColorSequence,
	Count: number,
	SizeStart: number,
	SizeEnd: number,
	SpeedMin: number,
	SpeedMax: number,
	LifeMin: number,
	LifeMax: number,
	Spread: number,
	Squash: number,
	Gravity: number,
	LightEmission: number,
}

export type PressureRing = {
	Texture: string,
	Color: ColorSequence,
	SizeStart: number,
	SizeEnd: number,
	Speed: number,
	Life: number,
	TransparencyStart: number,
	LightEmission: number,
}

export type BallVisual = {
	Model: string?, -- nama di ReplicatedStorage.Assets.Cannonballs.<Model>; nil = bola Part standar
	FallbackColor: Color3,
	FallbackMaterial: Enum.Material,
	SpinSpeed: number, -- rad/dtk putaran bola selama terbang
}

export type TrailVisual = {
	Color: ColorSequence,
	Transparency: NumberSequence,
	WidthScale: NumberSequence,
	Lifetime: number,
	AttachmentRatio: number, -- fraksi BallConfig.Radius untuk jarak attachment kiri/kanan
	LightEmission: number,
	LightInfluence: number,
}

export type FlightSmoke = {
	Color: ColorSequence,
	Rate: number,
	SizeStart: number,
	SizeEnd: number,
	SpeedMin: number,
	SpeedMax: number,
	LifeMin: number,
	LifeMax: number,
	TransparencyStart: number,
	Drag: number,
}

export type FlightSparks = {
	Color: ColorSequence,
	Rate: number,
	SizeStart: number,
	SizeEnd: number,
	SpeedMin: number,
	SpeedMax: number,
	LifeMin: number,
	LifeMax: number,
	Squash: number,
	Gravity: number,
	LightEmission: number,
}

export type Profile = {
	Muzzle: {
		Light: MuzzleLight,
		Flash: MuzzleFlash,
		Smoke: MuzzleSmoke,
		Sparks: MuzzleSparks,
		Ring: PressureRing?,
	},
	Ball: BallVisual,
	Trail: TrailVisual,
	FlightSmoke: FlightSmoke,
	FlightSparks: FlightSparks?,
}

export type ImpactSurface = {
	Colors: ColorSequence,
	Count: number,
	Speed: number,
	Size: number,
	LightColor: Color3?,
}

local RING_TEXTURE = "rbxassetid://115981018691361" -- cincin tipis (sama dengan VfxConfig.Shockwave.Ring)

local DEFAULT_TRAIL_WIDTH = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.6, 0.55),
	NumberSequenceKeypoint.new(1, 0.12),
})

local Default: Profile = {
	Muzzle = {
		Light = {
			Level = 3,
			Color = Color3.fromRGB(255, 192, 112),
			Duration = 0.16,
			ForwardOffset = 1.4,
		},
		Flash = {
			Color = ColorSequence.new(Color3.fromRGB(255, 234, 175), Color3.fromRGB(224, 126, 48)),
			Count = 6,
			SizeStart = 1.6,
			SizeEnd = 2.6,
			SpeedMin = 10,
			SpeedMax = 20,
			LifeMin = 0.08,
			LifeMax = 0.15,
			Spread = 22,
			LightEmission = 0.45,
		},
		Smoke = {
			Color = ColorSequence.new(Color3.fromRGB(195, 192, 186), Color3.fromRGB(98, 98, 102)),
			Count = 10,
			SizeStart = 1.8,
			SizeEnd = 5.2,
			SpeedMin = 5,
			SpeedMax = 12,
			LifeMin = 0.75,
			LifeMax = 1.3,
			Spread = 34,
			Drag = 2.5,
			TransparencyStart = 0.32,
		},
		Sparks = {
			Color = ColorSequence.new(Color3.fromRGB(255, 212, 130), Color3.fromRGB(196, 98, 36)),
			Count = 8,
			SizeStart = 0.18,
			SizeEnd = 0.04,
			SpeedMin = 20,
			SpeedMax = 42,
			LifeMin = 0.16,
			LifeMax = 0.32,
			Spread = 26,
			Squash = 1.1,
			Gravity = -32,
			LightEmission = 0.35,
		},
		Ring = nil,
	},
	Ball = {
		Model = nil,
		FallbackColor = Color3.fromRGB(30, 30, 34),
		FallbackMaterial = Enum.Material.Metal,
		SpinSpeed = 6.5,
	},
	Trail = {
		Color = ColorSequence.new(Color3.fromRGB(212, 212, 216), Color3.fromRGB(130, 130, 136)),
		Transparency = NumberSequence.new(0.55, 1),
		WidthScale = DEFAULT_TRAIL_WIDTH,
		Lifetime = 0.3,
		AttachmentRatio = 0.48,
		LightEmission = 0,
		LightInfluence = 1,
	},
	FlightSmoke = {
		Color = ColorSequence.new(Color3.fromRGB(190, 190, 194), Color3.fromRGB(115, 115, 120)),
		Rate = 14,
		SizeStart = 0.9,
		SizeEnd = 2.1,
		SpeedMin = 0.8,
		SpeedMax = 2.2,
		LifeMin = 0.32,
		LifeMax = 0.52,
		TransparencyStart = 0.48,
		Drag = 1.8,
	},
	FlightSparks = nil,
}

-- Bridging I (Ironbound): letusan mesiu gelap + asap kelabu tebal + percikan bara pendek.
local IronboundCannon: Profile = {
	Muzzle = {
		Light = {
			Level = 3,
			Color = Color3.fromRGB(255, 174, 96),
			Duration = 0.18,
			ForwardOffset = 1.4,
		},
		Flash = {
			Color = ColorSequence.new(Color3.fromRGB(255, 224, 152), Color3.fromRGB(214, 108, 38)),
			Count = 7,
			SizeStart = 1.7,
			SizeEnd = 2.9,
			SpeedMin = 12,
			SpeedMax = 24,
			LifeMin = 0.09,
			LifeMax = 0.17,
			Spread = 24,
			LightEmission = 0.45,
		},
		Smoke = {
			Color = ColorSequence.new(Color3.fromRGB(142, 138, 134), Color3.fromRGB(68, 68, 72)),
			Count = 14,
			SizeStart = 2.1,
			SizeEnd = 5.8,
			SpeedMin = 5,
			SpeedMax = 13,
			LifeMin = 0.85,
			LifeMax = 1.45,
			Spread = 38,
			Drag = 2.4,
			TransparencyStart = 0.24,
		},
		Sparks = {
			Color = ColorSequence.new(Color3.fromRGB(255, 186, 94), Color3.fromRGB(178, 72, 24)),
			Count = 12,
			SizeStart = 0.2,
			SizeEnd = 0.05,
			SpeedMin = 22,
			SpeedMax = 48,
			LifeMin = 0.2,
			LifeMax = 0.38,
			Spread = 28,
			Squash = 1.15,
			Gravity = -34,
			LightEmission = 0.35,
		},
		Ring = nil,
	},
	Ball = {
		Model = "IronboundCannon",
		FallbackColor = Color3.fromRGB(36, 38, 42),
		FallbackMaterial = Enum.Material.Metal,
		SpinSpeed = 7,
	},
	Trail = {
		Color = ColorSequence.new(Color3.fromRGB(162, 156, 150), Color3.fromRGB(92, 90, 92)),
		Transparency = NumberSequence.new(0.48, 1),
		WidthScale = DEFAULT_TRAIL_WIDTH,
		Lifetime = 0.34,
		AttachmentRatio = 0.5,
		LightEmission = 0,
		LightInfluence = 1,
	},
	FlightSmoke = {
		Color = ColorSequence.new(Color3.fromRGB(154, 148, 142), Color3.fromRGB(82, 82, 86)),
		Rate = 18,
		SizeStart = 1.05,
		SizeEnd = 2.4,
		SpeedMin = 0.8,
		SpeedMax = 2.4,
		LifeMin = 0.36,
		LifeMax = 0.6,
		TransparencyStart = 0.4,
		Drag = 1.8,
	},
	FlightSparks = {
		Color = ColorSequence.new(Color3.fromRGB(255, 178, 86), Color3.fromRGB(176, 68, 24)),
		Rate = 10,
		SizeStart = 0.18,
		SizeEnd = 0.04,
		SpeedMin = 1.5,
		SpeedMax = 5,
		LifeMin = 0.18,
		LifeMax = 0.32,
		Squash = 0.9,
		Gravity = -16,
		LightEmission = 0.35,
	},
}

-- Bridging II (Naval Brass): kilat mesiu lebih rapi + cincin tekanan tipis + asap sedang & percikan hangat teratur.
local NavalBrassCannon: Profile = {
	Muzzle = {
		Light = {
			Level = 3,
			Color = Color3.fromRGB(255, 206, 128),
			Duration = 0.18,
			ForwardOffset = 1.5,
		},
		Flash = {
			Color = ColorSequence.new(Color3.fromRGB(255, 238, 184), Color3.fromRGB(232, 146, 56)),
			Count = 8,
			SizeStart = 1.6,
			SizeEnd = 2.8,
			SpeedMin = 14,
			SpeedMax = 28,
			LifeMin = 0.08,
			LifeMax = 0.16,
			Spread = 18,
			LightEmission = 0.48,
		},
		Smoke = {
			Color = ColorSequence.new(Color3.fromRGB(204, 198, 188), Color3.fromRGB(112, 112, 116)),
			Count = 11,
			SizeStart = 1.8,
			SizeEnd = 5.0,
			SpeedMin = 6,
			SpeedMax = 14,
			LifeMin = 0.72,
			LifeMax = 1.25,
			Spread = 30,
			Drag = 2.8,
			TransparencyStart = 0.3,
		},
		Sparks = {
			Color = ColorSequence.new(Color3.fromRGB(255, 222, 140), Color3.fromRGB(220, 122, 42)),
			Count = 14,
			SizeStart = 0.18,
			SizeEnd = 0.04,
			SpeedMin = 26,
			SpeedMax = 54,
			LifeMin = 0.18,
			LifeMax = 0.34,
			Spread = 22,
			Squash = 1.4,
			Gravity = -28,
			LightEmission = 0.4,
		},
		Ring = {
			Texture = RING_TEXTURE,
			Color = ColorSequence.new(Color3.fromRGB(240, 234, 222), Color3.fromRGB(186, 182, 176)),
			SizeStart = 1.4,
			SizeEnd = 4.2,
			Speed = 12,
			Life = 0.18,
			TransparencyStart = 0.5,
			LightEmission = 0.15,
		},
	},
	Ball = {
		Model = "NavalBrassCannon",
		FallbackColor = Color3.fromRGB(40, 44, 50),
		FallbackMaterial = Enum.Material.Metal,
		SpinSpeed = 7.5,
	},
	Trail = {
		Color = ColorSequence.new(Color3.fromRGB(214, 208, 198), Color3.fromRGB(132, 130, 132)),
		Transparency = NumberSequence.new(0.46, 1),
		WidthScale = DEFAULT_TRAIL_WIDTH,
		Lifetime = 0.34,
		AttachmentRatio = 0.48,
		LightEmission = 0.05,
		LightInfluence = 1,
	},
	FlightSmoke = {
		Color = ColorSequence.new(Color3.fromRGB(206, 202, 196), Color3.fromRGB(122, 122, 126)),
		Rate = 16,
		SizeStart = 0.9,
		SizeEnd = 2.1,
		SpeedMin = 0.8,
		SpeedMax = 2.0,
		LifeMin = 0.32,
		LifeMax = 0.52,
		TransparencyStart = 0.44,
		Drag = 2.0,
	},
	FlightSparks = {
		Color = ColorSequence.new(Color3.fromRGB(255, 214, 124), Color3.fromRGB(216, 118, 42)),
		Rate = 12,
		SizeStart = 0.17,
		SizeEnd = 0.04,
		SpeedMin = 1.5,
		SpeedMax = 4.5,
		LifeMin = 0.16,
		LifeMax = 0.28,
		Squash = 1.25,
		Gravity = -14,
		LightEmission = 0.38,
	},
}

-- Bridging III (Gilded): kilat mesiu hangat-emas tajam + asap rapi berlapis + percikan garis emas halus.
local GildedCannon: Profile = {
	Muzzle = {
		Light = {
			Level = 3,
			Color = Color3.fromRGB(255, 224, 146),
			Duration = 0.2,
			ForwardOffset = 1.5,
		},
		Flash = {
			Color = ColorSequence.new(Color3.fromRGB(255, 246, 204), Color3.fromRGB(238, 178, 72)),
			Count = 9,
			SizeStart = 1.7,
			SizeEnd = 3.0,
			SpeedMin = 16,
			SpeedMax = 32,
			LifeMin = 0.09,
			LifeMax = 0.18,
			Spread = 16,
			LightEmission = 0.52,
		},
		Smoke = {
			Color = ColorSequence.new(Color3.fromRGB(218, 210, 194), Color3.fromRGB(118, 116, 118)),
			Count = 12,
			SizeStart = 1.7,
			SizeEnd = 4.8,
			SpeedMin = 6,
			SpeedMax = 15,
			LifeMin = 0.7,
			LifeMax = 1.2,
			Spread = 28,
			Drag = 3.0,
			TransparencyStart = 0.3,
		},
		Sparks = {
			Color = ColorSequence.new(Color3.fromRGB(255, 238, 172), Color3.fromRGB(218, 152, 52)),
			Count = 16,
			SizeStart = 0.18,
			SizeEnd = 0.04,
			SpeedMin = 28,
			SpeedMax = 58,
			LifeMin = 0.18,
			LifeMax = 0.36,
			Spread = 20,
			Squash = 1.65,
			Gravity = -24,
			LightEmission = 0.45,
		},
		Ring = {
			Texture = RING_TEXTURE,
			Color = ColorSequence.new(Color3.fromRGB(255, 238, 188), Color3.fromRGB(214, 186, 128)),
			SizeStart = 1.5,
			SizeEnd = 4.6,
			Speed = 14,
			Life = 0.2,
			TransparencyStart = 0.44,
			LightEmission = 0.22,
		},
	},
	Ball = {
		Model = "GildedCannon",
		FallbackColor = Color3.fromRGB(34, 38, 46),
		FallbackMaterial = Enum.Material.Metal,
		SpinSpeed = 8,
	},
	Trail = {
		Color = ColorSequence.new(Color3.fromRGB(238, 224, 186), Color3.fromRGB(142, 136, 128)),
		Transparency = NumberSequence.new(0.44, 1),
		WidthScale = DEFAULT_TRAIL_WIDTH,
		Lifetime = 0.36,
		AttachmentRatio = 0.48,
		LightEmission = 0.15,
		LightInfluence = 0.85,
	},
	FlightSmoke = {
		Color = ColorSequence.new(Color3.fromRGB(216, 210, 200), Color3.fromRGB(124, 124, 128)),
		Rate = 16,
		SizeStart = 0.85,
		SizeEnd = 2.0,
		SpeedMin = 0.8,
		SpeedMax = 2.0,
		LifeMin = 0.3,
		LifeMax = 0.5,
		TransparencyStart = 0.46,
		Drag = 2.1,
	},
	FlightSparks = {
		Color = ColorSequence.new(Color3.fromRGB(255, 234, 158), Color3.fromRGB(216, 152, 54)),
		Rate = 15,
		SizeStart = 0.16,
		SizeEnd = 0.04,
		SpeedMin = 1.8,
		SpeedMax = 5.0,
		LifeMin = 0.18,
		LifeMax = 0.32,
		Squash = 1.6,
		Gravity = -12,
		LightEmission = 0.42,
	},
}

return {
	GraceTime = 0.75, -- dtk setelah MaxFlightTime sebelum bola dibuang bila event hit hilang
	MuzzleCleanupPad = 0.35, -- dtk tambahan setelah partikel moncong terlama selesai

	Impact = {
		LifeMin = 0.5,
		LifeMax = 0.9,
		SpeedMinScale = 0.6,
		Spread = 60,
		Gravity = -50,
		SizeEndScale = 0.3,
		LightEmission = 0.2,
		LightLevel = 3,
		LightDuration = 0.22,
		CleanupTime = 1.5,
		Surfaces = {
			Water = {
				Colors = ColorSequence.new(Color3.fromRGB(235, 248, 255), Color3.fromRGB(150, 205, 235)),
				Count = 18,
				Speed = 38,
				Size = 3,
				LightColor = nil,
			},
			Ground = {
				Colors = ColorSequence.new(Color3.fromRGB(190, 160, 120), Color3.fromRGB(120, 100, 75)),
				Count = 24,
				Speed = 45,
				Size = 1.6,
				LightColor = nil,
			},
			Ship = {
				Colors = ColorSequence.new(Color3.fromRGB(255, 190, 90), Color3.fromRGB(140, 95, 55)),
				Count = 24,
				Speed = 45,
				Size = 1.6,
				LightColor = Color3.fromRGB(255, 184, 96),
			},
			Enemy = {
				Colors = ColorSequence.new(Color3.fromRGB(255, 190, 90), Color3.fromRGB(140, 95, 55)),
				Count = 24,
				Speed = 45,
				Size = 1.6,
				LightColor = Color3.fromRGB(255, 184, 96),
			},
		} :: { [string]: ImpactSurface },
	},

	Default = Default,

	-- Kunci = CannonId di ShipPartsConfig.Sets.<Set>.Parts.Cannon.
	Sets = {
		IronboundCannon = IronboundCannon,
		NavalBrassCannon = NavalBrassCannon,
		GildedCannon = GildedCannon,
	} :: { [string]: Profile },
}
