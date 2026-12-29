--!strict
-- Gelombang kejut di tanah untuk jurus yang menghantam lantai: cincin & dinding cahaya yang melebar PAS sampai radius
-- damage-nya, pecahan tanah yang mencuat, debu, kerikil, lalu retakan. Bentuk & waktunya: Config.Vfx.Shockwave.
--   Shockwave.play(titik, radius, calm, abaikan)   titik = di atas lantai; tanpa lantai di bawahnya (air) = tidak ada efek
-- Semua bagian menempel pada permukaan yang kena, jadi ikut bergerak bila itu dek kapal.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Fx = require(script.Parent.Fx)
local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

type Rock = {
	Part: BasePart,
	Base: CFrame, -- posisi mencuat penuh, terhadap permukaan
	Depth: number, -- sejauh ini terbenam sebelum & sesudahnya
	Born: number,
	Hold: number,
}
type Wall = { Points: { Attachment }, Beams: { Beam } }
type Wave = {
	Surface: BasePart,
	Center: CFrame, -- terhadap permukaan
	Radius: number,
	Start: number,
	Ends: number,
	Wall: Wall?,
	Rocks: { Rock },
	Faint: number, -- tambahan transparansi efek pemain lain
}

local LOOK = VfxConfig.Shockwave
local PROBE_UP = 3 -- pecahan mencari lantainya sendiri mulai dari sini di atas titik jatuh (studs)
local LIFT = 0.25 -- cincin di atas permukaan (studs)
local LN2 = math.log(2)
local DUST_DRAG = 5
local WARM = { Size = 0.02, Transparency = 0.95, Distance = 4, Seconds = 15 }
local STEP_UP = 1 -- mahkota & cincin naik paling banyak sejauh ini supaya tidak tertelan undakan (studs)
local PROBES = 8
local SIDES = { Enum.NormalId.Front, Enum.NormalId.Right, Enum.NormalId.Back, Enum.NormalId.Left }
local SHAPES = { "Part", "WedgePart", "CornerWedgePart" }

local Shockwave = {}

local waves: { Wave } = {}
local connection: RBXScriptConnection? = nil

local function between(range: { number }): number
	return range[1] + (range[2] - range[1]) * math.random()
end

local function easeOut(alpha: number): number
	return 1 - (1 - alpha) ^ 3
end

-- ===== Dinding cahaya =====

local function buildWall(faint: number): Wall
	local look = LOOK.Wall
	local points, beams = {}, {}
	for index = 1, look.Segments do
		local point = Instance.new("Attachment")
		point.Name = "Vfx"
		point.Parent = Workspace.Terrain
		points[index] = point
	end
	for index, point in points do
		local beam = Instance.new("Beam")
		beam.Attachment0 = point
		beam.Attachment1 = points[index % look.Segments + 1]
		beam.Segments = look.Bends
		beam.Texture = look.Image
		beam.TextureMode = Enum.TextureMode.Stretch
		beam.TextureLength = 1
		beam.TextureSpeed = 0
		beam.FaceCamera = false
		beam.Color = ColorSequence.new(LOOK.Color)
		beam.LightEmission = look.Emission
		beam.LightInfluence = 0
		beam.Transparency = NumberSequence.new(math.min(look.Transparency + faint, 1))
		beam.Parent = point
		beams[index] = beam
	end
	return { Points = points, Beams = beams }
end

local function destroyWall(wall: Wall)
	for _, point in wall.Points do
		point:Destroy() -- Beam anaknya ikut
	end
end

local function stepWall(wave: Wave, wall: Wall, center: CFrame, alpha: number)
	local look = LOOK.Wall
	local radius = wave.Radius * (look.From + (1 - look.From) * easeOut(alpha))
	-- Melonjak di awal, merendah saat sampai tepi.
	local height = wave.Radius * look.Height * math.sin(math.pi * (0.2 + 0.8 * alpha)) + look.EndHeight
	local count = #wall.Points
	local angle = 2 * math.pi / count
	-- Panjang tuas Bezier supaya potongan busur jadi lingkaran.
	local curve = radius * 4 / 3 * math.tan(angle / 4)
	local fade = look.Transparency + (1 - look.Transparency) * alpha ^ 3
	for index, point in wall.Points do
		-- X = garis singgung lingkaran, Y = arah lebar Beam: tegak, condong keluar seperti mahkota.
		local at = center * CFrame.Angles(0, -angle * index, 0) * CFrame.new(0, 0, -radius)
		local up = (at * CFrame.Angles(-math.rad(look.Lean), 0, 0)).UpVector
		point.WorldCFrame = CFrame.fromMatrix(at.Position + up * height / 2, at.RightVector, up)
		local beam = wall.Beams[index]
		beam.CurveSize0, beam.CurveSize1 = curve, curve
		beam.Width0, beam.Width1 = height, height
		beam.Color = ColorSequence.new(LOOK.Color:Lerp(LOOK.Edge, alpha))
		beam.Transparency = NumberSequence.new(math.min(fade + wave.Faint, 1))
	end
end

-- ===== Pecahan tanah =====

local function buildRocks(
	center: CFrame,
	surface: BasePart,
	radius: number,
	now: number,
	ignore: { Instance }
): { Rock }
	local look = LOOK.Rocks
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local count = math.round(radius * look.PerStud * (if touch then look.TouchScale else 1))
	local rocks: { Rock } = {}
	local turn = math.random() * 2 * math.pi
	for index = 1, count do
		if math.random() < look.Skip then
			continue
		end
		local angle = turn + (index + math.random() * 0.8) / count * 2 * math.pi
		local ratio = look.Inner + (look.Outer - look.Inner) * math.random()
		local spot = center * CFrame.Angles(0, angle, 0) * CFrame.new(0, PROBE_UP, -radius * ratio)
		local point, hit = Fx.ground(spot.Position, ignore)
		if not point or not hit then
			continue
		end
		local grown = 0.5 + 0.5 * radius / look.FullRadius
		local width, height = between(look.Width) * grown, between(look.Height) * grown
		local part = Instance.new(SHAPES[math.random(#SHAPES)]) :: BasePart
		part.Name = "ShockRock"
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.CastShadow = false
		part.Size = Vector3.new(width, height, width * (0.7 + math.random() * 0.5))
		-- Isi tanah, bukan kulitnya: cokelat berbatu, supaya terbaca di atas rumput. Kayu tetap kayu.
		local material = hit.Instance.Material
		local wood = material == Enum.Material.Wood or material == Enum.Material.WoodPlanks
		part.Material = if wood then material else Enum.Material.Slate
		part.Color = hit.Instance.Color
			:Lerp(look.Earth, if wood then 0 else look.EarthBlend)
			:Lerp(Color3.new(), look.Darken * math.random())
		-- Condong keluar (-Z spot = arah keluar), separuh bawahnya di dalam tanah.
		local base = CFrame.new(point)
			* spot.Rotation
			* CFrame.Angles(-math.rad(between(look.Lean)), 0, 0)
			* CFrame.Angles(0, math.random() * 2 * math.pi, 0)
			* CFrame.new(0, height * 0.2, 0)
		local rock: Rock = {
			Part = part,
			Base = surface.CFrame:ToObjectSpace(base),
			Depth = height,
			Born = now + look.Delay + look.Travel * ratio,
			Hold = between(look.Hold),
		}
		part.CFrame = base * CFrame.new(0, -height, 0)
		part.Parent = Workspace
		table.insert(rocks, rock)
	end
	return rocks
end

local function stepRock(rock: Rock, surface: CFrame, now: number)
	local look = LOOK.Rocks
	local age = now - rock.Born
	local out = 0
	if age > look.Rise + rock.Hold then
		out = 1 - math.clamp((age - look.Rise - rock.Hold) / look.Sink, 0, 1) ^ 2
	elseif age > 0 then
		out = easeOut(math.min(age / look.Rise, 1))
	end
	rock.Part.CFrame = surface * rock.Base * CFrame.new(0, -rock.Depth * (1 - out), 0)
end

-- ===== Loop =====

local function finish(wave: Wave)
	if wave.Wall then
		destroyWall(wave.Wall)
	end
	for _, rock in wave.Rocks do
		rock.Part:Destroy()
	end
end

local function step()
	local now = os.clock()
	for index = #waves, 1, -1 do
		local wave = waves[index]
		if now >= wave.Ends or not wave.Surface.Parent then
			finish(wave)
			table.remove(waves, index)
			continue
		end
		local surface = wave.Surface.CFrame
		local wall = wave.Wall
		if wall then
			local alpha = (now - wave.Start) / LOOK.Wall.Time
			if alpha < 1 then
				stepWall(wave, wall, surface * wave.Center, alpha)
			else
				destroyWall(wall)
				wave.Wall = nil
			end
		end
		for _, rock in wave.Rocks do
			stepRock(rock, surface, now)
		end
	end
	if #waves == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

-- ===== Partikel =====

-- Titik jatuh dinaikkan ke undakan tertinggi di sekitarnya (sampai STEP_UP).
local function crownCenter(center: CFrame, radius: number, ignore: { Instance }?): CFrame
	local rise = 0
	for index = 1, PROBES do
		local spot = center * CFrame.Angles(0, index / PROBES * 2 * math.pi, 0) * CFrame.new(0, PROBE_UP, -radius * 0.6)
		local point = Fx.ground(spot.Position, ignore)
		local height = if point then center:PointToObjectSpace(point).Y else 0
		if height <= STEP_UP then
			rise = math.max(rise, height)
		end
	end
	return center * CFrame.new(0, rise, 0)
end

local function particles(center: CFrame, crown: CFrame, hit: RaycastResult, radius: number, calm: boolean?)
	local point = center.Position
	local ring, dust, pebbles = LOOK.Ring, LOOK.Dust, LOOK.Pebbles
	local surface = hit.Instance.Color
	Fx.flash(point + Vector3.yAxis * LOOK.Light.Height, LOOK.Light.Level, LOOK.Edge, calm, LOOK.Light.Life)
	Fx.glow(point, radius * LOOK.Glow.Size, LOOK.Edge, LOOK.Glow.Life, calm)
	Fx.burst(crown * CFrame.new(0, LIFT, 0), 1, {
		Texture = ring.Image,
		Color = ColorSequence.new(LOOK.Color, LOOK.Edge),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, radius * ring.Size * 0.2),
			NumberSequenceKeypoint.new(0.4, radius * ring.Size * 0.78),
			NumberSequenceKeypoint.new(1, radius * ring.Size),
		}),
		Transparency = NumberSequence.new(ring.Transparency, 1),
		Lifetime = NumberRange.new(ring.Life),
		Speed = NumberRange.new(0.01),
		EmissionDirection = Enum.NormalId.Top,
		Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		LightEmission = 0.3,
		LightInfluence = 0,
		Rotation = NumberRange.new(0, 360),
		ZOffset = 0.5, -- tidak tertelan permukaan yang bergelombang
	}, calm)
	-- Drag membuat kecepatan separuh tiap 1/Drag dtk, jadi jarak tempuhnya = v / (Drag * ln 2).
	local speed = radius * DUST_DRAG * LN2
	-- Per sisi, supaya debunya rata mengelilingi titik jatuh (satu semburan 360 derajat hanya condong ke satu arah).
	local puffs = math.max(1, math.round(radius * dust.PerStud / #SIDES))
	for _, side in SIDES do
		Fx.burst(crown * CFrame.new(0, 0.6, 0), puffs, {
			-- Gumpalan kartun dua nada yang terkikis sendiri di akhir umurnya (flipbook 4x4).
			Texture = dust.Image,
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4,
			FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			Color = ColorSequence.new(surface:Lerp(dust.Tint, dust.Blend)),
			Size = NumberSequence.new(radius * dust.Size * 0.4, radius * dust.Size),
			Transparency = NumberSequence.new(dust.Transparency),
			Lifetime = NumberRange.new(dust.Life[1], dust.Life[2]),
			Speed = NumberRange.new(speed * dust.Slowest, speed),
			SpreadAngle = Vector2.new(4, 180 / #SIDES),
			EmissionDirection = side,
			Rotation = NumberRange.new(-30, 30),
			Drag = DUST_DRAG,
			LightInfluence = 1,
		}, calm)
	end
	Fx.burst(center, pebbles.Count, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(surface:Lerp(Color3.new(), 0.35)),
		Size = NumberSequence.new(pebbles.Size, pebbles.Size * 0.5),
		Transparency = NumberSequence.new(0, 0.2),
		Lifetime = NumberRange.new(0.45, 0.8),
		Speed = NumberRange.new(pebbles.Speed * 0.5, pebbles.Speed),
		SpreadAngle = Vector2.new(50, 50),
		EmissionDirection = Enum.NormalId.Top,
		Acceleration = Vector3.new(0, -70, 0),
		LightEmission = 0,
		LightInfluence = 1,
	}, calm)
	Fx.crack(point, hit.Normal, hit.Instance :: BasePart, {
		Image = LOOK.Crack.Image,
		Size = radius * LOOK.Crack.Size,
		Life = LOOK.Crack.Life,
		Color = LOOK.Crack.Color,
	}, calm)
end

Shockwave.Images = { LOOK.Wall.Image, LOOK.Ring.Image, LOOK.Dust.Image, LOOK.Crack.Image }

-- Tekstur Beam & partikel baru disiapkan saat pertama digambar (PreloadAsync saja tidak cukup), jadi shockwave pertama
-- tampil tanpa mahkota & debu. Semuanya digambar sekali sangat kecil di depan kamera sejak awal.
local function warm()
	local wall = buildWall(0)
	for _, beam in wall.Beams do
		beam.Width0, beam.Width1 = WARM.Size, WARM.Size
		beam.Transparency = NumberSequence.new(WARM.Transparency)
	end
	local host = Instance.new("Attachment")
	host.Name = "Vfx"
	host.Parent = Workspace.Terrain
	for _, image in { LOOK.Ring.Image, LOOK.Dust.Image, LOOK.Crack.Image } do
		local emitter = Fx.emitter(host, {
			Texture = image,
			Size = NumberSequence.new(WARM.Size),
			Transparency = NumberSequence.new(WARM.Transparency),
			Lifetime = NumberRange.new(0.5),
			Speed = NumberRange.new(0),
			LockedToPart = true,
		})
		emitter.Rate = 4
		emitter.Enabled = true
	end
	local started = os.clock()
	while os.clock() - started < WARM.Seconds do
		local camera = Workspace.CurrentCamera
		if camera then
			local front = camera.CFrame * CFrame.new(0, 0, -WARM.Distance)
			host.WorldCFrame = front
			for index, point in wall.Points do
				point.WorldCFrame = front * CFrame.new(index * WARM.Size, 0, 0)
			end
		end
		RunService.RenderStepped:Wait()
	end
	host:Destroy()
	destroyWall(wall)
end
task.spawn(warm)

function Shockwave.play(position: Vector3, radius: number, calm: boolean?, ignore: { Instance }?)
	local point, hit = Fx.ground(position, ignore)
	if not point or not hit then
		return
	end
	local center = Fx.onSurface(point, hit.Normal)
	local surface = hit.Instance :: BasePart
	local now = os.clock()
	local crown = crownCenter(center, radius, ignore)
	particles(center, crown, hit, radius, calm)
	local faint = if calm then VfxConfig.Others.Transparency else 0
	local rocks = LOOK.Rocks
	table.insert(waves, {
		Surface = surface,
		Center = surface.CFrame:ToObjectSpace(crown),
		Radius = radius,
		Start = now,
		Ends = now + rocks.Delay + rocks.Travel + rocks.Rise + rocks.Hold[2] + rocks.Sink,
		Wall = buildWall(faint),
		Rocks = buildRocks(center, surface, radius, now, ignore or {}),
		Faint = faint,
	})
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
	step()
end

return Shockwave
