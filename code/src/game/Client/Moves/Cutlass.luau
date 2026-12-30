--!strict
-- Suara & efek combo Cutlass (kontrak: Controllers/MoveEffectController). Angka: Config.Moves.Cutlass.Effects.
-- Desiran + jejak sabit bertekstur, sama dengan pukulan biasa Dual Dagger; suara kena menunggu kabar server. Slash Dash
-- punya efeknya sendiri (SkillRig).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local Warm = require(script.Parent.Parent.Vfx.Warm)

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
function Cutlass.Hit(_context: any, data: any)
	sound(if data.MoveId == LAST_MOVE then "LastHit" else "Hit", data.Position)
end

Cutlass.Images = { Config.Vfx.SlashArc }
Warm.images(Cutlass.Images)
Cutlass.Assets = {} :: { string }
for _, list in Effects.Sounds do
	for _, cue in list do
		table.insert(Cutlass.Assets, cue.Asset)
	end
end

return Cutlass
