--!strict
-- Crimson Dive: lompat -> bintang merah -> menukik dengan sapuan kuas raksasa -> ledakan -> layar menggelap, cincin merah pecah.

local Fx = require(script.Parent.Parent.Fx)
local Palette = require(script.Parent.Palette)
local View = require(script.Parent.Parent.View)
local C, S = Fx.C, Fx.S

local STAND = 3 -- tinggi HumanoidRootPart dari tanah
local STOP_SHORT = 3.5 -- mendarat sedikit sebelum titik ledakan
local LEAP_AT = 0.16
local VEIL_DISTANCE = 6 -- studs di depan kamera
local DIM = {
	Brightness = 0.6,
	Ambient = Color3.fromRGB(60, 34, 40),
	OutdoorAmbient = Color3.fromRGB(74, 44, 48),
	ExposureCompensation = -0.5,
}

return function(ctx: any)
	local timeline, folder, beat = ctx.Timeline, ctx.Folder, ctx.Beat
	local ground, direction = ctx.Target, ctx.Direction
	local impact = Fx.point(folder, ground + Vector3.yAxis * 2.5)
	local start = ctx.Origin + Vector3.yAxis * STAND
	local apex = start + Vector3.yAxis * ctx.Move.LeapHeight - direction * 4
	local landing = ground - direction * STOP_SHORT + Vector3.yAxis * STAND

	local function place(position: Vector3)
		if ctx.Own then -- karakter sendiri digerakkan pemiliknya; pemain lain menerima posisinya lewat replikasi
			ctx.Root.CFrame = CFrame.lookAlong(position, direction)
			ctx.Root.AssemblyLinearVelocity = Vector3.zero
		end
	end
	local dimRelease: (number) -> ()
	if ctx.Own then -- kamera di belakang-atas karakter, menatap ke bawah ke sasaran
		local right = direction:Cross(Vector3.yAxis)
		local eye = apex - direction * 13 + Vector3.yAxis * 12 - right * 7
		local near = landing - direction * 15 + Vector3.yAxis * 24 - right * 5
		local position = eye
		timeline:at(LEAP_AT, function()
			View.cinematic(function()
				return position, ground
			end, 0.3)
		end)
		timeline:during(beat.Dash, beat.Hit + 0.15, function(alpha)
			position = eye:Lerp(near, alpha * alpha)
		end)
		timeline:at(beat.Clear + 0.1, function()
			View.cinematic(nil, 0.45)
		end)
	end
	timeline:at(beat.Star - 0.1, function()
		dimRelease = View.mood(DIM, 0.15)
	end)
	timeline:at(beat.Clear, function()
		dimRelease(0.5)
	end)

	timeline:during(LEAP_AT, beat.Star, function(alpha)
		place(start:Lerp(apex, 1 - (1 - alpha) ^ 3))
	end)
	timeline:during(beat.Star, beat.Dash, function()
		place(apex)
	end)
	timeline:during(beat.Dash, beat.Hit, function(alpha)
		place(apex:Lerp(landing, alpha * alpha))
	end)
	timeline:during(beat.Hit, beat.Clear, function()
		place(landing)
	end)

	timeline:at(LEAP_AT, function()
		Palette.dust(folder, ctx.Origin, 12, 34, 5)
		Palette.ring(Fx.point(folder, ctx.Origin + Vector3.yAxis * 0.3), Palette.Red, 2, 18, 0.35, true)
		View.kick(6)
	end)
	timeline:at(beat.Star, function()
		local spark = Fx.point(folder, ctx.Tip())
		Palette.star(spark, Palette.Red, 36, 0.24)
		Palette.glow(spark, Palette.Red, 6, 24, 0.22, 4, 3)
		Palette.butterflies(spark, 14, 18, 1.2, 1)
		Fx.emit(spark, "SpikeBurst", 2, { -- kipas cahaya merah
			Color = C(Palette.Red),
			LightEmission = 0.4,
			Brightness = 2,
			Lifetime = NumberRange.new(0.14, 0.2),
			Size = S(20, 60),
			Transparency = S(0.2, 0.5, 1),
			ZOffset = 2,
		})
		View.kick(-9)
	end)

	-- Sapuan kuas datar: merah lebar, merah terang, inti putih kasar (tidak menyala, seperti cat)
	local ribbons: { Fx.Ribbon } = {}
	timeline:at(beat.Dash, function()
		local layers: { { any } } = {
			{ Palette.Red, 8, 0 },
			{ Color3.fromRGB(255, 20, 44), 5.5, 0.2 },
			{ Palette.White, 2.2, 0.2 },
		}
		for index, layer in layers do
			local ribbon = Fx.ribbon(folder, apex, apex, layer[2], C(layer[1]), {
				Texture = ctx.Texture.BrushStreak,
				LightEmission = layer[3],
				Brightness = if index >= 2 then 1.8 else 1,
				ZOffset = index * 0.5,
				TextureMode = Enum.TextureMode.Static,
				TextureLength = 26 + index * 9,
			})
			ribbon.Beam.Width0 = layer[2] * 1.5
			table.insert(ribbons, ribbon)
		end
		View.shake(0.5, apex)
		View.kick(16)
	end)
	timeline:during(beat.Dash, beat.Hit, function(alpha)
		local here = apex:Lerp(landing, alpha * alpha)
		for _, ribbon in ribbons do
			ribbon.To.Position = here + direction * 2
		end
		local trail = Fx.point(folder, here, Vector3.one * 4)
		Fx.emit(trail, "Wisp", 1, {
			Color = C(if math.random() < 0.6 then Palette.White else Palette.Red),
			LightEmission = 0.5,
			Lifetime = NumberRange.new(0.25, 0.45),
			Size = S(4, 9),
			Transparency = S(0.2, 1),
			ZOffset = 3,
		})
		Palette.shards(trail, 2, Palette.Red, 24, 2.6, 0.4)
		Palette.butterflies(trail, 1, 12, 1.2, 1.1)
	end)
	timeline:at(beat.Hit, function()
		for _, ribbon in ribbons do
			Fx.fadeRibbon(ribbon, 0.42)
		end
		Palette.star(impact, Palette.Red, 58, 0.26)
		Palette.glow(impact, Palette.Red, 16, 34, 0.26, 4, 3)
		Palette.ring(impact, Palette.White, 3, 24, 0.22)
		Palette.dust(folder, ground, 12, 50, 6)
		View.flash(Palette.Red, 0.6, 0.1)
		View.shake(0.9, ground)
		View.kick(-12)
	end)

	timeline:at(beat.Blast, function()
		View.flash(Palette.Magenta, 0.55, 0.12)
		View.shake(2, ground)
		View.kick(17)
		Fx.emit(impact, "EnergyBurst", 3, {
			Color = C(Palette.White, Palette.Magenta, Palette.Red),
			Brightness = 4,
			Lifetime = NumberRange.new(0.4, 0.6),
			LightEmission = 0.5,
			Size = S(10, 27, 32),
			ZOffset = 5,
		})
		Palette.cloud(impact, 60, 84, 7.5, 1.1)
		Palette.ring(impact, Palette.Red, 6, 70, 0.6, true, 2)
		Palette.shards(impact, 44, Palette.Red, 130, 5, 0.55)
		Palette.dust(folder, ground, 30, 84, 11)
		Palette.butterflies(impact, 34, 60, 1.5, 2)
		Fx.rocks(folder, ground, 52, 8, 62, 2.2, Palette.Rock)
		Fx.groundMark(folder, ground, 44, ctx.Texture.GroundCrack, Palette.White, 2.2, 1.6)
		Fx.groundMark(folder, ground, 46, ctx.Texture.Glow, Palette.Red, 0.25, 1)
	end)

	-- Layar gelap: dunia ditutup tirai, hanya cincin merah, kupu-kupu, dan bara yang menyala di depannya
	local veil = Fx.veil(folder)
	timeline:during(beat.Dark - 0.12, beat.Clear + 0.3, function(alpha)
		veil.CFrame = ctx.CameraFrame() * CFrame.new(0, 0, -VEIL_DISTANCE)
		veil.Transparency = if alpha < 0.15 then 1 - alpha / 0.15 elseif alpha < 0.6 then 0 else (alpha - 0.6) / 0.4
	end)
	timeline:at(beat.Dark - 0.05, function()
		local front = math.max((ctx.CameraFrame().Position - impact.Position).Magnitude - VEIL_DISTANCE + 2, 1)
		local length = beat.Clear - beat.Dark + 0.1
		Fx.emit(impact, "RingBreak", 1, {
			Color = C(Palette.Magenta, Palette.Red),
			Brightness = 4,
			Lifetime = NumberRange.new(length),
			Size = S(16, 25, 30),
			ZOffset = front,
		})
		Fx.emit(impact, "EnergyBurst", 2, {
			Color = C(Palette.Magenta, Palette.DeepRed),
			Brightness = 2,
			Lifetime = NumberRange.new(length * 0.55),
			Size = S(14, 30),
			Transparency = S(0.2, 0.6, 1),
			ZOffset = front,
		})
		Fx.emit(impact, "Butterfly", 26, {
			Color = C(Palette.Magenta, Palette.Red),
			LightEmission = 1,
			Brightness = 3,
			Speed = NumberRange.new(6, 34),
			Lifetime = NumberRange.new(0.5, length + 0.4),
			Size = S(0.6, 1.8, 0),
			ZOffset = front,
		})
		Fx.emit(impact, "Glow", 60, {
			Color = C(Palette.Pink, Palette.Red),
			Brightness = 5,
			Speed = NumberRange.new(4, 40),
			Drag = 2,
			Lifetime = NumberRange.new(0.4, length + 0.4),
			Size = S(0.6, 0),
			ZOffset = front,
		})
	end)
end
