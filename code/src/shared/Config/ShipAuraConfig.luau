--!strict
-- Aura komponen kapal yang menyala (set Tingkat III ke atas): warna Neon & denyutnya, partikel, lampu, dan kilat saat meriam
-- menembak. Bagian menyala = MeshPart ber-Tag "ShipGlow" (assets/generators/ShipSet, ShipLivery, LowerDeckSets) dengan
-- Attribute Aura, Slot, & Center. Digambar Client/Controllers/ShipAuraController; tampilan saja, tanpa buff.

export type Emitter = {
	At: { Vector3 }?, -- titik relatif titik asal komponen (-Z = haluan / arah laras); nil = tersebar di seluruh bagian menyala
	Direction: Vector3?, -- arah semburan (bawaan: ke atas)
	Puff: { Every: number, Count: number }?, -- sekali sembur tiap Every dtk; nil = terus-menerus (Props.Rate)
	Props: { [string]: any }, -- properti ParticleEmitter
}
export type Light = { At: Vector3, Range: number, Brightness: number }
export type Aura = {
	Color: Color3,
	Dim: Color3, -- warna saat denyut terendah
	Hot: Color3, -- warna sesaat setelah meriam menembak
	Pulse: { Period: number, Noise: number }, -- Period dtk per denyut; Noise 0 = napas teratur, 1 = kelip acak seperti api
	LightColor: Color3,
	Emitters: { [string]: { Emitter } }, -- kunci = Slot
	Lights: { [string]: { Light } },
}

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"

local function embers(rate: number, props: { [string]: any }?): { [string]: any }
	local result: { [string]: any } = {
		Texture = SPARK,
		Color = ColorSequence.new(Color3.fromRGB(255, 184, 84), Color3.fromRGB(200, 44, 10)),
		Rate = rate,
		Lifetime = NumberRange.new(1.2, 2.6),
		Speed = NumberRange.new(0.8, 2.6),
		SpreadAngle = Vector2.new(50, 50),
		Acceleration = Vector3.new(0, 1.6, 0),
		Size = NumberSequence.new(0.5, 0.08),
		Transparency = NumberSequence.new(0, 1),
		LightEmission = 0.7,
		LightInfluence = 0,
	}
	for key, value in props or {} do
		result[key] = value
	end
	return result
end

local function motes(rate: number, props: { [string]: any }?): { [string]: any }
	local result = embers(rate, {
		Color = ColorSequence.new(Color3.fromRGB(255, 232, 160), Color3.fromRGB(238, 164, 62)),
		Lifetime = NumberRange.new(2, 3.6),
		Speed = NumberRange.new(0.3, 1.2),
		SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, 0.5, 0),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.3, 0.48),
			NumberSequenceKeypoint.new(1, 0),
		}),
		Transparency = NumberSequence.new(0.05, 0.3),
	})
	for key, value in props or {} do
		result[key] = value
	end
	return result
end

-- Lidah api kecil yang menjilat ke atas.
local function flames(rate: number, size: number): { [string]: any }
	return {
		Texture = FIRE,
		Color = ColorSequence.new(Color3.fromRGB(255, 176, 70), Color3.fromRGB(206, 46, 12)),
		Rate = rate,
		Lifetime = NumberRange.new(0.35, 0.7),
		Speed = NumberRange.new(1.5, 3.4),
		SpreadAngle = Vector2.new(16, 16),
		Rotation = NumberRange.new(-25, 25),
		Size = NumberSequence.new(size, size * 0.15),
		Transparency = NumberSequence.new(0.35, 1),
		LightEmission = 0.7,
		LightInfluence = 0,
	}
end

local function halo(color: Color3, size: number): { [string]: any }
	return {
		Texture = SPARK,
		Color = ColorSequence.new(color),
		Rate = 3,
		Lifetime = NumberRange.new(1),
		Speed = NumberRange.new(0),
		Size = NumberSequence.new(size),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0.72),
			NumberSequenceKeypoint.new(1, 1),
		}),
		LockedToPart = true,
		LightEmission = 0.8,
		LightInfluence = 0,
	}
end

return {
	StepRate = 15, -- pembaruan warna & lampu per detik
	ParticleDistance = 260, -- studs dari kamera; lebih jauh = tanpa partikel
	LightDistance = 180, -- studs; lebih jauh = tanpa lampu
	TouchLightSlots = { Figurehead = true, Helm = true }, -- di layar sentuh hanya slot ini yang berlampu
	LightPulse = 0.3, -- lampu meredup paling banyak sebesar ini saat denyut terendah
	Livery = { Out = 2.5, Along = 0.28, Range = 15, Brightness = 0.45 }, -- 4 lampu di luar lambung; Along = bagian panjang pita
	Fire = { Cool = 1.4, MatchDistance = 8, Boost = 2.5, Embers = 14 }, -- Cool dtk sampai dingin lagi; Embers = partikel tambahan

	Auras = {
		Ember = {
			Color = Color3.fromRGB(255, 132, 38),
			Dim = Color3.fromRGB(216, 76, 16),
			Hot = Color3.fromRGB(255, 220, 140),
			Pulse = { Period = 3.2, Noise = 0.25 },
			LightColor = Color3.fromRGB(255, 170, 104),
			Emitters = {
				Sail = { { Props = embers(20, { Size = NumberSequence.new(0.8, 0.12) }) } },
				Figurehead = {
					{
						At = { Vector3.new(0, 2.2, -2.8), Vector3.new(0, 2.3, -2), Vector3.new(0, 2, -1.2) },
						Direction = Vector3.new(0, 1, 0.45),
						Props = flames(9, 1.3),
					},
					{ At = { Vector3.new(0, 2.4, -2) }, Direction = Vector3.new(0, 1, 0.5), Props = embers(9) },
					{ At = { Vector3.new(2.3, 3.2, -5.4), Vector3.new(-2.3, 3.2, -5.4) }, Props = flames(6, 0.6) },
					-- Dengus: asap jelaga + bara dari lubang hidung, seirama denyut.
					{
						At = { Vector3.new(0.3, 0.1, -5.4), Vector3.new(-0.3, 0.1, -5.4) },
						Direction = Vector3.new(0, -0.35, -1),
						Puff = { Every = 3.2, Count = 7 },
						Props = {
							Texture = SMOKE,
							Color = ColorSequence.new(Color3.fromRGB(92, 72, 62), Color3.fromRGB(44, 40, 38)),
							Lifetime = NumberRange.new(0.7, 1.2),
							Speed = NumberRange.new(3, 6),
							SpreadAngle = Vector2.new(12, 12),
							Drag = 2.5,
							Acceleration = Vector3.new(0, 2, 0),
							Rotation = NumberRange.new(0, 360),
							Size = NumberSequence.new(0.5, 2),
							Transparency = NumberSequence.new(0.35, 1),
							LightInfluence = 1,
						},
					},
					{
						At = { Vector3.new(0, 0.1, -5.4) },
						Direction = Vector3.new(0, -0.35, -1),
						Puff = { Every = 3.2, Count = 8 },
						Props = embers(0, { Lifetime = NumberRange.new(0.5, 1), Speed = NumberRange.new(4, 9) }),
					},
				},
				Helm = {
					{ At = { Vector3.new(0, 3.1, 1.1) }, Props = embers(4, { Size = NumberSequence.new(0.2, 0.04) }) },
					{ At = { Vector3.new(0, 3.1, 1.1) }, Props = halo(Color3.fromRGB(255, 120, 44), 3) },
				},
				Cannon = {
					{
						At = { Vector3.new(0, 2.9, -1.4) },
						Props = embers(4, { Size = NumberSequence.new(0.22, 0.05), SpreadAngle = Vector2.new(70, 70) }),
					},
				},
			},
			Lights = {
				Figurehead = { { At = Vector3.new(0, 2, -6), Range = 14, Brightness = 1 } },
				Helm = { { At = Vector3.new(0, 3.1, 1.8), Range = 11, Brightness = 1 } },
				Cannon = { { At = Vector3.new(0, 3.6, -2), Range = 9, Brightness = 0.8 } },
			},
		},
		Lantern = {
			Color = Color3.fromRGB(255, 166, 84),
			Dim = Color3.fromRGB(232, 128, 56),
			Hot = Color3.fromRGB(255, 232, 170),
			Pulse = { Period = 2.4, Noise = 1 },
			LightColor = Color3.fromRGB(255, 196, 112),
			Emitters = {
				Sail = { { Props = motes(12, { Speed = NumberRange.new(0.3, 1) }) } },
				Figurehead = {
					{ At = { Vector3.new(0, 0.4, -4.55) }, Props = halo(Color3.fromRGB(255, 190, 90), 7) },
					-- Kunang-kunang yang berputar keluar dari lentera lalu melayang naik.
					{
						At = { Vector3.new(0, 0.4, -4.55) },
						Props = motes(
							12,
							{ Speed = NumberRange.new(1.2, 2.6), Drag = 1, RotSpeed = NumberRange.new(-60, 60) }
						),
					},
				},
				Helm = { { At = { Vector3.new(0, 3.1, 1.2) }, Props = halo(Color3.fromRGB(255, 190, 90), 4) } },
				Cannon = { { At = { Vector3.new(0, 2.9, -1.6) }, Props = motes(3) } },
				Carriage = {
					{
						At = { Vector3.new(2.02, 1.62, 1.52), Vector3.new(-2.02, 1.62, 1.52) },
						Props = halo(Color3.fromRGB(255, 190, 90), 1.8),
					},
				},
			},
			Lights = {
				Figurehead = { { At = Vector3.new(0, 0.4, -5.6), Range = 20, Brightness = 1.2 } },
				Helm = { { At = Vector3.new(0, 3.1, 2), Range = 12, Brightness = 1 } },
				Cannon = { { At = Vector3.new(0, 3.6, -1.4), Range = 9, Brightness = 0.8 } },
			},
		},
	} :: { [string]: Aura },
}
