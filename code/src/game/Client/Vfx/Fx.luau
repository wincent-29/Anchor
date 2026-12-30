--!strict
-- Bahan efek tempur bersama: semburan partikel, cap cahaya di permukaan, jejak bilah, dan suara 3D sekali putar.
-- Anggaran & tingkat cahaya: Config.Vfx. Lampu: LightPool. `calm` = efek milik pemain lain (lebih tenang).

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local LightPool = require(script.Parent.LightPool)
local SpatialAudio = require(script.Parent.Parent.SpatialAudio)
local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

local GROUND_PROBE = 6 -- studs ke bawah mencari permukaan
local GROUND_LIFT = 0.08 -- cap cahaya di atas permukaan (studs)

local CRACK_LIFT = 0.05 -- retakan di atas permukaan (studs)
local CRACK_HOLD = 0.6 -- bagian umur retakan sebelum mulai memudar

local TRACER_COLOR = Color3.fromRGB(255, 226, 150)

local Fx = {}

Fx.Smoke = "rbxasset://textures/particles/smoke_main.dds"
Fx.Spark = "rbxasset://textures/particles/sparkles_main.dds"

local function scaled(count: number): number
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	return math.max(1, math.round(count * (if touch then VfxConfig.TouchParticleScale else 1)))
end

-- Titik efek di dunia; hilang sendiri setelah `lifetime` dtk. Arah semburan = -Z cframe.
function Fx.anchor(cframe: CFrame, lifetime: number): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = "Vfx"
	attachment.Parent = Workspace.Terrain
	attachment.WorldCFrame = cframe
	Debris:AddItem(attachment, lifetime)
	return attachment
end

-- Emitter mati (Enabled = false); properti diisi `props`. EmissionDirection bawaan = Front.
function Fx.emitter(parent: Instance, props: { [string]: any }, calm: boolean?): ParticleEmitter
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.EmissionDirection = Enum.NormalId.Front
	for key, value in props do
		(emitter :: any)[key] = value
	end
	if calm then
		local points = {}
		for _, point in emitter.Transparency.Keypoints do
			local value = math.min(point.Value + VfxConfig.Others.Transparency, 1)
			table.insert(points, NumberSequenceKeypoint.new(point.Time, value))
		end
		emitter.Transparency = NumberSequence.new(points)
	end
	emitter.Parent = parent
	return emitter
end

-- Semburan sekali di `cframe`.
function Fx.burst(cframe: CFrame, count: number, props: { [string]: any }, calm: boolean?)
	local lifetime = if props.Lifetime then (props.Lifetime :: NumberRange).Max else 1
	Fx.emitter(Fx.anchor(cframe, lifetime + 0.5), props, calm):Emit(scaled(count))
end

-- Kilat lampu; efek pemain lain turun satu tingkat.
function Fx.flash(position: Vector3, level: number, color: Color3, calm: boolean?, life: number?)
	LightPool.flash(position, if calm then level - VfxConfig.Others.LevelDrop else level, color, life)
end

-- Permukaan di bawah titik (lantai, dek, pasir): (titik, hasil raycast).
function Fx.ground(position: Vector3, ignore: { Instance }?): (Vector3?, RaycastResult?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore or {}
	params.RespectCanCollide = true
	local hit = Workspace:Raycast(position, Vector3.new(0, -GROUND_PROBE, 0), params)
	if hit then
		return hit.Position, hit
	end
	return nil, nil
end

-- Cap cahaya mendatar di permukaan: tetap terlihat saat lampu kalah oleh matahari.
function Fx.glow(position: Vector3, size: number, color: Color3, life: number, calm: boolean?)
	local anchor = Fx.anchor(CFrame.new(position + Vector3.new(0, GROUND_LIFT, 0)), life + 0.5)
	Fx.emitter(anchor, {
		Texture = VfxConfig.Glow.Texture,
		Color = ColorSequence.new(color),
		Size = NumberSequence.new(size, size * 0.7),
		Transparency = NumberSequence.new(VfxConfig.Glow.Transparency, 1),
		Lifetime = NumberRange.new(life),
		Speed = NumberRange.new(0.01),
		EmissionDirection = Enum.NormalId.Top,
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LightEmission = VfxConfig.Glow.LightEmission,
		LightInfluence = 0,
	}, calm):Emit(1)
end

-- CFrame yang berdiri di permukaan: UpVector = normalnya.
function Fx.onSurface(position: Vector3, normal: Vector3): CFrame
	local side = if math.abs(normal.X) < 0.9 then Vector3.xAxis else Vector3.zAxis
	return CFrame.fromMatrix(position, side:Cross(normal).Unit, normal)
end

-- Retakan menempel di permukaan yang terkena, jadi ikut bergerak bila itu dek kapal.
function Fx.crack(
	position: Vector3,
	normal: Vector3,
	surface: BasePart,
	look: { Image: string, Size: number, Life: number, Color: Color3? },
	calm: boolean?
)
	local attachment = Instance.new("Attachment")
	attachment.Name = "Vfx"
	attachment.Parent = surface
	attachment.WorldCFrame = Fx.onSurface(position + normal * CRACK_LIFT, normal)
	Debris:AddItem(attachment, look.Life + 0.5)
	Fx.emitter(attachment, {
		Texture = look.Image,
		Color = ColorSequence.new(look.Color or Color3.new(1, 1, 1)),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, look.Size * 0.7),
			NumberSequenceKeypoint.new(0.03, look.Size),
			NumberSequenceKeypoint.new(1, look.Size),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.05),
			NumberSequenceKeypoint.new(CRACK_HOLD, 0.15),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = NumberRange.new(look.Life),
		Speed = NumberRange.new(0.01),
		EmissionDirection = Enum.NormalId.Top, -- Front yang dihadapkan ke atas tidak tergambar
		Rotation = NumberRange.new(0, 360),
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LockedToPart = true,
		ZOffset = 0.5, -- tidak tertelan permukaan yang bergelombang
		LightInfluence = 1,
	}, calm):Emit(1)
end

-- Debu / pasir terangkat, warnanya mengikuti permukaan.
function Fx.dust(position: Vector3, count: number, speed: number, size: number, calm: boolean?, ignore: { Instance }?)
	local point, hit = Fx.ground(position, ignore)
	if not point or not hit then
		return
	end
	local color = hit.Instance.Color:Lerp(Color3.fromRGB(206, 190, 160), 0.6)
	Fx.burst(CFrame.new(point), count, {
		Texture = Fx.Smoke,
		Color = ColorSequence.new(color),
		Size = NumberSequence.new(size * 0.4, size),
		Transparency = NumberSequence.new(0.6, 1),
		Lifetime = NumberRange.new(0.4, 0.9),
		Speed = NumberRange.new(speed * 0.5, speed),
		SpreadAngle = Vector2.new(75, 75),
		EmissionDirection = Enum.NormalId.Top,
		Rotation = NumberRange.new(0, 360),
		Drag = 4,
		LightInfluence = 1,
	}, calm)
end

-- Percikan logam: garis tipis cepat yang jatuh, + lampu L1.
function Fx.sparks(position: Vector3, direction: Vector3, count: number, calm: boolean?)
	local color = Color3.fromRGB(255, 214, 150)
	Fx.burst(CFrame.lookAlong(position, direction), count, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(Color3.fromRGB(255, 244, 222), color),
		Size = NumberSequence.new(0.4, 0),
		Squash = NumberSequence.new(1.5),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(0.12, 0.3),
		Speed = NumberRange.new(14, 28),
		SpreadAngle = Vector2.new(55, 55),
		Acceleration = Vector3.new(0, -60, 0),
		Drag = 4,
		LightEmission = VfxConfig.SparkEmission,
		LightInfluence = 0,
	}, calm)
	Fx.flash(position, 1, color, calm)
end

-- Jejak di sebuah Part bilah (memanjang di sumbu Z; -Z = ujung). `portion` = bagian dari ujung (0..1).
function Fx.trail(blade: BasePart, props: { [string]: any }, portion: number): Trail
	local tip, near = Instance.new("Attachment"), Instance.new("Attachment")
	tip.Position = Vector3.new(0, 0, -blade.Size.Z / 2)
	near.Position = Vector3.new(0, 0, blade.Size.Z * (portion - 0.5))
	tip.Parent, near.Parent = blade, blade
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = tip, near
	trail.MinLength = 0.05
	trail.Lifetime = 0.14
	trail.LightEmission = 0.35
	trail.Enabled = false
	for key, value in props do
		(trail :: any)[key] = value
	end
	trail.Parent = blade
	return trail
end

-- Garis peluru yang langsung memudar.
function Fx.tracer(from: Vector3, to: Vector3, width: number, life: number)
	local length = (to - from).Magnitude
	if length < 0.5 then
		return
	end
	local tracer = Instance.new("Part")
	tracer.Name = "Tracer"
	tracer.Anchored = true
	tracer.CanCollide, tracer.CanQuery, tracer.CanTouch = false, false, false
	tracer.CastShadow = false
	tracer.Material = Enum.Material.Neon
	tracer.Color = TRACER_COLOR
	tracer.Size = Vector3.new(width, width, length)
	tracer.CFrame = CFrame.lookAt(from, to) * CFrame.new(0, 0, -length / 2)
	tracer.Parent = Workspace
	TweenService:Create(tracer, TweenInfo.new(life), { Transparency = 1 }):Play()
	Debris:AddItem(tracer, life)
end

-- Bunyi sekali di satu titik dunia. cue = { Asset, Volume }; `speed` = nada dasar (bawaan 1).
function Fx.sound(
	position: Vector3,
	cue: { Asset: string, Volume: number },
	range: number,
	pitch: number,
	speed: number?
)
	if cue.Asset == "" then
		return
	end
	local anchor = Fx.anchor(CFrame.new(position), 6)
	SpatialAudio.play(SpatialAudio.sound(cue, SpatialAudio.speaker(anchor, range)), pitch, speed)
end

return Fx
