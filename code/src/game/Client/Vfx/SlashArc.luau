--!strict
-- Sabit tebasan di udara untuk jurus: dua pita Beam saling tegak lurus (muka sabit + ketebalannya), jadi tetap berisi dari
-- samping, tidak seperti stiker. Terbentuk mengikuti ayunan, lalu ekornya menyusul kepala sambil memudar.
--   SlashArc.play(pusat, look, calm)   pusat: -Z = arah serangan, X = arah sapuan (dari +X ke -X); radius & lama: look
--   SlashArc.play(pusat, look, calm, part)   sabitnya ikut `part` (badan yang sedang melesat)
-- Tidak menyala sendiri: lampunya urusan pemanggil (LightPool).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

export type Look = {
	Image: string,
	Color: Color3,
	Edge: Color3, -- warna saat memudar
	Radius: number, -- studs sampai tepi luar
	Width: number, -- lebar muka sabit (studs)
	Depth: number, -- ketebalan (studs)
	Degrees: number, -- panjang busur
	Sweep: number, -- dtk sampai busur penuh
	Fade: number, -- dtk memudar sesudahnya
	Transparency: number,
	Emission: number,
}
type Ribbon = { From: Attachment, To: Attachment, Beam: Beam, Flat: boolean }
type Arc = {
	Center: CFrame,
	Follow: BasePart?,
	Offset: CFrame,
	Look: Look,
	Start: number,
	Faint: number,
	Ribbons: { Ribbon },
}

local SEGMENTS = 16
local TAIL = 0.6 -- bagian busur yang sudah dilalui ekor saat efek habis
local MIN_DEGREES = 4
local WARM = { Width = 0.02, Transparency = 0.95, Distance = 4, Seconds = 15 }

local SlashArc = {}

local arcs: { Arc } = {}
local connection: RBXScriptConnection? = nil

local function point(): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = "Vfx"
	attachment.Parent = Workspace.Terrain
	return attachment
end

local function ribbon(look: Look, flat: boolean): Ribbon
	local from, to = point(), point()
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = from, to
	beam.Segments = SEGMENTS
	beam.Texture = look.Image
	beam.TextureMode = Enum.TextureMode.Stretch
	beam.TextureLength = 1
	beam.TextureSpeed = 0
	beam.FaceCamera = false
	beam.LightEmission = look.Emission
	beam.LightInfluence = 0
	local width = if flat then look.Width else look.Depth
	beam.Width0, beam.Width1 = width, width
	beam.Transparency = NumberSequence.new(1)
	beam.Parent = from
	return { From = from, To = to, Beam = beam, Flat = flat }
end

local function remove(arc: Arc)
	for _, item in arc.Ribbons do
		item.From:Destroy() -- Beam anaknya ikut
		item.To:Destroy()
	end
end

-- Titik di busur, `degrees` dari arah serangan (+ = sisi awal sapuan). X = garis singgung, Y = arah lebar pita.
local function at(arc: Arc, degrees: number, flat: boolean): CFrame
	local look = arc.Look
	local spin = arc.Center * CFrame.Angles(0, -math.rad(degrees), 0)
	local out, normal = spin.LookVector, spin.UpVector
	local radius = if flat then look.Radius - look.Width / 2 else look.Radius - look.Depth / 2
	return CFrame.fromMatrix(spin.Position + out * radius, -spin.RightVector, if flat then out else normal)
end

local function draw(arc: Arc, age: number)
	local look = arc.Look
	local half = look.Degrees / 2
	local grown = 1 - (1 - math.min(age / look.Sweep, 1)) ^ 2
	local gone = math.clamp((age - look.Sweep) / look.Fade, 0, 1)
	local first = half - look.Degrees * TAIL * gone ^ 1.5
	local last = math.min(half - look.Degrees * grown, first - MIN_DEGREES)
	local color = ColorSequence.new(look.Color:Lerp(look.Edge, gone))
	local clear = math.min(look.Transparency + (1 - look.Transparency) * gone ^ 1.5 + arc.Faint, 1)
	for _, item in arc.Ribbons do
		item.From.WorldCFrame, item.To.WorldCFrame = at(arc, first, item.Flat), at(arc, last, item.Flat)
		-- Panjang tuas Bezier supaya kurvanya jadi busur lingkaran.
		local radius = look.Radius - (if item.Flat then look.Width else look.Depth) / 2
		local curve = radius * 4 / 3 * math.tan(math.rad(first - last) / 4)
		item.Beam.CurveSize0, item.Beam.CurveSize1 = curve, curve
		item.Beam.Color = color
		item.Beam.Transparency = NumberSequence.new(clear)
	end
end

local function step()
	local now = os.clock()
	for index = #arcs, 1, -1 do
		local arc = arcs[index]
		local age = now - arc.Start
		if age >= arc.Look.Sweep + arc.Look.Fade then
			remove(arc)
			table.remove(arcs, index)
		else
			if arc.Follow then
				arc.Center = arc.Follow.CFrame * arc.Offset
			end
			draw(arc, age)
		end
	end
	if #arcs == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

function SlashArc.play(center: CFrame, look: Look, calm: boolean?, follow: BasePart?)
	local arc: Arc = {
		Center = center,
		Follow = follow,
		Offset = if follow then follow.CFrame:ToObjectSpace(center) else CFrame.identity,
		Look = look,
		Start = os.clock(),
		Faint = if calm then VfxConfig.Others.Transparency else 0,
		Ribbons = { ribbon(look, true), ribbon(look, false) },
	}
	table.insert(arcs, arc)
	draw(arc, 0)
	if not connection then
		connection = RunService.RenderStepped:Connect(step)
	end
end

-- Tekstur Beam baru siap setelah pernah digambar: digambar hampir bening di depan kamera sejak awal (sama dengan Shockwave).
function SlashArc.warm(look: Look)
	task.spawn(function()
		local item = ribbon(look, true)
		item.Beam.Width0, item.Beam.Width1 = WARM.Width, WARM.Width
		item.Beam.Transparency = NumberSequence.new(WARM.Transparency)
		local started = os.clock()
		while os.clock() - started < WARM.Seconds do
			local camera = Workspace.CurrentCamera
			if camera then
				local front = camera.CFrame * CFrame.new(0, 0, -WARM.Distance)
				item.From.WorldCFrame, item.To.WorldCFrame = front, front * CFrame.new(WARM.Width, 0, 0)
			end
			RunService.RenderStepped:Wait()
		end
		item.From:Destroy()
		item.To:Destroy()
	end)
end

return SlashArc
