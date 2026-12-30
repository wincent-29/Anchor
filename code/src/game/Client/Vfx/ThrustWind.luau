--!strict
-- Angin tusukan: selubung di sekitar mata senjata (ikut bergerak), cincin tegak lurus arah tusukan, garis kecepatan, dan
-- asap kerucut. Tebal karena bentuk & lapisannya, bukan karena terang. Bentuk & angka: Config.Moves.<Tool>.Effects.
--   local sheath = ThrustWind.sheath(bilah, look, calm); sheath.stop()     selubung yang menempel di bilah (-Z = ujung)
--   ThrustWind.burst(titik, arah, look, calm)                             semburan sekali di ujung tusukan
--   ThrustWind.wake(titik di atas lantai, arah, look, calm, abaikan)       gumpalan debu yang tertinggal di belakang

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Fx = require(script.Parent.Fx)
local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

-- Back/Front = studs dari ujung bilah (Front ke depan). Width = lebar pangkal kerucut (teksturnya yang mengerucut).
export type Layer = { Width: number, Back: number, Front: number, Transparency: number, Color: Color3 }
export type SheathLook = { Layers: { Layer }, Grow: number, Fade: number }
export type Sheath = { stop: () -> () }
export type BurstLook = {
	Rings: { { Ahead: number, Size: number, Life: number, Transparency: number } }?,
	RingColor: Color3?,
	Streaks: { Count: number, Speed: number, Spread: number, Size: number, Life: number, Color: Color3 }?,
	Smoke: {
		Count: number,
		Speed: number,
		Spread: number,
		Size: number,
		Life: { number },
		Transparency: number,
		Color: Color3,
	}?,
}
export type WakeLook = {
	Count: number,
	Speed: number,
	Size: number,
	Life: { number },
	Transparency: number,
}

local RING_SPEED = 3 -- cincin ikut maju sedikit; arah geraknya menentukan arah hadapnya
local SMOKE_DRAG = 5
local WAKE_SPREAD = 28
local WAKE_LIFT = 0.5

local ThrustWind = {}

ThrustWind.Images = { VfxConfig.Shockwave.Ring.Image, VfxConfig.Shockwave.Dust.Image, VfxConfig.ThrustWind.Image }

function ThrustWind.sheath(blade: BasePart, look: SheathLook, calm: boolean?): Sheath
	local made: { Instance } = {}
	local beams: { Beam } = {}
	local tip = -blade.Size.Z / 2
	for _, layer in look.Layers do
		local back, front = Instance.new("Attachment"), Instance.new("Attachment")
		back.Name, front.Name = "Vfx", "Vfx"
		-- Sumbu X attachment = arah lengkung Beam, jadi dihadapkan ke depan supaya tetap lurus.
		back.CFrame = CFrame.new(0, 0, tip + layer.Back) * CFrame.Angles(0, math.rad(90), 0)
		front.CFrame = CFrame.new(0, 0, tip - layer.Front) * CFrame.Angles(0, math.rad(90), 0)
		back.Parent, front.Parent = blade, blade
		local faint = if calm then VfxConfig.Others.Transparency else 0
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = back, front
		beam.FaceCamera = true
		beam.Segments = 1
		beam.Texture = VfxConfig.ThrustWind.Image -- goresan angin yang sudah mengerucut ke ujung
		beam.TextureMode = Enum.TextureMode.Stretch
		beam.TextureLength = 1
		beam.TextureSpeed = 0
		beam.Color = ColorSequence.new(layer.Color)
		beam.Transparency = NumberSequence.new(math.min(layer.Transparency + faint, 1))
		beam.LightEmission = 0.15
		beam.LightInfluence = 0
		beam.Width0, beam.Width1 = 0, 0
		beam.Parent = blade
		TweenService:Create(beam, TweenInfo.new(look.Grow), { Width0 = layer.Width, Width1 = layer.Width }):Play()
		table.insert(beams, beam)
		table.insert(made, beam)
		table.insert(made, back)
		table.insert(made, front)
	end
	local stopped = false
	return {
		stop = function()
			if stopped then
				return
			end
			stopped = true
			for _, beam in beams do
				TweenService:Create(beam, TweenInfo.new(look.Fade), { Width0 = 0, Width1 = 0 }):Play()
			end
			for _, item in made do
				Debris:AddItem(item, look.Fade)
			end
		end,
	}
end

function ThrustWind.burst(position: Vector3, direction: Vector3, look: BurstLook, calm: boolean?)
	local frame = CFrame.lookAlong(position, direction)
	for _, ring in look.Rings or {} do
		Fx.burst(frame * CFrame.new(0, 0, -ring.Ahead), 1, {
			Texture = VfxConfig.Shockwave.Ring.Image,
			Color = ColorSequence.new(look.RingColor or Color3.new(1, 1, 1)),
			Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, ring.Size * 0.25),
				NumberSequenceKeypoint.new(0.45, ring.Size * 0.85),
				NumberSequenceKeypoint.new(1, ring.Size),
			}),
			Transparency = NumberSequence.new(ring.Transparency, 1),
			Lifetime = NumberRange.new(ring.Life),
			Speed = NumberRange.new(RING_SPEED),
			Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
			Rotation = NumberRange.new(0, 360),
			LightEmission = 0.2,
			LightInfluence = 0,
		}, calm)
	end
	local streaks = look.Streaks
	if streaks then
		Fx.burst(frame, streaks.Count, {
			Texture = Fx.Spark,
			Color = ColorSequence.new(streaks.Color),
			Size = NumberSequence.new(streaks.Size, 0),
			Squash = NumberSequence.new(2),
			Transparency = NumberSequence.new(0.35, 1),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Lifetime = NumberRange.new(streaks.Life * 0.6, streaks.Life),
			Speed = NumberRange.new(streaks.Speed * 0.6, streaks.Speed),
			SpreadAngle = Vector2.new(streaks.Spread, streaks.Spread),
			LightEmission = 0.2,
			LightInfluence = 0,
		}, calm)
	end
	local smoke = look.Smoke
	if smoke then
		Fx.burst(frame, smoke.Count, {
			Texture = Fx.Smoke,
			Color = ColorSequence.new(smoke.Color),
			Size = NumberSequence.new(smoke.Size * 0.35, smoke.Size),
			Transparency = NumberSequence.new(smoke.Transparency, 1),
			Lifetime = NumberRange.new(smoke.Life[1], smoke.Life[2]),
			Speed = NumberRange.new(smoke.Speed * 0.3, smoke.Speed),
			SpreadAngle = Vector2.new(smoke.Spread, smoke.Spread),
			Rotation = NumberRange.new(0, 360),
			Drag = SMOKE_DRAG,
			LightInfluence = 1,
		}, calm)
	end
end

function ThrustWind.wake(position: Vector3, direction: Vector3, look: WakeLook, calm: boolean?, ignore: { Instance }?)
	local point, hit = Fx.ground(position, ignore)
	if not point or not hit then
		return -- di atas air / udara
	end
	local dust = VfxConfig.Shockwave.Dust
	Fx.burst(CFrame.lookAlong(point + Vector3.yAxis * WAKE_LIFT, direction), look.Count, {
		Texture = dust.Image,
		FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
		FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
		Color = ColorSequence.new(hit.Instance.Color:Lerp(dust.Tint, dust.Blend)),
		Size = NumberSequence.new(look.Size * 0.4, look.Size),
		Transparency = NumberSequence.new(look.Transparency),
		Lifetime = NumberRange.new(look.Life[1], look.Life[2]),
		Speed = NumberRange.new(look.Speed * 0.4, look.Speed),
		SpreadAngle = Vector2.new(WAKE_SPREAD, WAKE_SPREAD),
		Rotation = NumberRange.new(-30, 30),
		Drag = SMOKE_DRAG,
		LightInfluence = 1,
	}, calm)
end

return ThrustWind
