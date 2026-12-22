--!strict
-- Suara & efek Boarding Pike. Tusukan: jejak tipis netral. Charge Forth: debu langkah, garis angin, jejak lebar, lampu
-- di ujung tombak, lalu hantaman. Kontrak: MoveEffectController; angka & suara: Config.Moves.BoardingPike.Effects.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)
local SpatialAudio = require(script.Parent.Parent.SpatialAudio)
local Set = (require(ReplicatedStorage.Shared.Config).Moves :: any).BoardingPike

local E = Set.Effects
local At = E.At
local UP = Vector3.yAxis

local function pick(list: { any }): any
	return list[math.random(#list)]
end

local function blade(context: any): BasePart?
	local part = context.Tool and context.Tool:FindFirstChild("Blade")
	return if part and part:IsA("BasePart") then part else nil
end

local function tip(context: any): Vector3
	local part = blade(context)
	return if part then part.CFrame:PointToWorldSpace(Vector3.new(0, 0, -part.Size.Z / 2)) else context.Root.Position
end

local function sound(position: Vector3, cue: any)
	Fx.sound(position, cue, E.SoundRange, E.PitchVariation)
end

local function dust(context: any, position: Vector3, info: any)
	Fx.dust(position, info.Count, info.Speed, info.Size, context.Calm, { context.Character })
end

local function dropTrail(context: any)
	local trail = context.Data.Trail
	if trail then
		context.Data.Trail = nil
		trail.Enabled = false
		task.delay(trail.Lifetime, function()
			for _, item in { trail.Attachment0, trail.Attachment1, trail } do
				item:Destroy()
			end
		end)
	end
end

local function startTrail(context: any, info: any, color: Color3)
	dropTrail(context)
	local part = blade(context)
	if not part then
		return
	end
	local trail = Fx.trail(part, {
		Color = ColorSequence.new(E.Steel, color),
		Transparency = NumberSequence.new(math.min(info.Transparency + (if context.Calm then 0.3 else 0), 1), 1),
		Lifetime = info.Lifetime,
		WidthScale = NumberSequence.new(1, 0.2),
	}, 1);
	(trail.Attachment0 :: Attachment).Position = Vector3.new(info.HalfWidth, 0, 0);
	(trail.Attachment1 :: Attachment).Position = Vector3.new(-info.HalfWidth, 0, 0)
	trail.Enabled = true
	context.Data.Trail = trail
end

local function stopRush(context: any)
	local rush = context.Data.Rush
	if rush then
		context.Data.Rush = nil
		TweenService:Create(rush.Player, TweenInfo.new(E.RushFade), { Volume = 0 }):Play()
		task.delay(E.RushFade, function()
			rush.Anchor:Destroy()
		end)
	end
end

local function stopRun(context: any)
	context.Data.Running = false
	stopRush(context)
	dropTrail(context)
	if context.Data.Lamp then
		context.Data.Lamp.stop()
		context.Data.Lamp = nil
	end
end

local function launch(context: any)
	local data = context.Data
	local anchor = Instance.new("Attachment")
	anchor.Name = "PikeRush"
	anchor.Parent = context.Root
	local player = SpatialAudio.sound(E.Rush, SpatialAudio.speaker(anchor, E.SoundRange))
	SpatialAudio.play(player, 0) -- nada tetap: langkahnya harus jatuh bersama kaki
	data.Rush = { Player = player, Anchor = anchor }
	data.Running, data.NextStep, data.NextStreak = true, os.clock() + E.StepDust.Every, 0
	dust(context, context.Root.Position, E.LaunchDust)
	startTrail(context, E.RunTrail, E.Warm)
	local level = if context.Calm then E.RunLight.Level - 1 else E.RunLight.Level
	data.Lamp = LightPool.hold(tip(context) + UP * E.RunLight.Lift, level, E.Warm)
	data.Lamp.level(E.RunLight.Strength)
	if not context.Calm then
		CameraKick.fov(E.Fov.Degrees, E.Fov.Seconds)
	end
end

local function streak(context: any)
	local direction = context.State.Direction
	Fx.burst(CFrame.lookAlong(tip(context), -direction), E.Streak.Count, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(E.Steel, E.Warm),
		Size = NumberSequence.new(0.35, 0),
		Squash = NumberSequence.new(2),
		Transparency = NumberSequence.new(0.45, 1),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Lifetime = NumberRange.new(0.12, 0.22),
		Speed = NumberRange.new(E.Streak.Speed * 0.6, E.Streak.Speed),
		SpreadAngle = Vector2.new(E.Streak.Spread, E.Streak.Spread),
		LightEmission = 0.2,
		LightInfluence = 0,
	}, context.Calm)
end

local function shake(context: any, studs: number)
	if not context.Calm then
		task.delay(E.Shake.Delay, CameraKick.shake, studs, E.Shake.Seconds)
	end
end

-- Hantaman besar: kilat, percikan, dan cap cahaya di tanah.
local function impact(context: any, position: Vector3, sparks: number)
	Fx.sparks(position, (context.State.Direction + UP * 0.5).Unit, sparks, context.Calm)
	Fx.flash(position + UP, E.HitLightLevel, E.Warm, context.Calm)
	local ground = Fx.ground(position, { context.Character })
	if ground then
		Fx.glow(ground, E.Glow.Size, E.Warm, E.Glow.Life, context.Calm)
	end
end

local Assets = { E.Rush.Asset, E.Shove.Asset }
for _, list in { E.Thrust, E.Hit } do
	for _, cue in list do
		table.insert(Assets, cue.Asset)
	end
end

return {
	Assets = Assets,

	Cues = {
		Thrust = {
			{
				At = At.ThrustSound,
				Run = function(context: any)
					sound(context.Root.Position, pick(E.Thrust))
				end,
			},
			{
				At = At.ThrustTrailOn,
				Run = function(context: any)
					startTrail(context, E.ThrustTrail, E.Steel)
				end,
			},
			{
				At = At.ThrustDust,
				Run = function(context: any)
					dust(context, context.Root.Position + context.State.Direction * 1.5, E.SmallDust)
				end,
			},
			{ At = At.ThrustTrailOff, Run = dropTrail },
		},
		ChargeForth = {
			{
				At = At.Brace,
				Run = function(context: any)
					dust(context, context.Root.Position, E.SmallDust)
				end,
			},
			{ At = At.Run, Run = launch },
			{
				At = At.ShoveSound,
				Run = function(context: any)
					sound(tip(context), pick(E.Thrust))
				end,
			},
			{ At = At.Shove, Run = stopRush },
			{ At = At.ShoveEnd, Run = stopRun },
			{
				At = At.Brake,
				Run = function(context: any)
					dust(context, context.Root.Position + context.State.Direction * 1.5, E.BrakeDust)
				end,
			},
		},
	},

	Update = function(context: any, _dt: number)
		local data = context.Data
		if not data.Running then
			return
		end
		local now = os.clock()
		if data.Lamp then
			data.Lamp.move(tip(context) + UP * E.RunLight.Lift)
		end
		if now >= data.NextStep then
			data.NextStep = now + E.StepDust.Every
			dust(context, context.Root.Position, E.StepDust)
		end
		if now >= data.NextStreak then
			data.NextStreak = now + E.Streak.Every
			streak(context)
		end
	end,

	Stop = stopRun,

	Hit = function(context: any, data: any)
		local position = data.Position
		if data.HitIndex == Set.Extra.WallHitIndex then
			sound(position, E.Shove)
			impact(context, position, E.Sparks.Wall)
			dust(context, position, E.WallDust)
			shake(context, E.Shake.Wall)
		elseif data.MoveId == "ChargeForth" and data.HitIndex == Set.Extra.ShoveHit then
			sound(position, E.Shove)
			impact(context, position, E.Sparks.Shove)
			shake(context, E.Shake.Shove)
		else
			sound(position, pick(E.Hit))
			local count = if data.MoveId == "Thrust" then E.Sparks.Thrust else E.Sparks.Carry
			Fx.sparks(position, -context.State.Direction, count, context.Calm)
		end
	end,
}
