--!strict
-- Thunder Sphere: bola petir membesar di langit -> kilat hitam-putih -> jatuh ke sasaran -> kelebihan muatan -> ledakan + susulan.

local Fx = require(script.Parent.Parent.Fx)
local Palette = require(script.Parent.Palette)
local View = require(script.Parent.Parent.View)
local C, S = Fx.C, Fx.S

local WHITE, BLUE, VIOLET, CYAN, DUSK = Palette.White, Palette.Blue, Palette.Violet, Palette.Cyan, Palette.Dusk
local DEEP = Color3.fromRGB(52, 44, 235)
local INK = Color3.fromRGB(8, 6, 22)
local UP = Vector3.yAxis
local SEED = 0.4 -- jari-jari bola saat lahir
local CHARGED = 6.5 -- saat penuh
local LANDED = 8
local OVERLOAD = 15 -- tepat sebelum meledak
local ARC_STEP = 0.045 -- petir diacak ulang tiap segini
local BOLTS = 12
local DARK_SKY = {
	Brightness = 0.5,
	Ambient = Color3.fromRGB(64, 58, 104),
	OutdoorAmbient = Color3.fromRGB(70, 66, 116),
	ClockTime = 18.35,
	ExposureCompensation = -0.35,
}

return function(ctx: any)
	local timeline, folder, beat = ctx.Timeline, ctx.Folder, ctx.Beat
	local ground, direction = ctx.Target, ctx.Direction
	local sky = ctx.Origin + UP * ctx.Move.Height
	local core = Fx.point(folder, sky)
	local floor = Fx.point(folder, ground + UP * 0.35)
	local release = View.mood(DARK_SKY, 0.9)

	-- Kamera sinematik (hanya yang mengeluarkan jurus): bola & sasaran selalu terlihat
	if ctx.Own then
		local right = direction:Cross(UP)
		local from, to = ctx.Origin + UP * 12, ground + UP * 11
		local center, pull = from, 44
		View.cinematic(function()
			return center - direction * pull + right * 12 + UP, center + UP * 2
		end, 0.7)
		timeline:during(beat.Return, beat.Land + 0.25, function(alpha)
			local eased = alpha * alpha * (3 - 2 * alpha)
			center, pull = from:Lerp(to, eased), 44 + 18 * eased
		end)
		timeline:during(beat.Detonate, beat.Aftershock, function(alpha)
			pull = 62 + 16 * alpha
		end)
		timeline:at(beat.End - 0.9, function()
			View.cinematic(nil, 0.8)
		end)
	end

	-- Lapisan bola; ukurannya diatur `resize` tiap frame
	local function layer(
		preset: string,
		rate: number,
		color: ColorSequence,
		brightness: number,
		life: number,
		z: number
	)
		return Fx.stream(core, preset, rate, {
			Color = color,
			Brightness = brightness,
			Lifetime = NumberRange.new(life * 0.8, life),
			LockedToPart = true,
			ZOffset = z,
		})
	end
	local glow = layer("Glow", 24, C(VIOLET, BLUE), 2.2, 0.14, -1)
	glow.Transparency = S(0.35, 0.35, 1)
	-- Kulit bola = satu partikel berumur panjang. Beberapa partikel bertumpuk membuat pola flipbook-nya rata jadi putih.
	local function skin(preset: string, life: number): ParticleEmitter
		return Fx.emit(core, preset, 1, {
			Color = C(WHITE),
			LightEmission = 0.2,
			Brightness = 2,
			Lifetime = NumberRange.new(life),
			FlipbookStartRandom = false,
			LockedToPart = true,
			ZOffset = 2,
		})
	end
	local shell = skin("SpikedCore", beat.Land)
	local striped: ParticleEmitter?
	local body = Fx.point(folder, sky) -- isi bola: biru pekat yang tampak di sela pola putihnya
	body.Shape, body.Material = Enum.PartType.Ball, Enum.Material.Neon
	body.Color, body.Transparency = DEEP, 0
	local arcs = layer("LightningArcs", 14, C(WHITE, CYAN, BLUE), 4, 0.18, 4)
	local rays = layer("SpikeBurst", 0, C(BLUE, VIOLET), 1.6, 0.1, -1)
	local radius = SEED
	local function resize(value: number)
		radius = value
		glow.Size = S(value * 7)
		glow.ZOffset = -value * 1.5 -- di belakang isi bola, supaya birunya tidak tertutup
		shell.Size = S(value * 3.1)
		shell.ZOffset = value * 1.5 + 1 -- selalu di depan isi bola
		arcs.ZOffset = value * 1.5 + 3
		if striped then
			striped.Size = S(value * 2.35)
			striped.ZOffset = value * 1.5 + 1
		end
		body.Size = Vector3.one * value * (if striped then 2.65 else 2) -- ikut lebar gambar kulitnya
		body.Position = core.Position
		arcs.Size = S(value * 2.4, value * 4.2)
		rays.Size = S(value * 5, value * 8)
	end
	resize(SEED)

	local bolts: { Fx.Bolt } = {}
	for index = 1, BOLTS do
		bolts[index] = Fx.bolt(folder, ({ BLUE, VIOLET, CYAN })[index % 3 + 1], 1.1)
	end
	local lastArc = 0
	-- Petir liar dari kulit bola: `reach` = panjangnya (kali jari-jari), `toGround` = peluang menyambar tanah
	local function crackle(now: number, count: number, reach: number, toGround: number)
		if now - lastArc < ARC_STEP then
			return
		end
		lastArc = now
		for index, bolt in bolts do
			if index <= count and math.random() < 0.8 then
				local outward = Random.new():NextUnitVector()
				local finish = core.Position + outward * radius * (1.4 + math.random() * reach)
				if math.random() < toGround then
					local below = Vector3.new(core.Position.X, ground.Y, core.Position.Z)
					finish = Fx.onGround(below, radius, radius * 3 + 6)
				end
				bolt.set(core.Position + outward * radius * 0.7, finish, 0.14)
			else
				bolt.hide()
			end
		end
	end

	-- 1. Mengisi: komet cyan-biru mengorbit makin rapat, bola tumbuh
	local comets: { any } = {}
	for index = 1, 6 do
		local head = Fx.point(folder, sky)
		local near, far = Instance.new("Attachment"), Instance.new("Attachment")
		near.Position, far.Position = UP * 0.55, UP * -0.55
		near.Parent, far.Parent = head, head
		local trail = Instance.new("Trail")
		trail.Attachment0, trail.Attachment1 = near, far
		trail.Color = C(WHITE, if index % 2 == 0 then CYAN else BLUE)
		trail.LightEmission, trail.LightInfluence, trail.Brightness = 1, 0, 4
		trail.Lifetime = 0.34
		trail.FaceCamera = true
		trail.WidthScale = S(1, 0)
		trail.Transparency = S(0, 0.3, 1)
		trail.Parent = head
		Fx.stream(head, "Glow", 30, {
			Color = C(CYAN),
			Brightness = 3,
			Lifetime = NumberRange.new(0.1),
			Size = S(2.4),
			LockedToPart = true,
		})
		comets[index] = { Head = head, Tilt = CFrame.Angles(index * 1.1, index * 2.3, 0), Phase = index * 1.05 }
	end
	timeline:during(0, beat.Strike, function(alpha, now)
		local grown = alpha * alpha * (3 - 2 * alpha)
		resize(SEED + (CHARGED - SEED) * grown + math.sin(now * 31) * 0.12 * grown)
		for _, comet in comets do
			local turn = CFrame.Angles(0, comet.Phase + now * (4 + 7 * alpha), 0)
			local orbit = 17 - 9 * alpha
			comet.Head.Position = sky + (comet.Tilt * turn):VectorToWorldSpace(Vector3.xAxis) * orbit
		end
		crackle(now, math.floor(2 + alpha * 8), 1.2 + alpha, 0.05 + alpha * 0.25)
		View.shake(0.08 + alpha * 0.4, sky)
	end)
	timeline:every(0.2, beat.Strike - 0.3, 0.13, function(alpha) -- serpihan cahaya terhisap ke bola
		Fx.emit(Fx.point(folder, sky, Vector3.one * (34 - alpha * 8)), "Shard", 4 + math.floor(alpha * 8), {
			Shape = Enum.ParticleEmitterShape.Sphere,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
			ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
			SpreadAngle = Vector2.zero,
			Color = C(CYAN, WHITE),
			Brightness = 3,
			Speed = NumberRange.new(38, 52),
			Lifetime = NumberRange.new(0.24, 0.32),
			Size = S(2.6, 0.5),
		})
	end)
	local under = Fx.point(folder, ctx.Origin + UP * 0.35)
	timeline:every(0.6, beat.Strike - 0.2, 0.38, function(alpha) -- riak listrik di tanah di bawah bola
		Palette.ring(under, BLUE, 34, 6, 0.5, true)
		Fx.emit(under, "GroundNet", 1, {
			Color = C(BLUE, VIOLET),
			Brightness = 0.9,
			Lifetime = NumberRange.new(0.35),
			Size = S(14 + alpha * 22),
			Flat = true,
		})
	end)

	-- 2. Sambaran: langit menyambar bola, layar hitam-putih mengikuti irama video (0,45 detik)
	timeline:at(beat.Strike, function()
		for _, comet in comets do
			comet.Head:Destroy()
		end
		View.shake(1.8, sky)
		View.kick(12)
		if ctx.Own then
			View.screen({
				{ WHITE, 0.034 },
				{ "ImpactStar", 0.1 },
				{ "ImpactRing", 0.084 },
				{ WHITE, 0.05 },
				{ "ImpactInk", 0.1 },
				{ Color3.new(), 0.034 },
				{ "ImpactInk", 0.05 },
			})
		end
		Palette.star(core, CYAN, 80, 0.5)
		for _ = 1, 3 do
			local strike = Fx.bolt(folder, BLUE, 5)
			strike.set(sky + Vector3.new(math.random(-30, 30), 110, math.random(-30, 30)), sky, 0.06)
			task.delay(0.5, strike.hide)
		end
	end)

	-- 3. Bola bersinar, cincin putih menyusut ke dalam, lalu dilempar ke sasaran
	timeline:at(beat.Return, function()
		rays.Rate, rays.Enabled = 24, true
		Palette.ring(core, WHITE, 70, 10, 0.42)
		Palette.glow(core, BLUE, 60, 34, 0.5, 1.6, -1)
	end)
	timeline:at(beat.Return + 0.2, function()
		Palette.ring(core, CYAN, 60, 8, 0.4)
	end)
	local throwAt = beat.Land - 0.3
	local landed = ground + UP * LANDED * 0.8
	timeline:during(beat.Strike, throwAt, function(_, now)
		resize(CHARGED + math.sin(now * 40) * 0.3)
		crackle(now, 9, 2.2, 0.2)
	end)
	timeline:during(throwAt, beat.Land, function(alpha, now)
		core.Position = sky:Lerp(landed, alpha * alpha) + UP * math.sin(alpha * math.pi) * 5
		crackle(now, BOLTS, 2.5, 0.5)
		Palette.glow(Fx.point(folder, core.Position), BLUE, radius * 2.4, radius * 0.6, 0.2, 0.8, -1)
	end)

	-- 4. Mendarat: bola bergaris, jaring listrik di tanah, pecahan, garis cahaya tegak, debu ungu gelap
	timeline:at(beat.Land, function()
		core.Position = landed
		shell:Destroy()
		rays.Enabled = false
		striped = skin("StripedSphere", beat.Detonate - beat.Land)
		if ctx.Own then
			View.screen({ { WHITE, 0.034 }, { "ImpactInk", 0.034 } })
		end
		View.shake(2.1, ground)
		View.kick(15)
		Palette.star(core, WHITE, 90, 0.2)
		Palette.ring(floor, CYAN, 10, 90, 0.7, true)
		Palette.ring(core, WHITE, 10, 60, 0.4)
		Palette.shards(core, 50, CYAN, 150, 6, 0.6)
		Palette.puffs(floor, 26, C(DUSK), 95, 13, 1.4, {
			SpreadAngle = Vector2.new(180, 0),
			EmissionDirection = Enum.NormalId.Front,
			Transparency = S(0.05, 0.3, 0.9),
			ZOffset = -2,
		})
		Fx.rocks(folder, ground, 46, 10, 70, 3, DUSK)
		Fx.groundMark(folder, ground, 64, ctx.Texture.GroundCrack, WHITE, 3, 1.2)
		for _ = 1, 14 do
			local tint = if math.random() < 0.5 then CYAN else VIOLET
			local height = 16 + math.random() * 34
			Fx.lightPillar(folder, Fx.onGround(ground, 8, 30), height, 0.9, tint, 0.3 + math.random() * 0.4)
		end
	end)
	timeline:during(beat.Land, beat.Detonate, function(alpha, now)
		local grown = alpha ^ 1.6
		resize(LANDED + (OVERLOAD - LANDED) * grown + math.sin(now * 45) * (0.2 + grown * 0.7))
		core.Position = landed + UP * (OVERLOAD - LANDED) * 0.7 * grown
		crackle(now, BOLTS, 1.4, 0.55)
		View.shake(0.35 + grown * 0.95, ground)
	end)
	timeline:every(beat.Land, beat.Detonate - 0.1, 0.2, function(alpha)
		Fx.emit(floor, "GroundNet", 1, {
			Color = C(WHITE, BLUE, VIOLET),
			Brightness = 1.2,
			Lifetime = NumberRange.new(0.4),
			Size = S(34 + alpha * 30, 44 + alpha * 34),
			Flat = true,
		})
		Fx.lightPillar(folder, Fx.onGround(ground, 12, 34), 14 + alpha * 40, 0.8 + alpha, CYAN, 0.3)
		if alpha > 0.4 then
			Palette.ring(floor, VIOLET, 90, 24, 0.4, true)
			Fx.rocks(folder, ground, 3, 22, 34, 1.4, DUSK)
		end
	end)

	-- 5. Meledak: putih, kubah kejut, pilar cahaya, petir menjalar ke segala arah
	timeline:at(beat.Detonate, function()
		glow.Enabled, arcs.Enabled = false, false
		body:Destroy()
		if ctx.Own then
			View.screen({ { WHITE, 0.07 }, { "ImpactInk", 0.05 } })
		end
		View.flash(WHITE, 0, 0.45)
		View.shake(2.4, ground)
		View.kick(26)
		Palette.glow(core, VIOLET, 90, 170, 0.6, 2.4, -1)
		Fx.emit(core, "EnergyBurst", 3, {
			Color = C(WHITE, Color3.fromRGB(190, 170, 255), VIOLET),
			Brightness = 2.4,
			Lifetime = NumberRange.new(0.5, 0.8),
			Size = S(40, 84, 96),
			ZOffset = 4,
		})
		Fx.emit(core, "SpikeBurst", 2, {
			Color = C(WHITE, CYAN),
			Brightness = 4,
			Lifetime = NumberRange.new(0.2, 0.3),
			Size = S(50, 120),
			ZOffset = 5,
		})
		Palette.ring(floor, CYAN, 20, 170, 0.75, true)
		Palette.shards(core, 70, CYAN, 220, 8, 0.7)
		Fx.rocks(folder, ground, 50, 16, 95, 3.6, DUSK)
		for index = 1, 12 do
			local height, width = 70 + math.random() * 60, 3 + math.random() * 3
			local tint = if index % 2 == 0 then CYAN else VIOLET
			Fx.lightPillar(folder, Fx.onGround(ground, 4, 40), height, width, tint, 0.4 + math.random() * 0.35)
		end
	end)
	timeline:during(beat.Detonate, beat.Aftershock + 0.5, function(alpha, now)
		if now - lastArc < ARC_STEP then
			return
		end
		lastArc = now
		for index, bolt in bolts do
			if alpha < 1 and math.random() < 0.85 - alpha * 0.5 then
				local angle = index / BOLTS * math.pi * 2 + math.random()
				local outward = Vector3.new(math.cos(angle), math.random() * 0.7, math.sin(angle))
				bolt.set(ground + UP * 4, ground + outward * (34 + math.random() * 26), 0.1)
			else
				bolt.hide()
			end
		end
	end)
	timeline:at(beat.Aftershock + 0.55, function()
		for _, bolt in bolts do
			bolt.hide()
		end
	end)
	timeline:at(beat.Detonate + 0.24, function() -- gelap sesaat sebelum susulan
		View.flash(INK, 0.25, beat.Aftershock - beat.Detonate)
	end)

	-- 6. Susulan: awan putih raksasa, listrik merayap di tanah sampai padam
	timeline:at(beat.Aftershock, function()
		View.flash(WHITE, 0.15, 0.35)
		View.shake(1.9, ground)
		View.kick(14)
		local low = Fx.point(folder, ground + UP * 5, Vector3.new(20, 6, 20))
		Palette.puffs(low, 30, C(WHITE, Color3.fromRGB(205, 195, 255), VIOLET), 95, 34, 1.3, {
			LightEmission = 0.35,
			Brightness = 2.2,
			Transparency = S(0, 0.1, 0.6),
			ZOffset = 2,
		})
		Fx.emit(low, "Mist", 24, { -- kabut putih-ungu yang melembutkan tepi awan
			Color = C(WHITE, VIOLET),
			LightEmission = 0.6,
			Brightness = 2,
			Speed = NumberRange.new(20, 90),
			Drag = 4,
			Lifetime = NumberRange.new(0.6, 1.4),
			Size = S(24, 60),
			Transparency = S(0.2, 0.6, 1),
			ZOffset = 4,
		})
		Palette.puffs(low, 12, C(DUSK), 100, 20, 1.6, { ZOffset = -2 })
		Palette.glow(core, VIOLET, 90, 120, 0.5, 2)
		Palette.ring(floor, WHITE, 20, 140, 0.8, true)
	end)
	timeline:every(beat.Aftershock, beat.End - 0.5, 0.11, function(alpha)
		Fx.emit(Fx.point(folder, Fx.onGround(ground, 0, 44)), "LightningArcs", 2, {
			Color = C(WHITE, CYAN, BLUE),
			Brightness = 4,
			Lifetime = NumberRange.new(0.2, 0.45),
			Size = S(22 - alpha * 14),
			Flat = true,
		})
		if alpha < 0.6 then
			Fx.emit(floor, "GroundNet", 1, {
				Color = C(BLUE, VIOLET),
				Brightness = 1.2 * (1 - alpha),
				Lifetime = NumberRange.new(0.5),
				Size = S(80, 92),
				Flat = true,
			})
		end
	end)
	timeline:at(beat.End - 0.9, function()
		release(1.1)
	end)
end
