--!strict
-- Cursed Orb: bintang -> bola energi magenta dengan dua cincin -> kolom asap hitam berujung keriting, retakan tanah.

local Fx = require(script.Parent.Parent.Fx)
local Palette = require(script.Parent.Palette)
local View = require(script.Parent.Parent.View)
local C, S = Fx.C, Fx.S

return function(ctx: any)
	local timeline, folder, beat = ctx.Timeline, ctx.Folder, ctx.Beat
	local ground = ctx.Target
	local core = Fx.point(folder, ground + Vector3.yAxis * 6)

	timeline:during(0, beat.Star, function(alpha) -- bara merah melesat dari ujung tongkat ke titik sasaran
		local here = ctx.Tip():Lerp(core.Position, math.max(0, alpha * 1.6 - 0.6))
		Palette.glow(Fx.point(folder, here), Palette.Magenta, 2 + alpha * 2, 0.5, 0.18, 3, 1)
	end)
	timeline:at(beat.Star, function()
		Palette.star(core, Palette.Pink, 34, 0.17)
		Palette.glow(core, Palette.Pink, 4, 18, 0.14, 4, 2)
		View.kick(-6)
	end)

	timeline:at(beat.Burst, function()
		View.flash(Palette.Magenta, 0.7, 0.1)
		View.shake(1.35, ground)
		View.kick(11)
		Fx.emit(core, "EnergyBurst", 3, {
			Color = C(Palette.White, Palette.Magenta, Palette.Red),
			Brightness = 4,
			Lifetime = NumberRange.new(0.5, 0.75),
			LightEmission = 0.5,
			Size = S(8, 25, 30),
			ZOffset = 4,
		})
		Palette.glow(core, Palette.Magenta, 36, 28, 0.5, 2, -2)
		Fx.emit(core, "SpikeBurst", 2, {
			Color = C(Palette.White, Palette.Magenta),
			Brightness = 3,
			Lifetime = NumberRange.new(0.12, 0.18),
			Size = S(16, 36),
			ZOffset = 3,
		})
		Palette.ring(core, Palette.Magenta, 6, 50, 0.6, true, 4)
		Palette.ring(core, Palette.Magenta, 8, 34, 0.75, false, 7)
		local tilted = Fx.point(folder, CFrame.new(core.Position) * CFrame.Angles(math.rad(28), 0, math.rad(24)))
		Palette.ring(tilted, Palette.Pink, 5, 42, 0.7, true, 4)
		Palette.cloud(core, 40, 56, 5.5, 0.9)
		Palette.shards(core, 30, Palette.Magenta, 100, 3.6, 0.45)
		Palette.dust(folder, ground, 24, 62, 9)
		Palette.butterflies(core, 24, 48, 1.4, 1.7)
		Fx.rocks(folder, ground, 44, 6, 50, 1.8, Palette.Rock)
		Fx.groundMark(folder, ground, 34, ctx.Texture.GroundCrack, Palette.White, 2.4, 1.5)
		Fx.groundMark(folder, ground, 40, ctx.Texture.Glow, Palette.Magenta, 0.2, 0.8)
	end)

	-- Kolom asap: gumpalan hitam naik beruntun, tepinya diisi sulur keriting dan bara
	local column = Fx.point(folder, ground + Vector3.yAxis * 2, Vector3.new(7, 2, 7))
	timeline:every(beat.Smoke - 0.15, beat.Smoke + 0.55, 0.07, function(alpha)
		local rise = NumberRange.new(26 + alpha * 12, 40 + alpha * 16)
		Fx.emit(column, "SmokePuff", 3, {
			Color = C(Palette.DeepRed, Palette.Black, Palette.Black),
			Speed = rise,
			SpreadAngle = Vector2.new(24, 24),
			Drag = 2.2,
			Lifetime = NumberRange.new(0.9, 1.5),
			Size = S(4, 10, 13),
			Transparency = S(0, 0.08, 0.5),
			ZOffset = 1,
		})
		Fx.emit(column, "SmokeA", 2, {
			Color = C(Palette.Black),
			Speed = rise,
			SpreadAngle = Vector2.new(30, 30),
			Drag = 2,
			Lifetime = NumberRange.new(0.8, 1.3),
			Size = S(5, 12, 15),
			RotSpeed = NumberRange.new(-60, 60),
			ZOffset = 2,
		})
		Fx.emit(column, "Glow", 5, {
			Color = C(Palette.Orange, Palette.Red),
			Brightness = 4,
			Speed = NumberRange.new(20, 55),
			SpreadAngle = Vector2.new(35, 35),
			Drag = 2,
			Lifetime = NumberRange.new(0.5, 1.1),
			Size = S(0.9, 0),
			ZOffset = 4,
		})
		View.shake(0.3, ground)
	end)
	timeline:at(beat.Smoke, function()
		Palette.butterflies(Fx.point(folder, ground + Vector3.yAxis * 9, Vector3.one * 16), 30, 18, 1.4, 1.9)
		Palette.dust(folder, ground, 12, 40, 8)
		Fx.rocks(folder, ground, 16, 8, 34, 1.4, Palette.Rock)
	end)
end
