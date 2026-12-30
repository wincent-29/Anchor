--!strict
-- Efek kecil senjata tajam yang dipakai bersama supaya gayanya sama: garis sayatan, garis angin, kilau ujung bilah.
-- Bentuk & angka dari Config senjatanya; asalnya Moves/DualDagger.

local Fx = require(script.Parent.Fx)

export type CutLook = { Color: Color3, HitSize: number, Squash: number, Life: number }
export type WindLook = { Count: number, Speed: number, Life: number, Radius: number, Color: Color3 }
export type GlintLook = { Color: Color3, Size: number, Life: number }

local BladeFx = {}

-- Garis sayatan tipis menghadap kamera, miring `tilt` derajat.
function BladeFx.cut(position: Vector3, tilt: number, look: CutLook, calm: boolean?)
	Fx.burst(CFrame.new(position), 1, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(look.Color),
		Size = NumberSequence.new(look.HitSize, look.HitSize * 0.6),
		Squash = NumberSequence.new(look.Squash),
		Transparency = NumberSequence.new(0.4, 1),
		Lifetime = NumberRange.new(look.Life),
		Speed = NumberRange.new(0),
		Rotation = NumberRange.new(tilt),
		LightEmission = 0.3,
		LightInfluence = 0,
	}, calm)
end

-- Garis angin sejajar di sekitar `position`, bergerak berlawanan dengan `direction`.
function BladeFx.wind(position: Vector3, direction: Vector3, look: WindLook, calm: boolean?)
	local facing = CFrame.lookAlong(position, -direction)
	for _ = 1, look.Count do
		local angle, away = math.random() * 2 * math.pi, look.Radius * (0.5 + math.random() / 2)
		local offset = CFrame.new(math.cos(angle) * away, math.sin(angle) * away, 0)
		Fx.burst(facing * offset, 1, {
			Texture = Fx.Spark,
			Color = ColorSequence.new(look.Color),
			Size = NumberSequence.new(0.7, 0),
			Squash = NumberSequence.new(-2.8), -- negatif = memanjang searah geraknya
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			EmissionDirection = Enum.NormalId.Front,
			Transparency = NumberSequence.new(0.55, 1),
			Lifetime = NumberRange.new(look.Life * 0.5, look.Life),
			Speed = NumberRange.new(look.Speed * 0.6, look.Speed),
			SpreadAngle = Vector2.zero,
			LightInfluence = 1,
		}, calm)
	end
end

function BladeFx.glint(position: Vector3, look: GlintLook, calm: boolean?)
	Fx.burst(CFrame.new(position), 1, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(look.Color),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, look.Size * 0.3),
			NumberSequenceKeypoint.new(0.35, look.Size),
			NumberSequenceKeypoint.new(1, 0),
		}),
		Lifetime = NumberRange.new(look.Life),
		Speed = NumberRange.new(0),
		LightEmission = 0.3,
		LightInfluence = 0,
	}, calm)
	Fx.flash(position, 1, look.Color, calm, look.Life)
end

return BladeFx
