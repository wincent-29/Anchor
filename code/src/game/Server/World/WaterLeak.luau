--!strict
-- Air laut menyucur dari lubang di dinding dek bawah: pancuran melengkung, tetesan, dan cipratan di lantai.
-- Makin besar tingkat lubangnya makin deras & jauh. Angka: HullConfig.Leak. Hanya memakai VFX bawaan Roblox.
--   local leak = WaterLeak.new(mark, rotation, floorDrop, run)
--       mark = Part retakan, sumbu X = keluar dari dinding; rotation = putarannya relatif kapal; floorDrop = tinggi di atas lantai;
--       run = jarak mendatar ke tepi lantai (dinding miring)
--   leak:Set(level)                                -- ikut terhapus bersama `mark`

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Leak = Config.Hull.Leak
local STREAK = "rbxasset://textures/particles/smoke_main.dds"
local FLOOR_GAP = 0.05 -- studs; air tidak sebidang dengan lantai

local WaterLeak = {}
WaterLeak.__index = WaterLeak

local function at(range: { Base: number, PerLevel: number }, level: number): number
	return range.Base + range.PerLevel * level
end

local function fade(from: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, from),
		NumberSequenceKeypoint.new(0.7, from),
		NumberSequenceKeypoint.new(1, 1),
	})
end

local function point(name: string, parent: BasePart): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.Parent = parent
	return attachment
end

local function emitter(name: string, parent: Attachment): ParticleEmitter
	local particles = Instance.new("ParticleEmitter")
	particles.Name = name
	particles.Texture = STREAK
	particles.LightInfluence = Leak.LightInfluence
	particles.Rotation = NumberRange.new(0, 360)
	particles.Parent = parent
	return particles
end

local function jet(name: string, from: Attachment, to: Attachment, color: Color3, transparency: number): Beam
	local beam = Instance.new("Beam")
	beam.Name = name
	beam.Attachment0 = from
	beam.Attachment1 = to
	beam.FaceCamera = true
	beam.Segments = 14
	beam.LightInfluence = Leak.LightInfluence
	beam.Color = ColorSequence.new(color)
	beam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, transparency),
		NumberSequenceKeypoint.new(0.75, transparency + 0.1),
		NumberSequenceKeypoint.new(1, 0.9), -- larut ke dalam cipratan, tidak terpotong rata
	})
	beam.Parent = from
	return beam
end

function WaterLeak.new(mark: BasePart, rotation: CFrame, floorDrop: number, run: number)
	-- Dinding miring: arah mendatar & tegak kapal dinyatakan dalam sumbu tanda, supaya air tetap jatuh lurus ke lantai.
	local across = rotation:VectorToObjectSpace((rotation.RightVector * Vector3.new(1, 0, 1)).Unit)
	local up = rotation:VectorToObjectSpace(Vector3.yAxis)

	local source = point("LeakSource", mark)
	source.Axis = across -- keluar mendatar, bukan tegak lurus dinding (air tidak boleh melengkung naik)
	local landing = point("LeakLanding", mark)
	landing.Axis = (across * 0.25 - up).Unit -- pancurannya menukik saat jatuh

	local drops = emitter("Drops", source)
	drops.EmissionDirection = Enum.NormalId.Right
	drops.Orientation = Enum.ParticleOrientation.VelocityParallel
	drops.Rotation = NumberRange.new(0)
	drops.Color = ColorSequence.new(Leak.FoamColor)
	drops.SpreadAngle = Vector2.new(14, 14)
	drops.Acceleration = Vector3.new(0, -40, 0)
	drops.Lifetime = NumberRange.new(0.3, 0.42)
	drops.Size = NumberSequence.new(0.28, 0.12)
	drops.Squash = NumberSequence.new(1.2)
	drops.Transparency = fade(0.25)

	local foam = emitter("Foam", landing)
	foam.EmissionDirection = Enum.NormalId.Left -- berlawanan dengan arah jatuhnya = ke atas
	foam.Color = ColorSequence.new(Leak.FoamColor)
	foam.SpreadAngle = Vector2.new(50, 50)
	foam.Acceleration = Vector3.new(0, -22, 0)
	foam.Lifetime = NumberRange.new(0.25, 0.45)
	foam.Speed = NumberRange.new(2.5, 5)
	foam.Transparency = fade(0.45)

	-- Lembar air biru yang utuh + buih putih yang mengalir di dalamnya.
	local sheet = jet("Sheet", source, landing, Leak.Color, 0.3)
	local core = jet("Core", source, landing, Leak.FoamColor, 0)
	core.Texture = STREAK
	core.TextureMode = Enum.TextureMode.Stretch
	core.TextureLength = 2.5
	core.TextureSpeed = Leak.FlowSpeed
	core.ZOffset = 0.05

	return setmetatable({
		_across = across,
		_up = up,
		_drop = floorDrop,
		_run = run,
		_source = source,
		_landing = landing,
		_core = core,
		_sheet = sheet,
		_drops = drops,
		_foam = foam,
	}, WaterLeak)
end

export type WaterLeak = typeof(WaterLeak.new(nil :: any, CFrame.identity, 0, 0))

function WaterLeak.Set(self: WaterLeak, level: number)
	local reach = self._run + at(Leak.Reach, level)
	local width = at(Leak.Width, level)
	self._landing.Position = self._across * reach + self._up * (FLOOR_GAP - self._drop)
	for beam, scale in { [self._core] = 0.8, [self._sheet] = 1 } do
		beam.Width0 = width * scale
		beam.Width1 = width * scale * Leak.Spread
		beam.CurveSize0 = reach * 0.75
		beam.CurveSize1 = self._drop * 0.45
	end
	self._drops.Rate = at(Leak.Drops, level)
	self._drops.Speed = NumberRange.new(reach * 2.2, reach * 3.4)
	self._foam.Rate = at(Leak.Foam, level)
	self._foam.Size = NumberSequence.new(width * 0.55, width * 1.1)
end

return WaterLeak
