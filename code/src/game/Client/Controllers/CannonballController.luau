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
local LightPool = require(script.Parent.Parent.Vfx.LightPool)

local BallConfig = Config.Combat.Cannonball
local CannonVfx = Config.CannonVfx
local VfxConfig = Config.Vfx

type Profile = CannonVfxConfig.Profile
type Ball = {
	Part: BasePart,
	Origin: Vector3,
	Velocity: Vector3,
	BaseRotation: CFrame,
	SpinSpeed: number,
	Start: number,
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
			part.Size = size * (diameter / maxAxis)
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
	trail.Parent = part

	local scale = particleScale()
	local smokeCfg = profile.FlightSmoke
	local smoke = Instance.new("ParticleEmitter")
	smoke.Color = smokeCfg.Color
	smoke.Rate = smokeCfg.Rate * scale
	smoke.Lifetime = NumberRange.new(smokeCfg.LifeMin, smokeCfg.LifeMax)
	smoke.Speed = NumberRange.new(smokeCfg.SpeedMin, smokeCfg.SpeedMax)
	smoke.Drag = smokeCfg.Drag
	smoke.SpreadAngle = Vector2.new(180, 180)
	smoke.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, smokeCfg.SizeStart),
		NumberSequenceKeypoint.new(1, smokeCfg.SizeEnd),
	})
	smoke.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, smokeCfg.TransparencyStart),
		NumberSequenceKeypoint.new(1, 1),
	})
	smoke.LightEmission = 0
	smoke.LightInfluence = 1
	smoke.Parent = part

	local sparksCfg = profile.FlightSparks
	if sparksCfg then
		local sparks = Instance.new("ParticleEmitter")
		sparks.Color = sparksCfg.Color
		sparks.Rate = sparksCfg.Rate * scale
		sparks.Lifetime = NumberRange.new(sparksCfg.LifeMin, sparksCfg.LifeMax)
		sparks.Speed = NumberRange.new(sparksCfg.SpeedMin, sparksCfg.SpeedMax)
		sparks.SpreadAngle = Vector2.new(180, 180)
		sparks.Acceleration = Vector3.new(0, sparksCfg.Gravity, 0)
		sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
		sparks.Squash = NumberSequence.new(sparksCfg.Squash)
		sparks.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, sparksCfg.SizeStart),
			NumberSequenceKeypoint.new(1, sparksCfg.SizeEnd),
		})
		sparks.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(1, 1),
		})
		sparks.LightEmission = sparksCfg.LightEmission
		sparks.LightInfluence = 0.5
		sparks.Parent = part
	end
end

local function emitMuzzle(origin: Vector3, direction: Vector3, profile: Profile)
	local muzzle = profile.Muzzle
	local lightCfg = muzzle.Light
	LightPool.flash(origin + direction * lightCfg.ForwardOffset, lightCfg.Level, lightCfg.Color, lightCfg.Duration)

	local part = anchorPart(CFrame.new(origin) * lookRotation(direction))
	local maxLife = muzzle.Smoke.LifeMax

	local flashCfg = muzzle.Flash
	local flash = Instance.new("ParticleEmitter")
	flash.Enabled = false
	flash.EmissionDirection = Enum.NormalId.Front
	flash.Color = flashCfg.Color
	flash.Lifetime = NumberRange.new(flashCfg.LifeMin, flashCfg.LifeMax)
	flash.Speed = NumberRange.new(flashCfg.SpeedMin, flashCfg.SpeedMax)
	flash.SpreadAngle = Vector2.new(flashCfg.Spread, flashCfg.Spread)
	flash.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, flashCfg.SizeStart),
		NumberSequenceKeypoint.new(1, flashCfg.SizeEnd),
	})
	flash.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.1),
		NumberSequenceKeypoint.new(1, 1),
	})
	flash.LightEmission = flashCfg.LightEmission
	flash.LightInfluence = 0.35
	flash.Parent = part
	flash:Emit(scaledCount(flashCfg.Count))

	local smokeCfg = muzzle.Smoke
	local smoke = Instance.new("ParticleEmitter")
	smoke.Enabled = false
	smoke.EmissionDirection = Enum.NormalId.Front
	smoke.Color = smokeCfg.Color
	smoke.Lifetime = NumberRange.new(smokeCfg.LifeMin, smokeCfg.LifeMax)
	smoke.Speed = NumberRange.new(smokeCfg.SpeedMin, smokeCfg.SpeedMax)
	smoke.SpreadAngle = Vector2.new(smokeCfg.Spread, smokeCfg.Spread)
	smoke.Drag = smokeCfg.Drag
	smoke.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, smokeCfg.SizeStart),
		NumberSequenceKeypoint.new(1, smokeCfg.SizeEnd),
	})
	smoke.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, smokeCfg.TransparencyStart),
		NumberSequenceKeypoint.new(1, 1),
	})
	smoke.LightEmission = 0
	smoke.LightInfluence = 1
	smoke.Parent = part
	smoke:Emit(scaledCount(smokeCfg.Count))

	local sparksCfg = muzzle.Sparks
	local sparks = Instance.new("ParticleEmitter")
	sparks.Enabled = false
	sparks.EmissionDirection = Enum.NormalId.Front
	sparks.Color = sparksCfg.Color
	sparks.Lifetime = NumberRange.new(sparksCfg.LifeMin, sparksCfg.LifeMax)
	sparks.Speed = NumberRange.new(sparksCfg.SpeedMin, sparksCfg.SpeedMax)
	sparks.SpreadAngle = Vector2.new(sparksCfg.Spread, sparksCfg.Spread)
	sparks.Acceleration = Vector3.new(0, sparksCfg.Gravity, 0)
	sparks.Orientation = Enum.ParticleOrientation.VelocityParallel
	sparks.Squash = NumberSequence.new(sparksCfg.Squash)
	sparks.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, sparksCfg.SizeStart),
		NumberSequenceKeypoint.new(1, sparksCfg.SizeEnd),
	})
	sparks.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	sparks.LightEmission = sparksCfg.LightEmission
	sparks.LightInfluence = 0.5
	sparks.Parent = part
	sparks:Emit(scaledCount(sparksCfg.Count))
	maxLife = math.max(maxLife, sparksCfg.LifeMax)

	local ringCfg = muzzle.Ring
	if ringCfg then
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

	balls[id] = {
		Part = part,
		Origin = origin,
		Velocity = velocity,
		BaseRotation = baseRotation,
		SpinSpeed = profile.Ball.SpinSpeed,
		Start = time(),
	}
	emitMuzzle(origin, direction, profile)
end

local function onHit(data: { [string]: any })
	remove(data.Id :: number)
	emitImpact(data.Position :: Vector3, data.Surface :: string)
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
				ball.Part.CFrame = CFrame.new(position)
					* ball.BaseRotation
					* CFrame.Angles(-elapsed * ball.SpinSpeed, 0, 0)
			end
		end
	end)
end

return CannonballController
