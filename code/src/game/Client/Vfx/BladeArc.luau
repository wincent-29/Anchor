--!strict
-- Angin tebasan. Sabit = pita melengkung lewat tiga titik jalur ujung bilah: kepalanya menyusul bilah, lalu ekornya
-- terkikis sambil menipis. Lapisannya condong berlawanan, jadi tetap berisi dari samping & atas.
--   BladeArc.play(root, look, calm)                 sabit yang ikut badan; Path = titik di ruang root
--   BladeArc.lines(cframe, look, calm)              goresan runcing yang melesat ke depan (-Z)
--   BladeArc.cut(titik, arah tebasan, look, calm)   garis sayatan + serpihan di musuh yang kena
--   BladeArc.scar(titik, arah, look, abaikan)       goresan di lantai, menempel pada permukaannya
-- Bentuk & angka: Effects / Vfx milik tool-nya. Gambar: Config.Vfx.BladeArc.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Fx = require(script.Parent.Fx)
local Warm = require(script.Parent.Warm)
local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

export type Layer = {
	Width: number, -- bagian radius
	Lean: number, -- derajat keluar dari bidang tebasan; tanda berlawanan = penampang V
	Out: number?, -- studs lebih jauh dari ujung bilah
	Depth: number?, -- ZOffset; negatif = digambar di belakang lapisan lain
	Color: Color3,
	Transparency: number,
	Emission: number?,
}
export type ArcLook = {
	Path: { Vector3 }, -- awal, tengah, akhir
	Grow: number, -- pengali radius
	Sweep: number, -- dtk sampai kepala tiba di ujung
	Hold: number, -- dtk sebelum ekor mulai terkikis (dihitung dari awal)
	Fade: number, -- dtk terkikis sampai habis
	Layers: { Layer },
}
export type LineLook = {
	Count: number,
	Speed: number,
	Spread: number,
	Size: number,
	Life: number,
	Transparency: number,
	Color: Color3,
	Slim: number?, -- 0..2 makin langsing
	Drag: number?,
	Fall: number?, -- studs/dtk^2 ke bawah
}
export type CutLook = { Size: number, Life: number, Color: Color3, Edge: Color3, Shards: LineLook }
export type ScarLook = { Length: number, Width: number, Life: number, Color: Color3, Transparency: number }

type Arc = { Center: Vector3, Radius: number, From: Vector3, Side: Vector3, Normal: Vector3, Angle: number }
type Ribbon = { Layer: Layer, Points: { Attachment }, Beams: { Beam } }
type Live = {
	Arc: Arc,
	Look: ArcLook,
	Start: number,
	Faint: number,
	Ribbons: { Ribbon },
}

local LOOK = VfxConfig.BladeArc
local SOFT = 0.12 -- panjang tepi lembut ekor & kepala (bagian sabit)
local KEYS = 6 -- titik tembus pandang per potong
local THIN = 0.65 -- bagian lebar yang hilang saat terkikis
local PIECE = math.rad(65) -- satu Beam paling panjang segini; lebih dari itu pitanya terpelintir
local SEGMENTS = 10 -- per potong
local SCAR_LIFT = 0.06
local SCAR_ZOFFSET = 0.4
local TURN = NumberRange.new(90) -- VelocityParallel meluruskan sumbu X gambar; goresannya tegak
local CUT_SPEED = 0.5 -- arah geraknya menentukan miring garisnya

local BladeArc = {}

BladeArc.Images = { LOOK.Arc, LOOK.Cut }
Warm.images(BladeArc.Images)

local lives: { Live } = {}
local connection: RBXScriptConnection? = nil

-- Busur lingkaran yang melewati ketiga titik, berurutan.
local function solve(path: { Vector3 }): Arc
	local a, ab, ac = path[1], path[2] - path[1], path[3] - path[1]
	local normal = ab:Cross(ac)
	local toCenter = (normal:Cross(ab) * ac:Dot(ac) + ac:Cross(normal) * ab:Dot(ab)) / (2 * normal:Dot(normal))
	local from = -toCenter.Unit
	local side = normal.Unit:Cross(from)
	local last = (path[3] - a - toCenter).Unit
	return {
		Center = a + toCenter,
		Radius = toCenter.Magnitude,
		From = from,
		Side = side,
		Normal = if normal.Y < 0 then -normal.Unit else normal.Unit,
		Angle = math.atan2(last:Dot(side), last:Dot(from)) % (2 * math.pi),
	}
end

-- Tembus pandang pada `at` (0..1 sepanjang sabit): terlihat dari `tail` sampai `head`, tepinya lembut.
local function clearness(at: number, tail: number, head: number, clear: number): number
	local shown = 1
	if tail > 0 then
		shown = math.min(shown, math.clamp((at - tail) / SOFT, 0, 1))
	end
	if head < 1 then
		shown = math.min(shown, math.clamp((head - at) / SOFT, 0, 1))
	end
	return 1 - (1 - clear) * shown
end

-- Bagian `from`..`to` dari sabit untuk satu potong Beam.
local function window(from: number, to: number, tail: number, head: number, clear: number): NumberSequence
	local points = {}
	for index = 0, KEYS do
		local ratio = index / KEYS
		local value = clearness(from + (to - from) * ratio, tail, head, clear)
		table.insert(points, NumberSequenceKeypoint.new(ratio, value))
	end
	return NumberSequence.new(points)
end

local function place(point: Attachment, arc: Arc, radius: number, angle: number, layer: Layer, width: number)
	local out = arc.From * math.cos(angle) + arc.Side * math.sin(angle)
	local along = arc.Side * math.cos(angle) - arc.From * math.sin(angle)
	local lean = math.rad(layer.Lean)
	local across = out * math.cos(lean) + arc.Normal * math.sin(lean)
	-- Tepi luar tetap di jalur bilah; yang menipis sisi dalamnya.
	point.CFrame = CFrame.fromMatrix(arc.Center + out * radius - across * width / 2, along, across)
end

local function draw(live: Live, now: number)
	local look, arc = live.Look, live.Arc
	local age = now - live.Start
	local swept = math.min(age / look.Sweep, 1)
	local worn = math.clamp((age - look.Hold) / look.Fade, 0, 1)
	local head = 0.2 + 0.8 * (1 - (1 - swept) ^ 2) -- langsung besar
	local tail = worn ^ 1.4
	for _, ribbon in live.Ribbons do
		local layer, count = ribbon.Layer, #ribbon.Beams
		local radius = arc.Radius * look.Grow + (layer.Out or 0)
		local width = radius * layer.Width * (1 - THIN * worn)
		local curve = radius * 4 / 3 * math.tan(arc.Angle / count / 4)
		local clear = math.min(layer.Transparency + live.Faint, 1)
		for index, point in ribbon.Points do
			place(point, arc, radius, arc.Angle * (index - 1) / count, layer, width)
		end
		for index, beam in ribbon.Beams do
			beam.Width0, beam.Width1 = width, width
			beam.CurveSize0, beam.CurveSize1 = curve, curve
			beam.Transparency = window((index - 1) / count, index / count, tail, head, clear)
		end
	end
end

local function destroy(live: Live)
	for _, ribbon in live.Ribbons do
		for _, point in ribbon.Points do
			point:Destroy() -- Beam anaknya ikut
		end
	end
end

local function step()
	local now = os.clock()
	for index = #lives, 1, -1 do
		local live = lives[index]
		if now - live.Start >= live.Look.Hold + live.Look.Fade then
			destroy(live)
			table.remove(lives, index)
		else
			draw(live, now)
		end
	end
	if #lives == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

local function build(root: BasePart, layer: Layer, count: number): Ribbon
	local points, beams = {}, {}
	for index = 1, count + 1 do
		local point = Instance.new("Attachment")
		point.Name = "Vfx"
		point.Parent = root
		points[index] = point
	end
	for index = 1, count do
		local beam = Instance.new("Beam")
		beam.Name = "BladeArc"
		beam.Attachment0, beam.Attachment1 = points[index], points[index + 1]
		beam.FaceCamera = false
		beam.Segments = SEGMENTS
		beam.Texture = LOOK.Arc
		-- Satu gambar dibagi rata ke semua potong.
		beam.TextureMode = Enum.TextureMode.Stretch
		beam.TextureLength = 1 / count
		beam.TextureSpeed = 0
		beam:SetTextureOffset((index - 1) / count)
		beam.Color = ColorSequence.new(layer.Color)
		beam.LightEmission = layer.Emission or 0
		beam.LightInfluence = 0
		beam.ZOffset = layer.Depth or 0
		beam.Parent = points[index]
		beams[index] = beam
	end
	return { Layer = layer, Points = points, Beams = beams }
end

function BladeArc.play(root: BasePart, look: ArcLook, calm: boolean?)
	local arc = solve(look.Path)
	local live: Live = {
		Arc = arc,
		Look = look,
		Start = os.clock(),
		Faint = if calm then VfxConfig.Others.Transparency else 0,
		Ribbons = {},
	}
	for _, layer in look.Layers do
		table.insert(live.Ribbons, build(root, layer, math.ceil(arc.Angle / PIECE)))
	end
	draw(live, live.Start)
	table.insert(lives, live)
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
end

-- Properti goresan runcing; dipakai juga oleh emitter yang menyala terus.
function BladeArc.lineProps(look: LineLook): { [string]: any }
	return {
		Texture = LOOK.Cut,
		Color = ColorSequence.new(look.Color),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, look.Size * 0.6),
			NumberSequenceKeypoint.new(0.25, look.Size),
			NumberSequenceKeypoint.new(1, look.Size * 0.3),
		}),
		Squash = NumberSequence.new(look.Slim or 0),
		Transparency = NumberSequence.new(look.Transparency, 1),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Rotation = TURN,
		Lifetime = NumberRange.new(look.Life * 0.6, look.Life),
		Speed = NumberRange.new(look.Speed * 0.6, look.Speed),
		SpreadAngle = Vector2.new(look.Spread, look.Spread),
		Acceleration = Vector3.new(0, -(look.Fall or 0), 0),
		Drag = look.Drag or 0,
		LightEmission = 0.2,
		LightInfluence = 0,
	}
end

function BladeArc.lines(frame: CFrame, look: LineLook, calm: boolean?)
	Fx.burst(frame, look.Count, BladeArc.lineProps(look), calm)
end

function BladeArc.cut(position: Vector3, direction: Vector3, look: CutLook, calm: boolean?)
	local frame = CFrame.lookAlong(position, direction)
	-- Garis gelap yang lebih besar di belakang garis terang, supaya terbaca di atas pasir & langit.
	for _, line in { { look.Edge, 1.25, -0.1, 0.35 }, { look.Color, 1, 0.6, 0 } } :: { { any } } do
		local size = look.Size * line[2]
		Fx.burst(frame, 1, {
			Texture = LOOK.Cut,
			Color = ColorSequence.new(line[1]),
			Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, size * 0.5),
				NumberSequenceKeypoint.new(0.25, size),
				NumberSequenceKeypoint.new(1, size * 0.9),
			}),
			-- Memanjang sambil menipis.
			Squash = NumberSequence.new(0, 0.8),
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, line[4]),
				NumberSequenceKeypoint.new(0.5, line[4]),
				NumberSequenceKeypoint.new(1, 1),
			}),
			Orientation = Enum.ParticleOrientation.VelocityParallel,
			Rotation = TURN,
			Lifetime = NumberRange.new(look.Life),
			Speed = NumberRange.new(CUT_SPEED),
			ZOffset = 1.5 + line[3],
			LightEmission = 0.2,
			LightInfluence = 0,
		}, calm)
	end
	BladeArc.lines(frame, look.Shards, calm)
end

function BladeArc.scar(position: Vector3, direction: Vector3, look: ScarLook, ignore: { Instance }?)
	local point, hit = Fx.ground(position, ignore)
	if not point or not hit then
		return
	end
	local across = hit.Normal:Cross(direction).Unit
	local along = across:Cross(hit.Normal).Unit
	local center = point + hit.Normal * SCAR_LIFT
	local ends = {}
	for index, offset in { -0.5, 0.5 } do
		local attachment = Instance.new("Attachment")
		attachment.Name = "Vfx"
		attachment.Parent = hit.Instance
		attachment.WorldCFrame = CFrame.fromMatrix(center + along * offset * look.Length, along, across)
		Debris:AddItem(attachment, look.Life)
		ends[index] = attachment
	end
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = ends[1], ends[2]
	beam.FaceCamera = false
	beam.Segments = 1
	beam.Texture = LOOK.Cut
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength = 1
	beam.TextureSpeed = 0
	beam.Color = ColorSequence.new(look.Color)
	beam.Transparency = NumberSequence.new(look.Transparency)
	beam.LightEmission = 0
	beam.LightInfluence = 1
	beam.ZOffset = SCAR_ZOFFSET
	beam.Width0, beam.Width1 = look.Width, look.Width
	beam.Parent = ends[1]
	local closing =
		TweenInfo.new(look.Life * 0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, look.Life * 0.5)
	TweenService:Create(beam, closing, { Width0 = 0, Width1 = 0 }):Play()
end

return BladeArc
