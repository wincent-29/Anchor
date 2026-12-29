--!strict
-- Suara & efek Flintlock (kontrak: Controllers/MoveEffectController). Isinya Vfx/GunFx; angka: Config.Moves.Flintlock.Effects.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local GunFx = require(script.Parent.Parent.Vfx.GunFx)

local Effects = (Config.Moves :: any).Flintlock.Effects
local Times = Effects.Times.Shoot
local Gun = GunFx.new(Effects)

return {
	Assets = Gun.Assets,
	Cues = {
		Shoot = {
			{ At = Times.Pan, Run = Gun.pan },
			{ At = Times.Fire, Run = Gun.fire },
			{ At = Times.Shake, Run = Gun.shake },
			{ At = Times.Wisp, Run = Gun.wisp },
			{ At = Times.Reload, Run = Gun.reload },
		},
	},
	Stop = Gun.Stop,
	Hit = Gun.Hit,
}
