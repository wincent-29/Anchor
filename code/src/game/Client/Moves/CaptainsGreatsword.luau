--!strict
-- Suara & efek Captain's Greatsword (kontrak: Controllers/MoveEffectController). Tebasan biasa sengaja sederhana supaya
-- bantingan Lion Leap jadi momen terbesar. Semua angka: Config.Moves.CaptainsGreatsword.Effects.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)

local Effects = (require(ReplicatedStorage.Shared.Config).Moves :: any).CaptainsGreatsword.Effects
local Beats = Effects.Beats
local Sounds = Effects.Sounds

local UP = Vector3.yAxis
local CRACK_LIFT = 0.05 -- retakan di atas permukaan (studs)
local CRACK_HOLD = 0.6 -- bagian umur retakan sebelum mulai memudar

local function play(context: any, cue: any, range: number?)
	Fx.sound(context.Root.Position, cue, range or Effects.SoundRange, Effects.PitchVariation)
end

local function pick(list: { any }): any
	return list[math.random(#list)]
end

local function dust(context: any, position: Vector3, look: any)
	Fx.dust(position, look.Count, look.Speed, look.Size, context.Calm, { context.Character })
end

local function bladeOf(context: any): BasePart?
	local blade = context.Tool and context.Tool:FindFirstChild("Blade")
	return if blade and blade:IsA("BasePart") then blade else nil
end

-- ===== Jejak & kilau bilah =====

local function endTrail(context: any)
	local data = context.Data
	local trail = data.Trail :: Trail?
	if trail then
		data.Trail = nil
		trail.Enabled = false
		for _, item in { trail :: Instance, trail.Attachment0 :: any, trail.Attachment1 :: any } do
			Debris:AddItem(item, trail.Lifetime + 0.1)
		end
	end
	if data.Lamp then
		data.Lamp.stop()
		data.Lamp = nil
	end
end

local function update(context: any)
	local look = Effects.Trails[context.State.Id]
	local data = context.Data
	local at = context.State.Time
	if not look or data.TrailDone then
		return
	end
	if at >= look.To then
		data.TrailDone = true
		endTrail(context)
		return
	end
	if at < look.From then
		return
	end
	local blade = bladeOf(context)
	if not blade then
		return
	end
	local tip = blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2)
	if not data.Trail then
		local transparency = look.Transparency
		if context.Calm then
			transparency = (1 + transparency) / 2
		end
		data.Trail = Fx.trail(blade, {
			Color = ColorSequence.new(Effects.TrailTip, Effects.TrailEnd),
			Transparency = NumberSequence.new(transparency, 1),
			Lifetime = look.Lifetime,
			LightEmission = Effects.TrailGlow,
			LightInfluence = 0.4,
			Enabled = true,
		}, look.Portion)
		if context.State.IsSkill and not context.Calm then
			local glint = Effects.BladeLight
			data.Lamp = LightPool.hold(tip.Position, glint.Level, glint.Color)
			data.Lamp.level(glint.Strength)
		end
	end
	if data.Lamp then
		data.Lamp.move(tip.Position)
	end
end

-- ===== Bantingan =====

-- Retakan menempel di permukaan yang terkena, jadi ikut bergerak bila itu dek kapal.
local function crack(context: any, point: Vector3, hit: RaycastResult)
	local slam = Effects.Slam
	local attachment = Instance.new("Attachment")
	attachment.Name = "Vfx"
	attachment.Parent = hit.Instance
	attachment.WorldCFrame = CFrame.lookAlong(point + hit.Normal * CRACK_LIFT, hit.Normal)
	Debris:AddItem(attachment, slam.CrackLife + 0.5)
	Fx.emitter(attachment, {
		Texture = slam.Crack,
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, slam.CrackSize * 0.7),
			NumberSequenceKeypoint.new(0.03, slam.CrackSize),
			NumberSequenceKeypoint.new(1, slam.CrackSize),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.05),
			NumberSequenceKeypoint.new(CRACK_HOLD, 0.15),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = NumberRange.new(slam.CrackLife),
		Speed = NumberRange.new(0.001),
		Rotation = NumberRange.new(0, 360),
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LockedToPart = true,
		LightInfluence = 1,
	}, context.Calm):Emit(1)
end

local function impact(context: any)
	local slam = Effects.Slam
	local calm = context.Calm
	local from = context.Root.Position + context.State.Direction * slam.Ahead + UP * slam.Probe
	play(context, Sounds.Slam, Effects.SlamRange)
	local point, hit = Fx.ground(from, { context.Character })
	if not point or not hit then
		return -- membanting di atas air / tepi: cukup suaranya
	end
	context.Data.Impact, context.Data.Surface = point, hit
	local tint = hit.Instance.Color:Lerp(slam.Dust, slam.DustBlend)
	Fx.flash(point + UP * slam.LightHeight, slam.LightLevel, slam.Color, calm, slam.LightLife)
	Fx.glow(point, slam.GlowSize, slam.Color, slam.GlowLife, calm)
	Fx.sparks(point + UP * 0.3, UP, slam.SparkCount, calm)
	crack(context, point, hit)
	-- Cincin debu: menyebar rata di permukaan ke segala arah.
	Fx.burst(CFrame.new(point + UP * 0.6), slam.RingCount, {
		Texture = Fx.Smoke,
		Color = ColorSequence.new(tint),
		Size = NumberSequence.new(slam.RingSize * 0.35, slam.RingSize),
		Transparency = NumberSequence.new(0.45, 1),
		Lifetime = NumberRange.new(0.45, 0.8),
		Speed = NumberRange.new(slam.RingSpeed * 0.7, slam.RingSpeed),
		SpreadAngle = Vector2.new(180, 4),
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-40, 40),
		Drag = 5,
		LightInfluence = 1,
	}, calm)
end

local function debris(context: any)
	local slam = Effects.Slam
	local point = context.Data.Impact :: Vector3?
	local hit = context.Data.Surface :: RaycastResult?
	if not point or not hit then
		return
	end
	local surface = hit.Instance.Color
	Fx.burst(CFrame.new(point), slam.PlumeCount, {
		Texture = Fx.Smoke,
		Color = ColorSequence.new(surface:Lerp(slam.Dust, slam.DustBlend)),
		Size = NumberSequence.new(slam.PlumeSize * 0.35, slam.PlumeSize),
		Transparency = NumberSequence.new(0.5, 1),
		Lifetime = NumberRange.new(0.7, 1.2),
		Speed = NumberRange.new(slam.PlumeSpeed * 0.4, slam.PlumeSpeed),
		SpreadAngle = Vector2.new(35, 35),
		EmissionDirection = Enum.NormalId.Top,
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-30, 30),
		Drag = 3.5,
		LightInfluence = 1,
	}, context.Calm)
	Fx.burst(CFrame.new(point), slam.ChunkCount, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(surface:Lerp(Color3.new(), 0.35)),
		Size = NumberSequence.new(slam.ChunkSize, slam.ChunkSize * 0.5),
		Transparency = NumberSequence.new(0, 0.2),
		Lifetime = NumberRange.new(0.45, 0.8),
		Speed = NumberRange.new(slam.ChunkSpeed * 0.5, slam.ChunkSpeed),
		SpreadAngle = Vector2.new(50, 50),
		EmissionDirection = Enum.NormalId.Top,
		Acceleration = Vector3.new(0, -70, 0),
		RotSpeed = NumberRange.new(-360, 360),
		LightEmission = 0,
		LightInfluence = 1,
	}, context.Calm)
end

local function shake(context: any)
	if not context.Calm then
		local slam = Effects.Slam
		CameraKick.shake(slam.Shake.Studs, slam.Shake.Time)
		CameraKick.fov(slam.Fov.Degrees, slam.Fov.Time)
	end
end

-- ===== Serangan biasa =====

local function swing(soundAt: number, stepAt: number): { any }
	return {
		{
			At = soundAt,
			Run = function(context: any)
				play(context, pick(Sounds.Swings))
			end,
		},
		{
			At = stepAt,
			Run = function(context: any)
				dust(context, context.Root.Position, Effects.Step)
			end,
		},
	}
end

local function chop(context: any)
	local look = Effects.Chop
	local from = context.Root.Position + context.State.Direction * look.Ahead
	play(context, { Asset = Sounds.Slam.Asset, Volume = look.Volume })
	dust(context, from, look)
	if not context.Calm then
		CameraKick.shake(look.Shake.Studs, look.Shake.Time)
	end
end

-- ===== Kena =====

local function onHit(context: any, data: any)
	local skill = context.State.IsSkill
	local away = data.Position - context.Root.Position
	local direction = if away.Magnitude > 0.1 then away.Unit else UP
	Fx.sparks(data.Position, direction, if skill then Effects.HitSparksSkill else Effects.HitSparks, context.Calm)
	-- Satu bunyi per hantaman: musuh yang kena bersamaan tidak menumpuk suara.
	local key = `Hit{data.HitIndex}`
	if context.Data[key] ~= context.State.Serial then
		context.Data[key] = context.State.Serial
		Fx.sound(data.Position, pick(Sounds.Hits), Effects.SoundRange, Effects.PitchVariation)
	end
end

local assets = { Sounds.Leap.Asset, Sounds.Fall.Asset, Sounds.Slam.Asset, Sounds.Drag.Asset }
for _, list in { Sounds.Swings, Sounds.Hits } do
	for _, cue in list do
		table.insert(assets, cue.Asset)
	end
end

return {
	Assets = assets,
	Images = { Effects.Slam.Crack },
	Cues = {
		Slash = swing(Beats.SlashSwing, Beats.SlashStep),
		Slash2 = swing(Beats.Slash2Swing, Beats.Slash2Step),
		Slash3 = {
			{
				At = Beats.Slash3Swing,
				Run = function(context: any)
					play(context, pick(Sounds.Swings))
				end,
			},
			{ At = Beats.Slash3Land, Run = chop },
		},
		Leap = {
			{
				At = Beats.LeapPush,
				Run = function(context: any)
					play(context, Sounds.Leap)
					dust(context, context.Root.Position, Effects.Push)
				end,
			},
			{
				At = Beats.LeapFall,
				Run = function(context: any)
					play(context, Sounds.Fall)
				end,
			},
			{ At = Beats.LeapLand, Run = impact },
			{ At = Beats.LeapShake, Run = shake },
			{ At = Beats.LeapDebris, Run = debris },
		},
		Sweep = {
			{
				At = Beats.SweepDrag,
				Run = function(context: any)
					play(context, Sounds.Drag)
				end,
			},
			{
				At = Beats.SweepSwing,
				Run = function(context: any)
					play(context, pick(Sounds.Swings))
				end,
			},
			{
				At = Beats.SweepDust,
				Run = function(context: any)
					local look = Effects.SweepDust
					local forward = context.State.Direction
					local side = forward:Cross(UP) * look.Side
					local center = context.Root.Position + forward * look.Ahead
					dust(context, center - side, look)
					dust(context, center + side, look)
				end,
			},
		},
	},
	Update = update,
	Stop = endTrail,
	Hit = onHit,
}
