--!strict
-- Menggambar peluru meriam dari Remote "CombatEvent" (Cannonball / CannonballHit): bola meriam (MeshPart dari
-- ReplicatedStorage.Assets.Cannonballs.<Model> atau Part bola bawaan), kilat + lampu L3 + asap + cincin tekanan di
-- moncong, jejak asap & percikan selama terbang, serta percikan saat kena. Semua angka di Config.CannonVfx.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local CannonVfxConfig = require(ReplicatedStorage.Shared.Config.CannonVfxConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)

local BallConfig = Config.Combat.Cannonball
local CannonVfx = Config.CannonVfx
local VfxConfig = Config.Vfx

local FLASH_TEXTURE = "rbxasset://textures/particles/fire_main.dds"
local FLASH_FRONT = 1.5 -- kilat api digambar di depan asapnya (studs)

type Profile = CannonVfxConfig.Profile
type PuffLook = CannonVfxConfig.MuzzleSmoke | CannonVfxConfig.FlightSmoke
type SparkLook = CannonVfxConfig.MuzzleSparks | CannonVfxConfig.FlightSparks
type Ball = {
	Part: BasePart,
	Origin: Vector3,
	Velocity: Vector3,
	BaseRotation: CFrame,
	SpinSpeed: number,
	Start: number,
	Rings: CannonVfxConfig.FlightRing?,
	RingsLeft: number,
	NextRing: number,
	Impact: CannonVfxConfig.Burst?,
	Lamp: LightPool.Lamp?,
	LampOffset: Vector3,
}

local CannonballController = {}

local folder: Folder
local balls: { [number]: Ball } = {}

local function particleScale(): number
	return if UserInputService.PreferredInput == Enum.PreferredInput.Touch then VfxConfig.TouchParticleScale else 1
end

local function scaledCount(count: number): number
	return math.max(1, math.round(count * particleScale()))
end

local function profileFor(cannonId: any): Profile
	if type(cannonId) == "string" then
		return CannonVfx.Sets[cannonId] or CannonVfx.Default
	end
	return CannonVfx.Default
end

local function safeDirection(velocity: Vector3): Vector3
	return if velocity.Magnitude > 1e-4 then velocity.Unit else -Vector3.zAxis
end

local function lookRotation(direction: Vector3): CFrame
	local up = if math.abs(direction.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	return CFrame.lookAt(Vector3.zero, direction, up)
end

local function anchorPart(cframe: CFrame): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.CFrame = cframe
	part.Parent = folder
	return part
end

local function findBallTemplate(modelName: string?): BasePart?
	if not modelName then
		return nil
	end
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local cannonballs = assets and assets:FindFirstChild("Cannonballs")
	local item = cannonballs and cannonballs:FindFirstChild(modelName)
	if not item then
		return nil
	end
	if item:IsA("BasePart") then
		return item
	end
	if item:IsA("Model") then
		if item.PrimaryPart then
			return item.PrimaryPart
		end
		return item:FindFirstChildWhichIsA("MeshPart", true)
	end
	return nil
end

local function createBallPart(profile: Profile, origin: Vector3, baseRotation: CFrame): BasePart
	local diameter = BallConfig.Radius * 2
	local template = findBallTemplate(profile.Ball.Model)
	local part: BasePart
	if template then
		part = template:Clone()
		local size = part.Size
		local maxAxis = math.max(size.X, size.Y, size.Z)
		if maxAxis > 1e-4 then
			local scale = diameter / maxAxis
			part.Size = size * scale
			local glow = part:FindFirstChild("Glow") -- bagian menyala (Tingkat III ke atas) dilas ke bola
			local weld = glow and glow:FindFirstChildOfClass("Weld")
			if weld then
				(glow :: BasePart).Size *= scale
				weld.C0 = weld.C0.Rotation + weld.C0.Position * scale
			end
		else
			part.Size = Vector3.one * diameter
		end
	else
		local sphere = Instance.new("Part")
		sphere.Shape = Enum.PartType.Ball
		sphere.Size = Vector3.one * diameter
		sphere.Color = profile.Ball.FallbackColor
		sphere.Material = profile.Ball.FallbackMaterial
		part = sphere
	end
	part.Name = "Cannonball"
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.CFrame = CFrame.new(origin) * baseRotation
	return part
end

-- Asap atau kabut: gumpalan lembut berputar acak yang mengembang lalu pudar. Dipakai di moncong (sekali) & jejak (Rate).
local function smokeEmitter(parent: Instance, cfg: PuffLook, spread: number): ParticleEmitter
	return Fx.emitter(parent, {
		Texture = Fx.Smoke,
		Color = cfg.Color,
		Lifetime = NumberRange.new(cfg.LifeMin, cfg.LifeMax),
		Speed = NumberRange.new(cfg.SpeedMin, cfg.SpeedMax),
		Drag = cfg.Drag,
		SpreadAngle = Vector2.new(spread, spread),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-CannonVfx.SmokeSpin, CannonVfx.SmokeSpin),
		Size = NumberSequence.new(cfg.SizeStart, cfg.SizeEnd),
		Transparency = NumberSequence.new(cfg.TransparencyStart, 1),
		LightEmission = 0,
		LightInfluence = 1,
	})
end

-- Percikan bara atau tetes air: garis kecil searah geraknya, jatuh oleh gravitasi.
local function sparksEmitter(parent: Instance, cfg: SparkLook, spread: number): ParticleEmitter
	return Fx.emitter(parent, {
		Texture = Fx.Spark,
		Color = cfg.Color,
		Lifetime = NumberRange.new(cfg.LifeMin, cfg.LifeMax),
		Speed = NumberRange.new(cfg.SpeedMin, cfg.SpeedMax),
		SpreadAngle = Vector2.new(spread, spread),
		Acceleration = Vector3.new(0, cfg.Gravity, 0),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Squash = NumberSequence.new(cfg.Squash),
		Size = NumberSequence.new(cfg.SizeStart, cfg.SizeEnd),
		Transparency = NumberSequence.new(0, 1),
		LightEmission = cfg.LightEmission,
		LightInfluence = 0.5,
	})
end

local function attachFlightVfx(part: BasePart, profile: Profile)
	local trailCfg = profile.Trail
	local offset = BallConfig.Radius * trailCfg.AttachmentRatio
	-- Attachment sejajar sumbu putar lokal (X) agar pita jejak tidak melintir saat bola berputar maju.
	local left = Instance.new("Attachment")
	left.Position = Vector3.new(offset, 0, 0)
	left.Parent = part
	local right = Instance.new("Attachment")
	right.Position = Vector3.new(-offset, 0, 0)
	right.Parent = part

	local trail = Instance.new("Trail")
	trail.Attachment0 = left
	trail.Attachment1 = right
	trail.Lifetime = trailCfg.Lifetime
	trail.Color = trailCfg.Color
	trail.Transparency = trailCfg.Transparency
	trail.WidthScale = trailCfg.WidthScale
	trail.LightEmission = trailCfg.LightEmission
	trail.LightInfluence = trailCfg.LightInfluence
	trail.FaceCamera = trailCfg.FaceCamera == true
	trail.Parent = part

	local scale = particleScale()
	local function run(emitter: ParticleEmitter, rate: number)
		emitter.Rate = rate * scale
		emitter.Enabled = true
	end
	run(smokeEmitter(part, profile.FlightSmoke, 180), profile.FlightSmoke.Rate)
	if profile.FlightMist then
		run(smokeEmitter(part, profile.FlightMist, 180), profile.FlightMist.Rate)
	end
	if profile.FlightSparks then
		run(sparksEmitter(part, profile.FlightSparks, 180), profile.FlightSparks.Rate)
	end
end

-- Cincin udara tipis yang mengembang tegak lurus arah tembakan (sisi depan part).
local function emitRing(part: BasePart, ringCfg: CannonVfxConfig.PressureRing)
	local ring = Instance.new("ParticleEmitter")
	ring.Enabled = false
	ring.EmissionDirection = Enum.NormalId.Front
	ring.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	ring.Texture = ringCfg.Texture
	ring.Color = ringCfg.Color
	ring.Lifetime = NumberRange.new(ringCfg.Life)
	ring.Speed = NumberRange.new(ringCfg.Speed)
	ring.SpreadAngle = Vector2.zero
	ring.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, ringCfg.SizeStart),
		NumberSequenceKeypoint.new(1, ringCfg.SizeEnd),
	})
	ring.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, ringCfg.TransparencyStart),
		NumberSequenceKeypoint.new(1, 1),
	})
	ring.LightEmission = ringCfg.LightEmission
	ring.LightInfluence = 0.8
	ring.Parent = part
	ring:Emit(1)
end

-- Satu letusan ke arah `direction`: di moncong, atau di titik kena (Profile.Impact).
local function emitBurst(origin: Vector3, direction: Vector3, muzzle: CannonVfxConfig.Burst)
	local lightCfg = muzzle.Light
	LightPool.flash(origin + direction * lightCfg.ForwardOffset, lightCfg.Level, lightCfg.Color, lightCfg.Duration)

	local part = anchorPart(CFrame.new(origin) * lookRotation(direction))
	local maxLife = muzzle.Smoke.LifeMax

	local flashCfg = muzzle.Flash
	local flash = Fx.emitter(part, {
		Texture = FLASH_TEXTURE,
		Color = flashCfg.Color,
		Lifetime = NumberRange.new(flashCfg.LifeMin, flashCfg.LifeMax),
		Speed = NumberRange.new(flashCfg.SpeedMin, flashCfg.SpeedMax),
		SpreadAngle = Vector2.new(flashCfg.Spread, flashCfg.Spread),
		Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new(flashCfg.SizeStart, flashCfg.SizeEnd),
		Transparency = NumberSequence.new(0.1, 1),
		LightEmission = flashCfg.LightEmission,
		LightInfluence = 0.35,
		ZOffset = FLASH_FRONT,
	})
	flash:Emit(scaledCount(flashCfg.Count))

	for _, cfg in { muzzle.Smoke, muzzle.Mist } do
		smokeEmitter(part, cfg, cfg.Spread):Emit(scaledCount(cfg.Count))
		maxLife = math.max(maxLife, cfg.LifeMax)
	end
	for _, cfg in { muzzle.Sparks, muzzle.Drops } do
		sparksEmitter(part, cfg, cfg.Spread):Emit(scaledCount(cfg.Count))
		maxLife = math.max(maxLife, cfg.LifeMax)
	end

	local ringCfg = muzzle.Ring
	if ringCfg then
		emitRing(part, ringCfg)
		maxLife = math.max(maxLife, ringCfg.Life)
	end

	Debris:AddItem(part, maxLife + CannonVfx.MuzzleCleanupPad)
end

local function emitImpact(position: Vector3, surface: string)
	local impact = CannonVfx.Impact
	local surfaceCfg = impact.Surfaces[surface] or impact.Surfaces.Water
	local part = anchorPart(CFrame.new(position))
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Color = surfaceCfg.Colors
	emitter.Lifetime = NumberRange.new(impact.LifeMin, impact.LifeMax)
	emitter.Speed = NumberRange.new(surfaceCfg.Speed * impact.SpeedMinScale, surfaceCfg.Speed)
	emitter.SpreadAngle = Vector2.new(impact.Spread, impact.Spread)
	emitter.Acceleration = Vector3.new(0, impact.Gravity, 0)
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, surfaceCfg.Size),
		NumberSequenceKeypoint.new(1, surfaceCfg.Size * impact.SizeEndScale),
	})
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.LightEmission = impact.LightEmission
	emitter.Parent = part
	emitter:Emit(scaledCount(surfaceCfg.Count))
	Debris:AddItem(part, impact.CleanupTime)

	if surfaceCfg.LightColor then
		LightPool.flash(position, impact.LightLevel, surfaceCfg.LightColor, impact.LightDuration)
	end
end

local function remove(id: number)
	local ball = balls[id]
	if ball then
		balls[id] = nil
		if ball.Lamp then
			ball.Lamp.stop()
		end
		ball.Part:Destroy()
	end
end

local function spawnBall(data: { [string]: any })
	local id = data.Id :: number
	remove(id)
	local origin = data.Origin :: Vector3
	local velocity = data.Velocity :: Vector3
	local direction = safeDirection(velocity)
	local baseRotation = lookRotation(direction)
	local profile = profileFor(data.CannonId)

	local part = createBallPart(profile, origin, baseRotation)
	attachFlightVfx(part, profile)
	part.Parent = folder

	local lampCfg = profile.Ball.Light
	local lampOffset = Vector3.new(0, if lampCfg then -lampCfg.Below else 0, 0)
	balls[id] = {
		Part = part,
		Origin = origin,
		Velocity = velocity,
		BaseRotation = baseRotation,
		SpinSpeed = profile.Ball.SpinSpeed,
		Start = time(),
		Rings = profile.FlightRing,
		RingsLeft = if profile.FlightRing then profile.FlightRing.Count else 0,
		NextRing = if profile.FlightRing then profile.FlightRing.FirstDelay else 0,
		Impact = profile.Impact,
		Lamp = if lampCfg then LightPool.hold(origin + lampOffset, lampCfg.Level, lampCfg.Color) else nil,
		LampOffset = lampOffset,
	}
	emitBurst(origin, direction, profile.Muzzle)
end

local function emitFogBurst(position: Vector3, faction: string, radius: number, duration: number)
	local drowned = faction == "Drowned"
	local fogColor = if drowned
		then ColorSequence.new(Color3.fromRGB(90, 180, 200), Color3.fromRGB(32, 58, 72))
		else ColorSequence.new(Color3.fromRGB(115, 205, 150), Color3.fromRGB(38, 62, 50))
	local glowColor = if drowned then Color3.fromRGB(85, 215, 245) else Color3.fromRGB(115, 240, 165)

	local part = anchorPart(CFrame.new(position + Vector3.new(0, 1.5, 0)))
	part.Size = Vector3.new(radius * 1.4, 2, radius * 1.4)

	local cloud = Fx.emitter(part, {
		Texture = Fx.Smoke,
		Color = fogColor,
		Lifetime = NumberRange.new(2.2, 3.6),
		Speed = NumberRange.new(3, 9),
		Drag = 2.5,
		SpreadAngle = Vector2.new(80, 80),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-35, 35),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 4),
			NumberSequenceKeypoint.new(0.35, 12),
			NumberSequenceKeypoint.new(1, 16),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.2, 0.25),
			NumberSequenceKeypoint.new(0.75, 0.35),
			NumberSequenceKeypoint.new(1, 1),
		}),
		LightEmission = 0.25,
	})
	cloud.EmissionDirection = Enum.NormalId.Top
	cloud.Rate = math.max(12, math.round(28 * particleScale()))
	cloud:Emit(scaledCount(22))

	local wisps = Fx.emitter(part, {
		Texture = FLASH_TEXTURE,
		Color = ColorSequence.new(glowColor, Color3.fromRGB(255, 255, 255)),
		Lifetime = NumberRange.new(0.7, 1.4),
		Speed = NumberRange.new(6, 16),
		Drag = 3,
		SpreadAngle = Vector2.new(75, 75),
		Size = NumberSequence.new(1.4, 0),
		Transparency = NumberSequence.new(0.1, 1),
		LightEmission = 1,
	})
	wisps.EmissionDirection = Enum.NormalId.Top
	wisps.Rate = math.max(6, math.round(14 * particleScale()))
	wisps:Emit(scaledCount(16))

	-- Setiap efek menyala menerangi sekitarnya (Combat_Feel_Rules 3).
	local lamp = LightPool.hold(position + Vector3.new(0, 4, 0), 3, glowColor)
	task.delay(duration, function()
		cloud.Enabled = false
		wisps.Enabled = false
		lamp.stop()
	end)
	Debris:AddItem(part, duration + 4)
end

local function onHit(data: { [string]: any })
	local ball = balls[data.Id]
	remove(data.Id :: number)
	emitImpact(data.Position :: Vector3, data.Surface :: string)
	if ball and ball.Impact then
		emitBurst(data.Position :: Vector3, Vector3.yAxis, ball.Impact)
	end
end

-- Cincin udara di belakang bola: dilepas di titik lewatnya bola, menghadap arah terbang saat itu.
local function updateRings(ball: Ball, position: Vector3, elapsed: number)
	local rings = ball.Rings
	if not rings or ball.RingsLeft <= 0 or elapsed < ball.NextRing then
		return
	end
	ball.RingsLeft -= 1
	ball.NextRing = elapsed + rings.Interval
	local direction = safeDirection(position - ball.Part.Position)
	local part = anchorPart(CFrame.new(position) * lookRotation(direction))
	emitRing(part, rings.Look)
	Debris:AddItem(part, rings.Look.Life + CannonVfx.MuzzleCleanupPad)
end

function CannonballController:Start()
	folder = Instance.new("Folder")
	folder.Name = "Cannonballs"
	folder.Parent = Workspace

	Net.event("CombatEvent").OnClientEvent:Connect(function(data: any)
		if type(data) ~= "table" then
			return
		end
		if data.Type == "Cannonball" then
			spawnBall(data)
		elseif data.Type == "CannonballHit" then
			onHit(data)
		elseif data.Type == "FogCannonBurst" and typeof(data.Position) == "Vector3" then
			emitFogBurst(
				data.Position,
				if type(data.Faction) == "string" then data.Faction else "Skeleton",
				if type(data.Radius) == "number" then data.Radius else 16,
				if type(data.Duration) == "number" then data.Duration else 6
			)
		end
	end)

	RunService.RenderStepped:Connect(function()
		local now = time()
		for id, ball in balls do
			local elapsed = now - ball.Start
			if elapsed > BallConfig.MaxFlightTime + CannonVfx.GraceTime then
				remove(id)
			else
				local position = Ballistics.positionAt(ball.Origin, ball.Velocity, elapsed)
				updateRings(ball, position, elapsed)
				if ball.Lamp then
					ball.Lamp.move(position + ball.LampOffset)
				end
				ball.Part.CFrame = CFrame.new(position)
					* ball.BaseRotation
					* CFrame.Angles(-elapsed * ball.SpinSpeed, 0, 0)
			end
		end
	end)
end

return CannonballController
