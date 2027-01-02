--!strict
-- Suara & efek Blunderbuss (kontrak: Controllers/MoveEffectController). Semua angka: Config.Moves.Blunderbuss.Effects.
-- Tembakan & Powder Kick memakai motif yang sama (inti -> lidah api -> asap menggulung + butir yang menyebar);
-- jurusnya lebih besar, lampunya L3, dan ditambah bara, debu kaki yang terseret, serta dorongan kamera.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local GunFx = require(script.Parent.Parent.Vfx.GunFx)

local Effects = (Config.Moves :: any).Blunderbuss.Effects
local Times = Effects.Times
local Gun = GunFx.new(Effects)

local function dust(context: any, name: string)
	local info = Effects.Dust[name]
	Fx.dust(context.Root.Position, info.Count, info.Speed, info.Size, context.Calm, { context.Character })
end

local kick = {
	{
		At = Times.PowderKick.Dig,
		Run = function(context: any)
			dust(context, "Dig")
		end,
	},
	{ At = Times.PowderKick.Pan, Run = Gun.pan },
	{
		At = Times.PowderKick.Fire,
		Run = function(context: any)
			Gun.fire(context)
			dust(context, "Fire")
		end,
	},
	{ At = Times.PowderKick.Shake, Run = Gun.shake },
	{ At = Times.PowderKick.Wisp, Run = Gun.wisp },
	{
		At = Times.PowderKick.Land,
		Run = function(context: any)
			dust(context, "Land")
		end,
	},
}
for _, at in Times.PowderKick.Drag do
	table.insert(kick, {
		At = at,
		Run = function(context: any)
			dust(context, "Drag")
		end,
	})
end

return {
	Assets = Gun.Assets,

	Cues = {
		Shoot = {
			{ At = Times.Shoot.Pan, Run = Gun.pan },
			{ At = Times.Shoot.Fire, Run = Gun.fire },
			{ At = Times.Shoot.Shake, Run = Gun.shake },
			{ At = Times.Shoot.Wisp, Run = Gun.wisp },
			{ At = Times.Shoot.Reload, Run = Gun.reload },
		},
		PowderKick = kick,
	},

	Stop = Gun.Stop,
	Hit = Gun.Hit,
}
