--!strict
-- Suara & efek Boarding Pike. Tusukan: selubung angin + cincin di ujung (Vfx/ThrustWind). Sapuan: sabit dua lapis.
-- Charge Forth: selubung besar, debu tebal di belakang, lampu di ujung tombak, lalu hentakan + gelombang kejut.
-- Kontrak: MoveEffectController; angka & suara: Config.Moves.BoardingPike.Effects.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)
local Shockwave = require(script.Parent.Parent.Vfx.Shockwave)
local SpatialAudio = require(script.Parent.Parent.SpatialAudio)
local ThrustWind = require(script.Parent.Parent.Vfx.ThrustWind)
local Config = require(ReplicatedStorage.Shared.Config)

local Set = (Config.Moves :: any).BoardingPike
local VfxConfig = Config.Vfx

local E = Set.Effects
local Times = E.Times
local HEAVY_MOVE = "LongThrust"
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

local function wake(context: any, name: string)
	local direction = context.State.Direction
	ThrustWind.wake(
		context.Root.Position,
		(UP * 0.35 - direction).Unit,
		E.Wakes[name],
		context.Calm,
		{ context.Character }
	)
end

-- Arah mata tombak saat ini.
local function aim(context: any): Vector3
	local part = blade(context)
	return if part then part.CFrame.LookVector else context.State.Direction
end

local function burst(context: any, name: string)
	ThrustWind.burst(tip(context), aim(context), E.Bursts[name], context.Calm)
end

-- Jejak & selubung angin di mata tombak berhenti, sisanya memudar sendiri.
local function calmBlade(context: any)
	local data = context.Data
	if data.Sheath then
		data.Sheath.stop()
		data.Sheath = nil
	end
	local trails: { Trail } = data.Trails or {}
	data.Trails = nil
	for _, trail in trails do
		trail.Enabled = false
		task.delay(trail.Lifetime, function()
			for _, item in { trail.Attachment0, trail.Attachment1, trail } :: { any } do
				item:Destroy()
			end
		end)
	end
end

local function stirBlade(context: any, name: string)
	calmBlade(context)
	local part = blade(context)
	if not part then
		return
	end
	local trails = {}
	for _, info in E.Trails[name] do
		local faint = if context.Calm then VfxConfig.Others.Transparency else 0
		local trail = Fx.trail(part, {
			Color = ColorSequence.new(E.Steel, info.Color),
			Transparency = NumberSequence.new(math.min(info.Transparency + faint, 1), 1),
			Lifetime = info.Lifetime,
			LightEmission = 0.15,
			WidthScale = NumberSequence.new(1, 0.2),
		}, info.Portion or 1)
		if info.Side then
			(trail.Attachment0 :: Attachment).Position = Vector3.new(info.Side, 0, 0);
			(trail.Attachment1 :: Attachment).Position = Vector3.new(-info.Side, 0, 0)
		end
		trail.Enabled = true
		table.insert(trails, trail)
	end
	context.Data.Trails = trails
	local sheath = E.Sheaths[name]
	if sheath then
		context.Data.Sheath = ThrustWind.sheath(part, sheath, context.Calm)
	end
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
	calmBlade(context)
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
	data.Running, data.NextWake, data.NextRing, data.NextStreak = true, 0, os.clock() + E.RingEvery, 0
	wake(context, "Launch")
	burst(context, "Launch")
	stirBlade(context, "Charge")
	local level = if context.Calm then E.RunLight.Level - 1 else E.RunLight.Level
	data.Lamp = LightPool.hold(tip(context) + UP * E.RunLight.Lift, level, E.Warm)
	data.Lamp.level(E.RunLight.Strength)
	if not context.Calm then
		CameraKick.fov(E.Fov.Degrees, E.Fov.Seconds)
	end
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

-- Pukulan biasa: desiran, jejak & angin menyala, semburan di ujung (tusukan saja), lalu padam.
local function strike(name: string): { any }
	local at = Times[name]
	local cues: { any } = {
		{
			At = at.Sound,
			Run = function(context: any)
				sound(context.Root.Position, pick(E.Thrust))
			end,
		},
		{
			At = at.On,
			Run = function(context: any)
				stirBlade(context, name)
			end,
		},
	}
	if at.Burst then
		table.insert(cues, {
			At = at.Burst,
			Run = function(context: any)
				burst(context, name)
				if name == HEAVY_MOVE then
					wake(context, "Step")
					shake(context, E.Shake.LongThrust)
				end
			end,
		})
	end
	table.insert(cues, { At = at.Off, Run = calmBlade })
	return cues
end

local charge = Times.Charge

return {
	Assets = Assets,
	Images = ThrustWind.Images,

	Cues = {
		Thrust = strike("Thrust"),
		Sweep = strike("Sweep"),
		LongThrust = strike("LongThrust"),
		ChargeForth = {
			{
				At = charge.Brace,
				Run = function(context: any)
					dust(context, context.Root.Position, E.SmallDust)
				end,
			},
			{ At = charge.Run, Run = launch },
			{
				At = charge.ShoveSound,
				Run = function(context: any)
					sound(tip(context), pick(E.Thrust))
				end,
			},
			{
				At = charge.Shove,
				Run = function(context: any)
					stopRush(context)
					burst(context, "Shove")
					local at = context.Root.Position + context.State.Direction * E.Shockwave.Ahead
					Shockwave.play(at, E.Shockwave.Radius, context.Calm, { context.Character })
				end,
			},
			{
				At = charge.Brake,
				Run = function(context: any)
					wake(context, "Brake")
				end,
			},
			{ At = charge.ShoveEnd, Run = stopRun },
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
		if now >= data.NextWake then
			data.NextWake = now + E.WakeEvery
			wake(context, "Run")
		end
		if now >= data.NextRing then
			data.NextRing = now + E.RingEvery
			burst(context, "Run")
		end
		if now >= data.NextStreak then
			data.NextStreak = now + E.StreakEvery
			ThrustWind.burst(tip(context), -context.State.Direction, E.RunStreaks, context.Calm)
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
		elseif data.MoveId == Set.Skill.Move and data.HitIndex == Set.Extra.ShoveHit then
			sound(position, E.Shove)
			impact(context, position, E.Sparks.Shove)
			shake(context, E.Shake.Shove)
		else
			sound(position, pick(E.Hit))
			local sparks = E.Sparks
			local count = if data.MoveId == Set.Skill.Move
				then sparks.Carry
				elseif data.MoveId == HEAVY_MOVE then sparks.Heavy
				else sparks.Basic
			Fx.sparks(position, -context.State.Direction, count, context.Calm)
			ThrustWind.burst(position, context.State.Direction, E.HitRing, context.Calm)
		end
	end,
}
