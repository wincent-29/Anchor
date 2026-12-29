--!strict
-- Semburan moncong & asap senjata api, dipakai bersama Config/Moves/<senjata api>. Pelaksananya: Client/Vfx/GunFx.

local GunBlast = {}

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

local PALE: Color3 = Color3.fromRGB(255, 240, 200)
local ORANGE = Color3.fromRGB(255, 166, 84)
local EMBER = Color3.fromRGB(196, 96, 44)
local SMOKE_WARM = Color3.fromRGB(120, 96, 76)
local SMOKE_COLD = Color3.fromRGB(150, 141, 130)

function GunBlast.keys(points: { { number } }): NumberSequence
	local list = {}
	for _, point in points do
		table.insert(list, NumberSequenceKeypoint.new(point[1], point[2]))
	end
	return NumberSequence.new(list)
end

local FIRE_COLOR = ColorSequence.new({
	ColorSequenceKeypoint.new(0, PALE),
	ColorSequenceKeypoint.new(0.4, ORANGE),
	ColorSequenceKeypoint.new(1, EMBER),
})

-- Lapisan semburan di moncong, searah bidikan. `power` membesarkan motif yang sama untuk jurus.
function GunBlast.layers(power: number, spread: number, counts: { [string]: number })
	return {
		-- Inti: kilat pendek yang bentuknya tetap terlihat.
		{
			Count = counts.Core,
			Props = {
				Texture = SPARK,
				Color = ColorSequence.new(PALE),
				Size = GunBlast.keys({ { 0, 0.9 * power }, { 0.3, 1.8 * power }, { 1, 0.5 * power } }),
				Transparency = GunBlast.keys({ { 0, 0.25 }, { 1, 0.8 } }),
				Lifetime = NumberRange.new(0.07),
				Speed = NumberRange.new(4),
				Rotation = NumberRange.new(0, 360),
				LightEmission = 0.6,
				LightInfluence = 0,
			},
		},
		-- Badan: lidah api yang cepat padam.
		{
			Count = counts.Flame,
			Props = {
				Texture = SMOKE,
				Color = FIRE_COLOR,
				Size = GunBlast.keys({ { 0, 0.4 * power }, { 0.5, 1.15 * power }, { 1, 0.5 * power } }),
				Transparency = GunBlast.keys({ { 0, 0.1 }, { 0.6, 0.35 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.09, 0.2),
				Speed = NumberRange.new(22 * power, 58 * power),
				SpreadAngle = Vector2.new(spread * 0.6, spread * 0.6),
				Rotation = NumberRange.new(0, 360),
				Drag = 7,
				Brightness = 1.6,
				LightEmission = 0.5,
				LightInfluence = 0,
			},
		},
		-- Sisa: asap mesiu cokelat yang menggulung, ikut diterangi lampu.
		{
			Count = counts.Smoke,
			Props = {
				Texture = SMOKE,
				Color = ColorSequence.new(SMOKE_WARM, SMOKE_COLD),
				Size = GunBlast.keys({ { 0, 0.7 * power }, { 0.25, 2.4 * power }, { 1, 4.2 * power } }),
				Transparency = GunBlast.keys({ { 0, 0.45 }, { 0.3, 0.58 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.6, 1.3),
				Speed = NumberRange.new(9 * power, 34 * power),
				SpreadAngle = Vector2.new(spread * 0.8, spread * 0.8),
				Rotation = NumberRange.new(0, 360),
				RotSpeed = NumberRange.new(-70, 70),
				Acceleration = Vector3.new(0, 2.2, 0),
				Drag = 4.5,
				LightEmission = 0,
				LightInfluence = 1,
			},
		},
		-- Serpihan: garis tipis yang memperlihatkan lebar kerucut.
		{
			Count = counts.Pellets,
			Props = {
				Texture = SPARK,
				Color = ColorSequence.new(PALE, ORANGE),
				Size = GunBlast.keys({ { 0, 0.55 }, { 1, 0.1 } }),
				Squash = NumberSequence.new(2),
				Orientation = Enum.ParticleOrientation.VelocityParallel,
				Transparency = GunBlast.keys({ { 0, 0.1 }, { 0.7, 0.4 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.14, 0.28),
				Speed = NumberRange.new(90, 150),
				SpreadAngle = Vector2.new(spread, spread),
				Drag = 1,
				LightEmission = 0.6,
				LightInfluence = 0,
			},
		},
	}
end

GunBlast.Pale, GunBlast.Orange, GunBlast.Ember = PALE, ORANGE, EMBER
GunBlast.Spark = SPARK

-- Kilau bintang kecil di moncong: aba-aba jurus sebelum meletus.
GunBlast.Glint = {
	Count = 1,
	Props = {
		Texture = SPARK,
		Color = ColorSequence.new(PALE, ORANGE),
		Size = GunBlast.keys({ { 0, 0.2 }, { 0.4, 1.1 }, { 1, 0 } }),
		Transparency = GunBlast.keys({ { 0, 0.2 }, { 1, 0.6 } }),
		Lifetime = NumberRange.new(0.2),
		Speed = NumberRange.new(0),
		RotSpeed = NumberRange.new(180),
		LightEmission = 0.6,
		LightInfluence = 0,
	},
}

-- Mesiu di mangkuk menyala sesaat sebelum tembakan.
GunBlast.Pan = {
	Count = 4,
	Props = {
		Texture = SMOKE,
		Color = ColorSequence.new(PALE, SMOKE_WARM),
		Size = GunBlast.keys({ { 0, 0.15 }, { 1, 0.7 } }),
		Transparency = GunBlast.keys({ { 0, 0.2 }, { 1, 1 } }),
		Lifetime = NumberRange.new(0.12, 0.35),
		Speed = NumberRange.new(2, 6),
		SpreadAngle = Vector2.new(35, 35),
		EmissionDirection = Enum.NormalId.Top,
		Drag = 3,
		LightEmission = 0.4,
		LightInfluence = 0.3,
	},
}

-- Asap tipis yang masih keluar dari moncong.
GunBlast.Wisp = {
	Count = 4,
	Props = {
		Texture = SMOKE,
		Color = ColorSequence.new(SMOKE_COLD),
		Size = GunBlast.keys({ { 0, 0.3 }, { 1, 1.6 } }),
		Transparency = GunBlast.keys({ { 0, 0.6 }, { 1, 1 } }),
		Lifetime = NumberRange.new(0.7, 1.2),
		Speed = NumberRange.new(1, 3),
		SpreadAngle = Vector2.new(25, 25),
		EmissionDirection = Enum.NormalId.Top,
		Rotation = NumberRange.new(0, 360),
		LightInfluence = 1,
	},
}

return GunBlast
