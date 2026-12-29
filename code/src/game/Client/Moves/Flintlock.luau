--!strict
-- Suara & efek Flintlock (kontrak: Controllers/MoveEffectController). Isinya Vfx/GunFx; angka: Config.Moves.Flintlock.Effects.
-- Ricochet Shot: kilau di moncong saat membidik, letusan lebih besar, lalu garis + percikan + denging tiap pantulan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local GunFx = require(script.Parent.Parent.Vfx.GunFx)

local Effects = (Config.Moves :: any).Flintlock.Effects
local Times = Effects.Times
local Gun = GunFx.new(Effects)

local function hit(context: any, data: any)
	Gun.Hit(context, data)
	if not data.From then
		return
	end
	local info = Effects.Bounce
	local cues = Effects.Sounds.Ping
	Fx.tracer(data.From, data.Position, info.Width, info.Life)
	Fx.sparks(data.From, (data.Position - data.From).Unit, info.Sparks, context.Calm)
	Fx.flash(data.From, info.Light, Effects.Color, context.Calm)
	Fx.flash(data.Position, info.Light, Effects.Color, context.Calm)
	Fx.sound(data.From, cues[math.random(#cues)], Effects.HitRange, Effects.Pitch)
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
		RicochetShot = {
			{ At = Times.RicochetShot.Ready, Run = Gun.ready },
			{ At = Times.RicochetShot.Glint, Run = Gun.glint },
			{ At = Times.RicochetShot.Pan, Run = Gun.pan },
			{ At = Times.RicochetShot.Fire, Run = Gun.fire },
			{ At = Times.RicochetShot.Shake, Run = Gun.shake },
			{ At = Times.RicochetShot.Wisp, Run = Gun.wisp },
		},
	},
	Stop = Gun.Stop,
	Hit = hit,
}
