--!strict
-- Butterfly Burst: aura dihisap ke badan -> kilat merah muda + kupu-kupu -> ledakan merah-hitam di sekeliling pemain.

local Fx = require(script.Parent.Parent.Fx)
local Palette = require(script.Parent.Palette)
local View = require(script.Parent.Parent.View)
local C, S = Fx.C, Fx.S

return function(ctx: any)
	local timeline, folder, beat = ctx.Timeline, ctx.Folder, ctx.Beat
	local ground = ctx.Origin
	local core = Fx.point(folder, ground + Vector3.yAxis * 3.2)

	timeline:at(0, function()
		local inward = Fx.stream(Fx.point(folder, core.CFrame, Vector3.one * 16), "Shard", 90, {
			Shape = Enum.ParticleEmitterShape.Sphere,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
			ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
			Color = C(Palette.Magenta),
			Brightness = 3,
			Speed = NumberRange.new(26, 34),
			Lifetime = NumberRange.new(0.2, 0.28),
			Size = S(1.6, 0.4),
			SpreadAngle = Vector2.zero,
		})
		task.delay(beat.Flash - 0.05, function()
			inward.Enabled = false
		end)
		Palette.glow(core, Palette.Red, 1, 12, beat.Flash, 1.5)
	end)

	timeline:at(beat.Flash, function()
		Palette.star(core, Palette.Pink, 26, 0.2)
		Palette.glow(core, Palette.Pink, 22, 8, 0.28, 4, 3)
		for layer, color in { Palette.Red, Palette.White } do -- garis cahaya mendatar
			local side = ctx.Direction:Cross(Vector3.yAxis) * 22
			local streak = Fx.ribbon(folder, core.Position - side, core.Position + side, 3.4 / layer, C(color), {
				Texture = ctx.Texture.BrushStreak,
				Transparency = S(1, 0.1, 1),
				Brightness = 4,
				ZOffset = layer,
			})
			Fx.fadeRibbon(streak, 0.32)
		end
		for index, color in { Palette.Black, Palette.Red } do
			Fx.emit(core, "Wisp", 7, {
				Color = C(color),
				LightEmission = if index == 2 then 0.6 else 0,
				Lifetime = NumberRange.new(0.35, 0.6),
				Size = S(5, 13, 17),
				Transparency = S(0, 0.1, 1),
				ZOffset = index,
			})
		end
		Palette.butterflies(core, 34, 34, 1.5, 1.6)
		Palette.ring(core, Palette.Magenta, 2, 20, 0.35, true)
		View.shake(0.45, ground)
		View.kick(-5)
	end)

	-- Jeda menghisap: pusaran makin rapat sebelum meledak
	timeline:every(beat.Flash + 0.1, beat.Blast - 0.12, 0.09, function(alpha)
		local size = 15 - alpha * 7
		Fx.emit(core, "Wisp", 2, {
			Color = C(if math.random() < 0.5 then Palette.Black else Palette.Red),
			RotSpeed = NumberRange.new(-620, -460),
			Lifetime = NumberRange.new(0.28),
			Size = S(size, size * 0.4),
			Transparency = S(0.6, 0, 0.4),
			ZOffset = 1,
		})
		Palette.glow(core, Palette.Magenta, 5 + alpha * 9, 3, 0.16, 1.5 + alpha * 3, 2)
		View.shake(0.12 + alpha * 0.25, ground)
	end)

	timeline:at(beat.Blast, function()
		local red, deep, black = Palette.Red, Palette.DeepRed, Palette.Black
		View.flash(Palette.Pink, 0.6, 0.12)
		View.shake(1.5, ground)
		View.kick(13)
		Palette.star(core, Palette.Pink, 40, 0.22)
		Palette.glow(core, Palette.Magenta, 26, 36, 0.4, 2, -1)
		Fx.emit(core, "EnergyBurst", 2, {
			Color = C(Palette.White, Palette.Pink, red),
			Brightness = 4,
			Lifetime = NumberRange.new(0.42, 0.55),
			LightEmission = 0.5,
			Size = S(8, 22, 26),
			ZOffset = 5,
		})
		Palette.cloud(core, 46, 66, 6, 1)
		Fx.emit(core, "SmokeA", 10, {
			Color = C(black, deep),
			Speed = NumberRange.new(16, 34),
			Drag = 4,
			Lifetime = NumberRange.new(0.8, 1.2),
			Size = S(5, 12, 14),
		})
		Palette.ring(core, red, 4, 54, 0.55, true)
		Palette.ring(core, red, 4, 44, 0.5)
		Palette.dust(folder, ground, 22, 70, 8)
		Palette.shards(core, 36, Palette.Magenta, 110, 4, 0.5)
		Palette.butterflies(core, 46, 62, 1.5, 2.1)
		Fx.rocks(folder, ground, 36, 7, 52, 1.7, Palette.Rock)
		Fx.groundMark(folder, ground, 30, ctx.Texture.GroundCrack, Palette.White, 1.6, 1.4)
		Fx.groundMark(folder, ground, 36, ctx.Texture.Glow, Palette.Red, 0.15, 0.7)
	end)
	timeline:at(beat.Blast + 0.12, function()
		Palette.ring(core, Palette.Pink, 8, 38, 0.45, true)
	end)
end
