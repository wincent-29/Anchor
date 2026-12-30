--!strict
-- Suara & efek combo Cutlass (kontrak: Controllers/MoveEffectController). Angka: Config.Moves.Cutlass.Effects.
-- Desiran + sabit angin (Vfx/BladeArc) + jejak tipis di ujung bilah; sayatan & suara kena menunggu kabar server. Slash Dash punya efeknya sendiri (SkillRig).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local BladeArc = require(script.Parent.Parent.Vfx.BladeArc)
local ThrustWind = require(script.Parent.Parent.Vfx.ThrustWind)

local TRAIL_NAME = "SlashTrail"

local Set = (Config.Moves :: any).Cutlass
local Effects = Set.Effects
local LAST_MOVE: string = Set.Combo[#Set.Combo]

local Cutlass = {}

local function trail(context: any, on: boolean)
	local model: Instance? = context.Tool
	local blade = model and model:FindFirstChild("Blade")
	if not blade or not blade:IsA("BasePart") then
		return
	end
	local existing = blade:FindFirstChild(TRAIL_NAME) :: Trail?
	if not existing and on then
		local created = Fx.trail(blade, Effects.Trail.Info, Effects.Trail.Portion)
		created.Name = TRAIL_NAME
		existing = created
	end
	if existing then
		existing.Enabled = on
	end
end

local function sound(name: string, position: Vector3)
	local cues = Effects.Sounds[name]
	Fx.sound(position, cues[math.random(#cues)], Effects.Range, Effects.Pitch)
end

-- Tebasan naik mengangkat angin & debu dari kaki.
local function rise(context: any)
	local look, frame = Effects.Rise, context.Root.CFrame
	local from, aim = frame * look.Offset, frame:VectorToWorldSpace(look.Aim)
	BladeArc.lines(CFrame.lookAlong(from, aim), look.Lines, context.Calm)
	ThrustWind.wake(from, aim, look.Dust, context.Calm, { context.Character })
end

local cues: { [string]: { any } } = {}
for id, at in Effects.Times do
	cues[id] = {
		{
			At = at.Swish,
			Run = function(context: any)
				sound("Swish", context.Root.Position)
			end,
		},
		{
			At = at.On,
			Run = function(context: any)
				trail(context, true)
				BladeArc.play(context.Root, Effects.Arcs[id], context.Calm)
				if id == LAST_MOVE then
					rise(context)
				end
			end,
		},
		{
			At = at.Off,
			Run = function(context: any)
				trail(context, false)
			end,
		},
	}
end
Cutlass.Cues = cues

function Cutlass.Stop(context: any)
	trail(context, false)
end

-- Kilat badan, serpihan, dan suara bahan musuhnya: Controllers/HitFeedbackController.
function Cutlass.Hit(context: any, data: any)
	local last = data.MoveId == LAST_MOVE
	sound(if last then "LastHit" else "Hit", data.Position)
	local aim = context.Root.CFrame:VectorToWorldSpace(Effects.CutAim[data.MoveId])
	BladeArc.cut(data.Position, aim, if last then Effects.Cuts.Last else Effects.Cuts.Basic, context.Calm)
end

Cutlass.Images = BladeArc.Images
Cutlass.Assets = {} :: { string }
for _, list in Effects.Sounds do
	for _, cue in list do
		table.insert(Cutlass.Assets, cue.Asset)
	end
end

return Cutlass
