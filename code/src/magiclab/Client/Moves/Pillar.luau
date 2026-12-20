--!strict
-- Cursed Pillar: cahaya merah di tanah + garis hitam tegak -> pilar api kartun merah-hitam menjulang -> larut jadi ratusan kupu-kupu.

local Fx = require(script.Parent.Parent.Fx)
local Palette = require(script.Parent.Palette)
local View = require(script.Parent.Parent.View)
local C, S = Fx.C, Fx.S

local HEIGHT = 58
local UP = Vector3.yAxis

return function(ctx: any)
	local timeline, folder, beat = ctx.Timeline, ctx.Folder, ctx.Beat
	local ground = ctx.Target
	local floor = Fx.point(folder, ground + UP * 0.3)

	timeline:at(0.08, function()
		Fx.groundMark(folder, ground, 26, ctx.Texture.Glow, Palette.Red, beat.Fade, 0.6)
		Palette.ring(floor, Palette.Red, 30, 6, beat.Mark, true)
	end)
	timeline:at(beat.Mark, function()
		for index, layer in { { Palette.Red, 1.6, 1 }, { Palette.Black, 0.8, 0 } } :: { { any } } do
			local line = Fx.ribbon(folder, ground, ground + UP * HEIGHT * 1.4, layer[2], C(layer[1]), {
				LightEmission = layer[3],
				ZOffset = index,
				Brightness = 3,
			})
			Fx.fadeRibbon(line, beat.Erupt - beat.Mark + 0.08)
		end
		Palette.star(floor, Palette.Red, 24, 0.16)
		View.kick(-6)
	end)

	local base = Fx.point(folder, ground + UP, Vector3.new(9, 1, 9))
	local streams: { ParticleEmitter } = {}
	local function flame(
		preset: string,
		rate: number,
		color: ColorSequence,
		spread: number,
		size: number,
		speed: number,
		zOffset: number,
		emission: number
	)
		table.insert(
			streams,
			Fx.stream(base, preset, rate, {
				Color = color,
				LightEmission = emission,
				Brightness = if emission > 0 then 1.8 else 1,
				Speed = NumberRange.new(speed * 0.75, speed),
				SpreadAngle = Vector2.new(spread, spread),
				Lifetime = NumberRange.new(0.75, 1.05),
				Size = S(size * 0.7, size, size * 0.8),
				RotSpeed = NumberRange.new(-90, 90),
				ZOffset = zOffset,
			})
		)
	end
	timeline:at(beat.Erupt, function()
		View.flash(Palette.Red, 0.7, 0.12)
		View.shake(1.7, ground)
		View.kick(14)
		Palette.star(floor, Palette.Pink, 40, 0.2)
		Palette.ring(floor, Palette.Red, 6, 62, 0.6, true)
		Palette.dust(folder, ground, 28, 78, 9)
		Palette.shards(floor, 34, Palette.Red, 120, 4.5, 0.6)
		Fx.rocks(folder, ground, 46, 8, 64, 2, Palette.Rock)
		Fx.groundMark(folder, ground, 40, ctx.Texture.GroundCrack, Palette.White, beat.Fade + 0.4, 1.4)
		-- Lidah api datar: belakang hitam lebar, tengah merah, inti terang, sulur keriting di tepi
		flame("SmokePuff", 40, C(Palette.Black), 8, 18, 66, -2, 0)
		flame("SmokePuff", 46, C(Palette.Red, Palette.Red, Palette.DeepRed), 5, 14, 70, 1, 0)
		flame("SmokePuff", 20, C(Palette.Black), 5, 9, 72, 2, 0)
		flame("SmokeA", 22, C(Palette.Black), 9, 15, 58, 3, 0)
		flame("SmokeA", 16, C(Palette.Red), 8, 13, 64, 4, 0)
		flame("Glow", 70, C(Palette.Orange, Palette.Red), 14, 1, 95, 5, 1)
	end)
	timeline:every(beat.Erupt + 0.15, beat.Fade - 0.15, 0.22, function()
		Palette.ring(floor, Palette.Red, 8, 36, 0.5, true)
		Palette.dust(folder, ground, 5, 44, 6)
		local height = UP * (6 + math.random() * 30)
		Palette.butterflies(Fx.point(folder, ground + height, Vector3.new(26, 14, 26)), 5, 20, 3.2, 1.5)
		View.shake(0.55, ground)
	end)

	timeline:at(beat.Fade, function() -- pilar larut jadi kupu-kupu
		for _, stream in streams do
			stream.Enabled = false
		end
		for index = 0, 4 do
			local slice = Fx.point(folder, ground + UP * (6 + index * 11), Vector3.new(13, 11, 13))
			Palette.butterflies(slice, 34, 20, 1.3, 1.9)
			Fx.emit(slice, "Butterfly", 12, {
				Color = C(Palette.Black),
				LightEmission = 0,
				Speed = NumberRange.new(6, 20),
				Lifetime = NumberRange.new(0.9, 1.8),
				Size = S(0.4, 1.3, 0),
			})
		end
		Palette.glow(floor, Palette.Red, 30, 6, 0.4, 2)
		View.kick(5)
	end)
end
