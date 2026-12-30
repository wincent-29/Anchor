--!strict
-- Suara & efek Dual Dagger (kontrak: Controllers/MoveEffectController). Semua angka: Config.Moves.DualDagger.Effects.
-- Pukulan biasa: jejak sabit tipis + percikan. Crosscut Vault: dua sabit silang bervolume, lampu L2 yang mengikuti bilah,
-- cahaya lantai, debu, bayangan di tanah selama salto. Pounce: dua jejak panjang sejajar + garis angin. Kilau di ujung
-- bilah menandai kesempatan menekan lagi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)
local SlashArc = require(script.Parent.Parent.Vfx.SlashArc)

local TRAIL_NAMES = { Basic = "DaggerTrail", Dash = "DaggerDashTrail" }

local Effects = (Config.Moves :: any).DualDagger.Effects
local Times = Effects.Times

local DualDagger = {}

type Side = "Right" | "Left"
type TrailKind = "Basic" | "Dash"
local BOTH: { Side } = { "Right", "Left" }

local function bladeOf(context: any, side: Side): BasePart?
	local model: Instance? = context.Tool
	if model and side == "Left" then
		model = model:FindFirstChild("OffHand")
	end
	local blade = model and model:FindFirstChild("Blade")
	return if blade and blade:IsA("BasePart") then blade else nil
end

local function tipOf(blade: BasePart): Vector3
	return (blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2)).Position
end

local function trails(context: any, kind: TrailKind, sides: { Side }, on: boolean)
	for _, side in sides do
		local blade = bladeOf(context, side)
		if not blade then
			continue
		end
		local name = TRAIL_NAMES[kind]
		local trail = blade:FindFirstChild(name) :: Trail?
		if not trail and on then
			local created = Fx.trail(blade, Effects.Trail[kind], Effects.Trail.Portion[kind])
			created.Name = name
			trail = created
		end
		if trail then
			trail.Enabled = on
		end
	end
end

local function sound(context: any, name: string, kind: "Basic" | "Skill", position: Vector3?)
	local cues = Effects.Sounds[name]
	Fx.sound(position or context.Root.Position, cues[math.random(#cues)], Effects.Range[kind], Effects.Pitch)
end

local function dust(context: any, name: string)
	local info = Effects.Dust[name]
	Fx.dust(context.Root.Position, info.Count, info.Speed, info.Size, context.Calm, { context.Character })
end

-- Garis sayatan tipis menghadap kamera, miring `tilt` derajat.
local function cut(context: any, position: Vector3, size: number, tilt: number)
	local info = Effects.Cut
	Fx.burst(CFrame.new(position), 1, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(info.Color),
		Size = NumberSequence.new(size, size * 0.6),
		Squash = NumberSequence.new(info.Squash),
		Transparency = NumberSequence.new(0.4, 1),
		Lifetime = NumberRange.new(info.Life),
		Speed = NumberRange.new(0),
		Rotation = NumberRange.new(tilt),
		LightEmission = 0.3,
		LightInfluence = 0,
	}, context.Calm)
end

local function glowGround(context: any, position: Vector3)
	local point = Fx.ground(position, { context.Character })
	if point then
		Fx.glow(point, Effects.Glow.Size, Effects.Glow.Color, Effects.Glow.Life, context.Calm)
	end
end

-- Titik tengah kedua ujung bilah: tempat lampu jurus.
local function lampPosition(context: any): Vector3
	local right, left = bladeOf(context, "Right"), bladeOf(context, "Left")
	local lift = Vector3.new(0, Effects.Light.Lift, 0)
	if right and left then
		return (right.Position + left.Position) / 2 + lift
	end
	return context.Root.Position + lift
end

local function lampOn(context: any)
	local level = Effects.Light.Level - (if context.Calm then Config.Vfx.Others.LevelDrop else 0)
	context.Data.Lamp = LightPool.hold(lampPosition(context), level, Effects.Light.Color)
end

local function lampOff(context: any)
	local lamp = context.Data.Lamp
	if lamp then
		context.Data.Lamp = nil
		lamp.stop()
	end
end

local function shake(context: any, name: string)
	if not context.Calm then
		local info = Effects.Shake[name]
		CameraKick.shake(info[1], info[2])
	end
end

-- Garis angin sejajar di sekitar badan, bergerak berlawanan dengan `direction`.
local function wind(context: any, name: string, direction: Vector3)
	local info = Effects.Wind[name]
	local facing = CFrame.lookAlong(context.Root.Position, -direction)
	for _ = 1, info.Count do
		local angle, away = math.random() * 2 * math.pi, info.Radius * (0.5 + math.random() / 2)
		local offset = CFrame.new(math.cos(angle) * away, math.sin(angle) * away, 0)
		Fx.burst(facing * offset, 1, {
			Texture = Fx.Spark,
			Color = Effects.Trail.Basic.Color,
			Size = NumberSequence.new(0.7, 0),
			Squash = NumberSequence.new(-2.8), -- negatif = memanjang searah geraknya
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			EmissionDirection = Enum.NormalId.Front,
			Transparency = NumberSequence.new(0.55, 1),
			Lifetime = NumberRange.new(info.Life * 0.5, info.Life),
			Speed = NumberRange.new(info.Speed * 0.6, info.Speed),
			SpreadAngle = Vector2.zero,
			LightInfluence = 1,
		}, context.Calm)
	end
end

local function glint(context: any)
	local info = Effects.Glint
	for _, side in BOTH do
		local blade = bladeOf(context, side)
		if blade then
			local at = tipOf(blade)
			Fx.burst(CFrame.new(at), 1, {
				Texture = Fx.Spark,
				Color = ColorSequence.new(info.Color),
				Size = NumberSequence.new({
					NumberSequenceKeypoint.new(0, info.Size * 0.3),
					NumberSequenceKeypoint.new(0.35, info.Size),
					NumberSequenceKeypoint.new(1, 0),
				}),
				Lifetime = NumberRange.new(info.Life),
				Speed = NumberRange.new(0),
				LightEmission = 0.3,
				LightInfluence = 0,
			}, context.Calm)
			Fx.flash(at, 1, info.Color, context.Calm, info.Life)
		end
	end
end

-- Dua sabit silang di depan dada. X sabit = arah sapuannya: kanan atas -> kiri bawah, lalu kebalikannya.
local function crossArcs(context: any)
	local look = Effects.Arc
	local direction: Vector3 = context.State.Direction
	local position = context.Root.Position + Vector3.new(0, look.Lift, 0) + direction * look.Ahead
	local facing, calm = CFrame.lookAlong(position, direction), context.Calm
	SlashArc.play(facing * CFrame.Angles(0, 0, math.rad(look.Tilt)), look, calm)
	task.delay(look.Delay, function()
		SlashArc.play(facing * CFrame.Angles(0, 0, math.rad(180 - look.Tilt)), look, calm)
	end)
end

local function shadowOff(context: any)
	local shadow = context.Data.Shadow
	if shadow then
		context.Data.Shadow = nil
		shadow:Destroy()
	end
end

-- Bayangan di tanah selama salto: tingginya hanya ada di animasi, jadi lompatannya terbaca dari sini.
local function shadowOn(context: any)
	local point = Fx.ground(context.Root.Position, { context.Character })
	if not point then
		return
	end
	local info, life = Effects.Shadow, Times.CrosscutVault.Land - Times.CrosscutVault.Leap
	local attachment = Fx.anchor(CFrame.new(point + Vector3.new(0, 0.06, 0)), life + 0.3)
	Fx.emitter(attachment, {
		Texture = info.Image,
		Color = ColorSequence.new(Color3.new()),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, info.Size),
			NumberSequenceKeypoint.new(0.5, info.Size * (1 - info.Shrink)),
			NumberSequenceKeypoint.new(1, info.Size),
		}),
		Transparency = NumberSequence.new(info.Transparency),
		Lifetime = NumberRange.new(life),
		Speed = NumberRange.new(0.01),
		EmissionDirection = Enum.NormalId.Top,
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LockedToPart = true,
		LightEmission = 0,
		LightInfluence = 1,
	}, context.Calm):Emit(1)
	context.Data.Shadow = attachment
end

local function slashCues(id: string, sides: { Side }): { any }
	local at = Times[id]
	return {
		{
			At = at.Swish,
			Run = function(context: any)
				sound(context, "Swish", "Basic")
			end,
		},
		{
			At = at.On,
			Run = function(context: any)
				trails(context, "Basic", sides, true)
			end,
		},
		{
			At = at.Off,
			Run = function(context: any)
				trails(context, "Basic", sides, false)
			end,
		},
	}
end

local vault, pounce = Times.CrosscutVault, Times.Pounce

DualDagger.Cues = {
	Slash1 = slashCues("Slash1", { "Right" }),
	Slash2 = slashCues("Slash2", { "Left" }),
	Slash3 = slashCues("Slash3", BOTH),
	CrosscutVault = {
		{
			At = vault.Swish,
			Run = function(context: any)
				sound(context, "Cross", "Skill")
			end,
		},
		{
			At = vault.On,
			Run = function(context: any)
				lampOn(context)
			end,
		},
		{ At = vault.Arc, Run = crossArcs },
		{
			At = vault.Hit,
			Run = function(context: any)
				local direction: Vector3 = context.State.Direction
				local center = context.Root.Position + direction * Effects.Cut.Ahead
				glowGround(context, center)
				Fx.sparks(center, direction, Effects.Sparks.Basic, context.Calm)
			end,
		},
		{
			At = vault.Off,
			Run = function(context: any)
				lampOff(context)
			end,
		},
		{
			At = vault.Shake,
			Run = function(context: any)
				shake(context, "Cross")
			end,
		},
		{
			At = vault.Leap,
			Run = function(context: any)
				sound(context, "Vault", "Skill")
				dust(context, "Leap")
				shadowOn(context)
				wind(context, "Vault", -context.State.Direction)
			end,
		},
		{
			At = vault.Land,
			Run = function(context: any)
				shadowOff(context)
				dust(context, "Land")
			end,
		},
		{ At = vault.Ready, Run = glint },
	},
	Pounce = {
		{
			At = pounce.Start,
			Run = function(context: any)
				sound(context, "Pounce", "Skill")
			end,
		},
		{
			At = pounce.Leap,
			Run = function(context: any)
				dust(context, "Dash")
				if not context.Calm then
					CameraKick.fov(Effects.Fov.Degrees, Effects.Fov.Time)
				end
			end,
		},
		{
			At = pounce.On,
			Run = function(context: any)
				trails(context, "Dash", BOTH, true)
				lampOn(context)
				wind(context, "Dash", context.State.Direction)
			end,
		},
		{
			At = pounce.Rip,
			Run = function(context: any)
				glowGround(context, context.Root.Position + context.State.Direction * Effects.Cut.Ahead)
			end,
		},
		{
			At = pounce.Shake,
			Run = function(context: any)
				shake(context, "Pounce")
			end,
		},
		{
			At = pounce.Off,
			Run = function(context: any)
				trails(context, "Dash", BOTH, false)
				lampOff(context)
			end,
		},
		{
			At = pounce.Skid,
			Run = function(context: any)
				dust(context, "Skid")
			end,
		},
	},
} :: { [string]: { any } }

function DualDagger.Update(context: any)
	local lamp = context.Data.Lamp
	if lamp then
		lamp.move(lampPosition(context))
	end
	local shadow = context.Data.Shadow
	if shadow and shadow.Parent then
		local point = Fx.ground(context.Root.Position, { context.Character })
		if point then
			shadow.WorldPosition = point + Vector3.new(0, 0.06, 0)
		end
	end
end

function DualDagger.Stop(context: any)
	trails(context, "Basic", BOTH, false)
	trails(context, "Dash", BOTH, false)
	lampOff(context)
	shadowOff(context)
end

function DualDagger.Hit(context: any, data: any)
	local skill = context.State.IsSkill
	local position: Vector3 = data.Position
	sound(context, if skill then "SkillHit" else "Hit", if skill then "Skill" else "Basic", position)
	local direction: Vector3 = context.State.Direction
	Fx.sparks(position, direction, if skill then Effects.Sparks.Skill else Effects.Sparks.Basic, context.Calm)
	if skill then
		local tilt = if data.Order % 2 == 0 then -Effects.Cut.Tilt else Effects.Cut.Tilt
		cut(context, position, Effects.Cut.HitSize, tilt)
		Fx.flash(position, Effects.Light.Level, Effects.Light.Color, context.Calm)
	end
end

DualDagger.Images = { Effects.Arc.Image, Effects.Shadow.Image }
SlashArc.warm(Effects.Arc)

DualDagger.Assets = {} :: { string }
for _, cues in Effects.Sounds do
	for _, cue in cues do
		table.insert(DualDagger.Assets, cue.Asset)
	end
end

return DualDagger
