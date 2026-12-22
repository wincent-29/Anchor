--!strict
-- Suara & efek Blunderbuss (kontrak: Controllers/MoveEffectController). Semua angka: Config.Moves.Blunderbuss.Effects.
-- Tembakan & Powder Kick memakai motif yang sama (inti -> lidah api -> asap menggulung + serpihan searah bidikan);
-- jurusnya lebih besar, lampunya L3, dan ditambah bara, debu kaki, serta dorongan kamera.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local SpatialAudio = require(script.Parent.Parent.SpatialAudio)

local RELOAD_CLEANUP = 3 -- dtk sampai titik suara isi ulang dihapus

local Effects = (Config.Moves :: any).Blunderbuss.Effects
local Times = Effects.Times

local function pick(name: string): any
	local cues = Effects.Sounds[name]
	return cues[math.random(#cues)]
end

local function aimOf(context: any): Vector3
	local aim = context.State.Aim
	return if aim.Magnitude > 0.5 then aim.Unit else context.State.Direction
end

-- Titik bernama di model senapan ("Muzzle", "Pan"); di depan badan bila model belum punya.
local function pointOf(context: any, name: string): Vector3
	local model: Instance? = context.Tool
	local point = model and model:FindFirstChild(name, true)
	if point and point:IsA("Attachment") then
		return point.WorldPosition
	end
	return context.Root.Position + aimOf(context) * Effects.MuzzleFallback
end

local function puff(context: any, name: string, point: string)
	local info = Effects[name]
	Fx.burst(CFrame.new(pointOf(context, point)), info.Count, info.Props, context.Calm)
end

local function dust(context: any, name: string)
	local info = Effects.Dust[name]
	Fx.dust(context.Root.Position, info.Count, info.Speed, info.Size, context.Calm, { context.Character })
end

local function fire(context: any)
	local shot = Effects.Shots[context.State.Id]
	local aim = aimOf(context)
	local muzzle = pointOf(context, "Muzzle")
	local cframe = CFrame.lookAlong(muzzle, aim)
	for _, layer in shot.Layers do
		Fx.burst(cframe, layer.Count, layer.Props, context.Calm)
	end
	local lamp = muzzle + aim * Effects.LightAhead + Vector3.new(0, Effects.LightLift, 0)
	Fx.flash(lamp, shot.Light, Effects.Color, context.Calm)
	local ground = Fx.ground(muzzle, { context.Character })
	if ground then
		Fx.glow(ground, shot.Glow.Size, Effects.Color, shot.Glow.Life, context.Calm)
	end
	Fx.sound(muzzle, pick(shot.Sound), shot.Range, Effects.Pitch)
	if shot.Fov and not context.Calm then
		CameraKick.fov(shot.Fov[1], shot.Fov[2])
	end
end

local function shake(context: any)
	if not context.Calm then
		local info = Effects.Shots[context.State.Id].Shake
		CameraKick.shake(info[1], info[2])
	end
end

-- Bunyi isi ulang menempel di badan & disimpan, supaya berhenti bila dipotong Powder Kick.
local function reload(context: any)
	local anchor = Instance.new("Attachment")
	anchor.Name = "Reload"
	anchor.Parent = context.Root
	Debris:AddItem(anchor, RELOAD_CLEANUP)
	local player = SpatialAudio.sound(pick("Reload"), SpatialAudio.speaker(anchor, Effects.ReloadRange))
	SpatialAudio.play(player, 0)
	context.Data.Reload = anchor
end

local function wisp(context: any)
	puff(context, "Wisp", "Muzzle")
end

local function pan(context: any)
	puff(context, "Pan", "Pan")
	Fx.flash(pointOf(context, "Pan"), 1, Effects.Color, context.Calm)
end

local assets: { string } = {}
for _, cues in Effects.Sounds do
	for _, cue in cues do
		table.insert(assets, cue.Asset)
	end
end

return {
	Assets = assets,

	Cues = {
		Shoot = {
			{ At = Times.Shoot.Pan, Run = pan },
			{ At = Times.Shoot.Fire, Run = fire },
			{ At = Times.Shoot.Shake, Run = shake },
			{ At = Times.Shoot.Wisp, Run = wisp },
			{ At = Times.Shoot.Reload, Run = reload },
		},
		PowderKick = {
			{
				At = Times.PowderKick.Dig,
				Run = function(context: any)
					dust(context, "Dig")
				end,
			},
			{ At = Times.PowderKick.Pan, Run = pan },
			{
				At = Times.PowderKick.Fire,
				Run = function(context: any)
					fire(context)
					dust(context, "Fire")
				end,
			},
			{ At = Times.PowderKick.Shake, Run = shake },
			{ At = Times.PowderKick.Wisp, Run = wisp },
			{
				At = Times.PowderKick.Land,
				Run = function(context: any)
					dust(context, "Land")
				end,
			},
		},
	},

	-- Lampu tembakan padam sendiri; yang bisa tertinggal hanya bunyi isi ulang.
	Stop = function(context: any)
		local anchor = context.Data.Reload
		if anchor then
			context.Data.Reload = nil
			anchor:Destroy()
		end
	end,

	Hit = function(context: any, data: any)
		local away = data.Position - context.Root.Position
		local direction = if away.Magnitude > 0.1 then -away.Unit else Vector3.yAxis
		Fx.sparks(data.Position, direction, Effects.HitSparks[data.MoveId] or 1, context.Calm)
		if data.Order <= Effects.HitSounds then
			Fx.sound(data.Position, pick("Hit"), Effects.HitRange, Effects.Pitch)
		end
	end,
}
