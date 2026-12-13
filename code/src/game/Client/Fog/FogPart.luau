--!strict
-- Bahan dasar kabut dunia: Part tembus pandang tanpa kolisi + gumpalan ParticleEmitter. Dipakai BoundaryFog & IslandFog.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local FogConfig = Config.World.Fog
local PuffConfig = FogConfig.Puff

local FogPart = {}

function FogPart.create(name: string, size: Vector3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Material = Enum.Material.Neon -- tidak terkena arah cahaya, jadi sambungan antar dinding tidak terlihat
	part.Color = FogConfig.Color
	part.Transparency = 1
	part.Size = size
	part.Parent = parent
	return part
end

-- Gumpalan kabut yang mengambang di seluruh isi `part`.
function FogPart.addPuffs(part: BasePart, rate: number): ParticleEmitter
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = "Puffs"
	emitter.Enabled = false
	emitter.Texture = PuffConfig.Texture
	emitter.Color = ColorSequence.new(FogConfig.PuffColor)
	emitter.LightInfluence = 1
	emitter.Rate = rate
	emitter.Lifetime = PuffConfig.Lifetime
	emitter.Size = NumberSequence.new(PuffConfig.Size * 0.7, PuffConfig.Size)
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, PuffConfig.Transparency),
		NumberSequenceKeypoint.new(0.7, PuffConfig.Transparency),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Speed = NumberRange.new(1, 3)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.Rotation = NumberRange.new(0, 360)
	emitter.RotSpeed = NumberRange.new(-8, 8)
	emitter.Shape = Enum.ParticleEmitterShape.Box
	emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	emitter.Parent = part
	return emitter
end

-- Transparency untuk kabut yang sedang muncul / menghilang (`alpha` 0..1).
function FogPart.fade(part: BasePart, transparency: number, alpha: number)
	part.Transparency = 1 - (1 - transparency) * alpha
end

return FogPart
