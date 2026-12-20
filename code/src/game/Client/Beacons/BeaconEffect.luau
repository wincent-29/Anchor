--!strict
-- Efek menetap satu Beacon di puncaknya: api, percikan, lampu, pilar cahaya, dan suaranya. Semuanya milik klien di satu
-- Part tak terlihat, jadi pilarnya tampak dari jauh walau pulaunya belum ter-streaming.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local BeaconConfig = Config.Beacon
local FlameConfig = BeaconConfig.Flame
local PillarConfig = BeaconConfig.Pillar
local BurstConfig = BeaconConfig.Burst
local SoundConfig = BeaconConfig.Sound

export type Effect = {
	Root: Part,
	Scale: number,
	Emitters: { ParticleEmitter },
	Sparks: ParticleEmitter,
	Light: PointLight,
	Pillar: { Beam },
	Charge: AudioPlayer,
	Burst: AudioPlayer,
}

local BeaconEffect = {}

local function emitter(root: Part, name: string, props: { [string]: any }): ParticleEmitter
	local result = Instance.new("ParticleEmitter")
	result.Name = name
	result.Enabled = false
	result.LightEmission = 1
	result.LightInfluence = 0
	for key, value in props do
		(result :: any)[key] = value
	end
	result.Parent = root
	return result
end

local function wire(source: Instance, target: Instance)
	local link = Instance.new("Wire")
	link.SourceInstance = source
	link.TargetInstance = target
	link.Parent = target
end

local function sound(cue: { Asset: string, Volume: number }, speaker: AudioEmitter): AudioPlayer
	local player = Instance.new("AudioPlayer")
	player.Asset = cue.Asset
	player.Volume = cue.Volume
	player.Parent = speaker.Parent
	wire(player, speaker)
	return player
end

function BeaconEffect.create(foot: Vector3, scale: number, color: Color3, parent: Instance): Effect
	local root = Instance.new("Part")
	root.Name = "BeaconEffect"
	root.Anchored = true
	root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
	root.Transparency = 1
	root.Size = Vector3.new(2.6, 0.4, 2.6) * scale
	root.Position = foot + Vector3.new(0, BeaconConfig.Shape.FlameY * scale, 0)

	local size = FlameConfig.Size * scale
	local pale = color:Lerp(Color3.new(1, 1, 1), 0.6)
	-- Tekstur asap putih, bukan api: tekstur api bawaan berwarna oranye dan menjadi hijau kusam bila diwarnai.
	local flame = emitter(root, "Flame", {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, color:Lerp(Color3.new(1, 1, 1), 0.75)),
			ColorSequenceKeypoint.new(0.35, color),
			ColorSequenceKeypoint.new(1, color:Lerp(Color3.new(0, 0, 0.4), 0.5)),
		}),
		Rate = FlameConfig.Rate,
		Lifetime = NumberRange.new(0.6, 1.1),
		Speed = NumberRange.new(FlameConfig.Speed.Min * scale, FlameConfig.Speed.Max * scale),
		SpreadAngle = Vector2.new(5, 5),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.9),
			NumberSequenceKeypoint.new(0.25, size),
			NumberSequenceKeypoint.new(1, size * 0.1),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.8),
			NumberSequenceKeypoint.new(0.15, FlameConfig.Transparency),
			NumberSequenceKeypoint.new(1, 0.95),
		}),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-90, 90),
	})
	local sparks = emitter(root, "Sparks", {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Color = ColorSequence.new(pale),
		Rate = FlameConfig.SparkRate,
		Lifetime = NumberRange.new(1.5, 3),
		Speed = NumberRange.new(4, 10),
		SpreadAngle = Vector2.new(50, 50),
		Drag = 1,
		Size = NumberSequence.new(0.45 * scale, 0),
	})

	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = FlameConfig.LightRange * scale
	light.Brightness = 0
	light.Parent = root

	local low, high = Instance.new("Attachment"), Instance.new("Attachment")
	high.Position = Vector3.new(0, PillarConfig.Height, 0)
	low.Parent, high.Parent = root, root
	local pillar: { Beam } = {}
	for index in PillarConfig.Layers do
		local beam = Instance.new("Beam")
		beam.Name = "Pillar"
		beam.Attachment0, beam.Attachment1 = low, high
		beam.Color = ColorSequence.new(if index == 1 then pale else color, color)
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.FaceCamera = true
		beam.Segments = 4
		beam.Enabled = false
		beam.Parent = root
		pillar[index] = beam
	end

	local speaker = Instance.new("AudioEmitter")
	speaker:SetDistanceAttenuation({ [0] = 1, [SoundConfig.Range * 0.25] = 0.6, [SoundConfig.Range] = 0 })
	speaker.Parent = root
	local charge = sound(SoundConfig.Charge, speaker)
	charge.Looping = true
	local burst = sound(SoundConfig.Burst, speaker)

	root.Parent = parent
	return {
		Root = root,
		Scale = scale,
		Emitters = { flame, sparks },
		Sparks = sparks,
		Light = light,
		Pillar = pillar,
		Charge = charge,
		Burst = burst,
	}
end

-- `flash` 1 = baru meledak, 0 = keadaan tetap.
function BeaconEffect.setLit(effect: Effect, lit: boolean, flash: number)
	for _, item in effect.Emitters do
		item.Enabled = lit
	end
	local light = FlameConfig.LightBrightness + (BurstConfig.FlashLight - FlameConfig.LightBrightness) * flash
	effect.Light.Brightness = if lit then light else 0
	for index, beam in effect.Pillar do
		local layer = PillarConfig.Layers[index]
		local width = (layer.Width + (layer.BurstWidth - layer.Width) * flash) * effect.Scale
		beam.Enabled = lit
		beam.Width0, beam.Width1 = width, width
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(
				PillarConfig.FadeIn,
				layer.Transparency + (layer.BurstTransparency - layer.Transparency) * flash
			),
			NumberSequenceKeypoint.new(1, 1),
		})
	end
end

-- `level` 0..1 = seberapa penuh; 0 = diam.
function BeaconEffect.setCharge(effect: Effect, level: number)
	local charge = effect.Charge
	if level <= 0 then
		if charge.IsPlaying then
			charge:Stop()
		end
		return
	end
	local pitch = BeaconConfig.Charge.Pitch
	charge.PlaybackSpeed = pitch.Min + (pitch.Max - pitch.Min) * level
	charge.Volume = SoundConfig.Charge.Volume * math.min(level * 4, 1)
	if not charge.IsPlaying then
		charge:Play()
	end
end

function BeaconEffect.burst(effect: Effect)
	effect.Sparks:Emit(BurstConfig.Sparks)
	effect.Burst.TimePosition = 0
	effect.Burst:Play()
end

return BeaconEffect
