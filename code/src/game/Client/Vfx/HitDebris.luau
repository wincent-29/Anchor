--!strict
-- Efek di titik kena: bintang kilat, serpihan sesuai bahan musuh (tulang, rumput laut + air, kain), dan suara bahannya.
-- Bahan per Species: Config.HitFeedback.Materials. Tanpa darah.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Fx = require(script.Parent.Fx)
local Warm = require(script.Parent.Warm)

local HitFeedback = Config.HitFeedback
local Star = HitFeedback.Star

local UP = 0.8 -- serpihan terlempar ke atas & kembali ke arah penyerang, supaya tidak tersembunyi di balik badan musuh
local BACK = 0.45
local SPREAD = Vector2.new(65, 65)

export type Burst = { Star: number, Debris: number, Puff: boolean, Killed: boolean, Heavy: boolean }

local HitDebris = {}

local function star(position: Vector3, size: number, calm: boolean)
	Fx.burst(CFrame.new(position), 1, {
		Texture = Star.Texture,
		Color = ColorSequence.new(Star.Color, Star.Edge),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.6),
			NumberSequenceKeypoint.new(0.25, size),
			NumberSequenceKeypoint.new(1, size * 0.25),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.5, 0.05),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = NumberRange.new(Star.Life),
		Speed = NumberRange.new(0),
		Rotation = NumberRange.new(-28, 28),
		LightEmission = Star.Emission,
		LightInfluence = 0,
		ZOffset = 1.2, -- di depan badan musuh
	}, calm)
	Fx.flash(position, 1, Star.Light, calm)
end

local function debris(position: Vector3, direction: Vector3, material: any, count: number, calm: boolean)
	local away = (Vector3.yAxis * UP - direction * BACK).Unit
	local props: { [string]: any } = {
		Texture = material.Texture,
		Color = ColorSequence.new(material.Colors[1], material.Colors[2]),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, material.Size, material.Size * 0.3),
			NumberSequenceKeypoint.new(0.75, material.Size * 0.9, material.Size * 0.2),
			NumberSequenceKeypoint.new(1, 0),
		}),
		Lifetime = NumberRange.new(material.Life * 0.6, material.Life),
		Speed = NumberRange.new(material.Speed * 0.5, material.Speed),
		SpreadAngle = SPREAD,
		Acceleration = Vector3.yAxis * -material.Gravity,
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-420, 420),
		Drag = 1.5,
		LightInfluence = 1,
		ZOffset = 0.4,
	}
	if material.Sheet then
		props.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
		props.FlipbookMode = Enum.ParticleFlipbookMode.Loop
		props.FlipbookFramerate = NumberRange.new(0)
		props.FlipbookStartRandom = true
	end
	Fx.burst(CFrame.lookAlong(position, away), count, props, calm)
end

local function extra(position: Vector3, direction: Vector3, look: any, calm: boolean)
	local dust = look.Texture == Fx.Smoke
	Fx.burst(CFrame.lookAlong(position, (Vector3.yAxis - direction * BACK).Unit), look.Count, {
		Texture = look.Texture,
		Color = ColorSequence.new(look.Color),
		Size = if dust
			then NumberSequence.new(look.Size * 0.4, look.Size)
			else NumberSequence.new(look.Size, look.Size * 0.3),
		Transparency = NumberSequence.new(look.Transparency, 1),
		Lifetime = if dust then NumberRange.new(0.3, 0.55) else NumberRange.new(0.3, 0.5),
		Speed = if dust then NumberRange.new(3, 7) else NumberRange.new(10, 20),
		SpreadAngle = SPREAD,
		Acceleration = if dust then Vector3.zero else Vector3.yAxis * -55,
		Orientation = if dust then Enum.ParticleOrientation.FacingCamera else Enum.ParticleOrientation.VelocityParallel,
		Rotation = if dust then NumberRange.new(0, 360) else NumberRange.new(180), -- ujung runcing tetes di belakang
		Drag = look.Drag,
		LightInfluence = 1,
	}, calm)
end

local function sound(position: Vector3, cues: { any }, volume: number, heavy: boolean)
	local cue = cues[math.random(#cues)]
	local speed = if heavy then HitFeedback.HeavyPitch else 1
	Fx.sound(position, { Asset = cue.Asset, Volume = cue.Volume * volume }, HitFeedback.Range, HitFeedback.Pitch, speed)
end

-- `enemyId` = Attribute EnemyId; `direction` = arah pukulan; `calm` = pukulan pemain lain.
function HitDebris.play(enemyId: string, position: Vector3, direction: Vector3, burst: Burst, calm: boolean)
	local definition = Config.Enemies.Land[enemyId]
	local material = definition and HitFeedback.Materials[definition.Species]
	local volume = if calm then HitFeedback.OthersVolume else 1
	star(position, burst.Star, calm)
	if material then
		debris(position, direction, material, burst.Debris, calm)
		-- Tetes air selalu ikut (tanda khas Drowned); debu hanya untuk pukulan kuat.
		if burst.Puff or material.Extra.Texture ~= Fx.Smoke then
			extra(position, direction, material.Extra, calm)
		end
		sound(position, material.Sounds, volume, burst.Heavy)
	end
	if HitFeedback.Armored[enemyId] then
		Fx.sparks(position, (Vector3.yAxis * 0.5 - direction).Unit, HitFeedback.Armor.Sparks, calm)
		sound(position, HitFeedback.Armor.Sounds, volume, burst.Heavy)
	end
	if burst.Killed then
		sound(position, HitFeedback.KillSound, volume, false)
	end
end

function HitDebris.preload()
	local images = { Star.Texture }
	for _, material in HitFeedback.Materials do
		table.insert(images, material.Texture)
		if material.Extra.Texture ~= Fx.Smoke then
			table.insert(images, material.Extra.Texture)
		end
	end
	Warm.images(images)
end

return HitDebris
