--!strict
-- Suara & efek Boarding Axe (kontrak: Controllers/MoveEffectController). Semua angka: Config.Moves.BoardingAxe.Effects.
-- Pukulan biasa: jejak baja tipis + percikan. Cleave Down: cahaya tumbuh selama kapak diangkat, kilau di mata kapak
-- (tanda terakhir), lalu jejak hangat, garis tegak di sasaran, dan gelombang kejut (Vfx/Shockwave) sebesar radius damage-nya.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)
local Shockwave = require(script.Parent.Parent.Vfx.Shockwave)

type Kind = "Basic" | "Heavy" | "Skill"

local TRAIL_NAMES = { Basic = "AxeTrail", Heavy = "AxeHeavyTrail", Skill = "AxeSkillTrail" }
local HEAVY_MOVE = "Swing3"

local Moves = (Config.Moves :: any).BoardingAxe
local Effects = Moves.Effects
local Times = Effects.Times
local SPLASH = 2 -- urutan Hit guncangan di Moves.CleaveDown.Hits

local BoardingAxe = {}

local function bladeOf(context: any): BasePart?
	local model: Instance? = context.Tool
	local blade = model and model:FindFirstChild("Blade")
	return if blade and blade:IsA("BasePart") then blade else nil
end

local function bladePosition(context: any): Vector3
	local blade = bladeOf(context)
	return if blade then blade.Position else context.Root.Position + context.State.Direction
end

local function trail(context: any, kind: Kind, on: boolean)
	local blade = bladeOf(context)
	if not blade then
		return
	end
	local name = TRAIL_NAMES[kind]
	local existing = blade:FindFirstChild(name) :: Trail?
	if not existing and on then
		local created = Fx.trail(blade, Effects.Trail[kind], Effects.Trail.Portion)
		created.Name = name
		existing = created
	end
	if existing then
		existing.Enabled = on
	end
end

local function sound(context: any, name: string, range: number, position: Vector3?)
	local cues = Effects.Sounds[name]
	Fx.sound(position or context.Root.Position, cues[math.random(#cues)], range, Effects.Pitch)
end

local function dust(context: any, name: string, position: Vector3)
	local info = Effects.Dust[name]
	Fx.dust(position, info.Count, info.Speed, info.Size, context.Calm, { context.Character })
end

local function shake(context: any, name: string)
	if not context.Calm then
		local info = Effects.Shake[name]
		CameraKick.shake(info[1], info[2])
	end
end

local function lampPosition(context: any): Vector3
	return bladePosition(context) + Vector3.new(0, Effects.Light.Lift, 0)
end

local function lampOff(context: any)
	local lamp = context.Data.Lamp
	if lamp then
		context.Data.Lamp = nil
		lamp.stop()
	end
end

-- Kilau pendek di mata kapak.
local function glint(context: any)
	local info = Effects.Glint
	local at = bladePosition(context)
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

-- Garis bacokan tegak di titik kena.
local function cut(context: any, position: Vector3)
	local info = Effects.Cut
	Fx.burst(CFrame.new(position), 1, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(info.Color),
		Size = NumberSequence.new(info.Size, info.Size * 0.6),
		Squash = NumberSequence.new(info.Squash),
		Transparency = NumberSequence.new(0.4, 1),
		Lifetime = NumberRange.new(info.Life),
		Speed = NumberRange.new(0),
		LightEmission = 0.3,
		LightInfluence = 0,
	}, context.Calm)
end

local function embers(context: any, position: Vector3)
	local info = Effects.Embers
	Fx.burst(CFrame.new(position), info.Count, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(info.Color),
		Size = NumberSequence.new(info.Size, 0),
		Lifetime = NumberRange.new(info.Life * 0.5, info.Life),
		Speed = NumberRange.new(info.Speed * 0.4, info.Speed),
		SpreadAngle = Vector2.new(70, 70),
		EmissionDirection = Enum.NormalId.Top,
		Acceleration = Vector3.new(0, -40, 0),
		Drag = 2,
		LightEmission = 0.3,
		LightInfluence = 0,
	}, context.Calm)
end

local function swing(id: string, kind: Kind): { any }
	local at = Times[id]
	return {
		{
			At = at.Swish,
			Run = function(context: any)
				sound(context, id, Effects.Range.Basic)
			end,
		},
		{
			At = at.On,
			Run = function(context: any)
				trail(context, kind, true)
			end,
		},
		{
			At = at.Off,
			Run = function(context: any)
				trail(context, kind, false)
			end,
		},
	}
end

local heavy = swing(HEAVY_MOVE, "Heavy")
table.insert(heavy, {
	At = Times.Swing3.Dust,
	Run = function(context: any)
		dust(context, "Step", context.Root.Position)
	end,
})
table.insert(heavy, {
	At = Times.Swing3.Shake,
	Run = function(context: any)
		shake(context, HEAVY_MOVE)
	end,
})

local cleave = Times.CleaveDown

BoardingAxe.Cues = {
	Swing1 = swing("Swing1", "Basic"),
	Swing2 = swing("Swing2", "Basic"),
	Swing3 = heavy,
	CleaveDown = {
		{
			At = cleave.Lift,
			Run = function(context: any)
				sound(context, "Lift", Effects.Range.Skill)
			end,
		},
		{
			At = cleave.Lamp,
			Run = function(context: any)
				local level = Effects.Light.Level - (if context.Calm then Config.Vfx.Others.LevelDrop else 0)
				local lamp = LightPool.hold(lampPosition(context), level, Effects.Light.Color)
				lamp.level(0)
				context.Data.Lamp = lamp
			end,
		},
		{ At = cleave.Glint, Run = glint },
		{
			At = cleave.Swish,
			Run = function(context: any)
				sound(context, "Cleave", Effects.Range.Skill)
			end,
		},
		{
			At = cleave.Release,
			Run = function(context: any)
				if not context.Calm then
					CameraKick.fov(Effects.Fov.Degrees, Effects.Fov.Time)
				end
			end,
		},
		{
			At = cleave.On,
			Run = function(context: any)
				trail(context, "Skill", true)
			end,
		},
		{
			At = cleave.Land,
			Run = function(context: any)
				-- Titik & radius sama persis dengan damage di MoveHitService.
				local splash = Moves.Moves.CleaveDown.Hits[SPLASH]
				local at = context.Root.Position + context.State.Direction * splash.Ahead
				sound(context, "Slam", Effects.Range.Skill, at)
				Shockwave.play(at, splash.RangeByTier[context.State.Tier], context.Calm, { context.Character })
			end,
		},
		{
			At = cleave.Off,
			Run = function(context: any)
				trail(context, "Skill", false)
				lampOff(context)
			end,
		},
		{
			At = cleave.Shake,
			Run = function(context: any)
				shake(context, "CleaveDown")
			end,
		},
	},
} :: { [string]: { any } }

-- Lampu tumbuh selama kapak diangkat, meredup sekejap sebelum dilepas, lalu penuh saat jatuh.
function BoardingAxe.Update(context: any)
	local lamp = context.Data.Lamp
	if not lamp then
		return
	end
	local at: number = context.State.Time
	local light = Effects.Light
	lamp.move(lampPosition(context))
	if at >= cleave.On then
		lamp.level(1)
	elseif at >= cleave.Release then
		lamp.level(light.Dip)
	else
		lamp.level(light.Charge * math.clamp((at - cleave.Lamp) / (cleave.Release - cleave.Lamp), 0, 1))
	end
end

function BoardingAxe.Stop(context: any)
	trail(context, "Basic", false)
	trail(context, "Heavy", false)
	trail(context, "Skill", false)
	lampOff(context)
end

function BoardingAxe.Hit(context: any, data: any)
	local position: Vector3 = data.Position
	local direction: Vector3 = context.State.Direction
	if data.MoveId ~= Moves.Skill.Move then
		local strong = data.MoveId == HEAVY_MOVE
		sound(context, if strong then "HeavyHit" else "Hit", Effects.Range.Basic, position)
		Fx.sparks(position, direction, if strong then Effects.Sparks.Heavy else Effects.Sparks.Basic, context.Calm)
		return
	end
	if data.HitIndex == SPLASH then
		local heard = (context.Data.Splashed or 0) + 1
		context.Data.Splashed = heard
		if heard <= Effects.SplashSounds then
			sound(context, "Hit", Effects.Range.Basic, position)
		end
		Fx.sparks(position, Vector3.yAxis, Effects.Sparks.Heavy, context.Calm)
		return
	end
	sound(context, "CleaveHit", Effects.Range.Skill, position)
	Fx.sparks(position, direction, Effects.Sparks.Skill, context.Calm)
	Fx.flash(position, Effects.Light.Level, Effects.Light.Color, context.Calm)
	cut(context, position)
	embers(context, position)
	-- Mastery: skill terisi lagi, mata kapak berkilau sekali lagi.
	if data.Killed and context.State.Tier >= Moves.Extra.RefillTier then
		glint(context)
	end
end

BoardingAxe.Images = Shockwave.Images
BoardingAxe.Assets = {} :: { string }
for _, cues in Effects.Sounds do
	for _, cue in cues do
		table.insert(BoardingAxe.Assets, cue.Asset)
	end
end

return BoardingAxe
