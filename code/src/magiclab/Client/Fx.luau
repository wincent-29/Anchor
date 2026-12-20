--!strict
-- Pustaka efek: partikel bertekstur (`emit` sekali, `stream` terus), sapuan kuas, petir, pilar cahaya, cap tanah, puing.
-- Semua instance ditaruh di folder jurus dan dihapus bersama folder itu.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)

local TEXTURE = MagicConfig.Texture
local MODE = Enum.ParticleFlipbookMode

export type Props = { [string]: any }

local Fx = {}

-- Urutan nilai berjarak sama: S(0, 4, 2) = mulai 0, tengah 4, akhir 2.
function Fx.S(...: number): NumberSequence
	local values = { ... }
	if #values == 1 then
		return NumberSequence.new(values[1])
	end
	local points = {}
	for index, value in values do
		table.insert(points, NumberSequenceKeypoint.new((index - 1) / (#values - 1), value))
	end
	return NumberSequence.new(points)
end

function Fx.C(...: Color3): ColorSequence
	local colors = { ... }
	if #colors == 1 then
		return ColorSequence.new(colors[1])
	end
	local points = {}
	for index, color in colors do
		table.insert(points, ColorSequenceKeypoint.new((index - 1) / (#colors - 1), color))
	end
	return ColorSequence.new(points)
end

local S = Fx.S
local BASE: Props = {
	Enabled = false,
	Speed = NumberRange.new(0),
	Lifetime = NumberRange.new(0.5),
	Rotation = NumberRange.new(0, 360),
	LightInfluence = 0,
	LightEmission = 0,
	SpreadAngle = Vector2.new(180, 180),
	Transparency = S(0),
}
local function flipbook(texture: string, mode: Enum.ParticleFlipbookMode, fps: number?, extra: Props?): Props
	local props: Props =
		{ Texture = texture, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = mode }
	if fps then
		props.FlipbookFramerate = NumberRange.new(fps)
		props.FlipbookStartRandom = true
	end
	for key, value in extra or {} do
		props[key] = value
	end
	return props
end
-- Nama resep dasar = nama teksturnya. OneShot = satu putaran flipbook pas selama umur partikel.
local PRESETS: { [string]: Props } = {
	Glow = { Texture = TEXTURE.Glow, LightEmission = 1, Rotation = NumberRange.new(0) },
	StarFlare = { Texture = TEXTURE.StarFlare, LightEmission = 1, Rotation = NumberRange.new(0) },
	SpikeBurst = { Texture = TEXTURE.SpikeBurst, LightEmission = 1 },
	Shard = {
		Texture = TEXTURE.Shard,
		LightEmission = 1,
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Rotation = NumberRange.new(0),
	},
	Wisp = { Texture = TEXTURE.Wisp, RotSpeed = NumberRange.new(-420, -260) },
	EnergyBurst = flipbook(TEXTURE.EnergyBurst, MODE.OneShot, nil, { LightEmission = 0.8 }),
	RingBreak = flipbook(TEXTURE.RingBreak, MODE.OneShot, nil, { LightEmission = 1 }),
	-- Debu lembut bawaan Roblox: bank debu & kabut warna di belakang asap kartun
	Mist = { Texture = "rbxasset://textures/particles/smoke_main.dds", RotSpeed = NumberRange.new(-25, 25) },
	SmokeA = flipbook(TEXTURE.SmokeA, MODE.OneShot),
	SmokePuff = flipbook(TEXTURE.SmokePuff, MODE.OneShot),
	GroundNet = flipbook(TEXTURE.GroundNet, MODE.OneShot, nil, { LightEmission = 1 }),
	LightningArcs = flipbook(TEXTURE.LightningArcs, MODE.Random, 18, { LightEmission = 1 }),
	SpikedCore = flipbook(TEXTURE.SpikedCore, MODE.Loop, 22, { LightEmission = 1 }),
	StripedSphere = flipbook(
		TEXTURE.StripedSphere,
		MODE.Loop,
		24,
		{ LightEmission = 0.3, Rotation = NumberRange.new(0) }
	),
	Butterfly = flipbook(TEXTURE.Butterfly, MODE.Loop, 22, {
		LightEmission = 0.25,
		Brightness = 1.3,
		Rotation = NumberRange.new(-50, 50),
		RotSpeed = NumberRange.new(-70, 70),
		Drag = 1.6,
		Acceleration = Vector3.new(0, 4, 0),
	}),
}

-- Titik tak terlihat tempat partikel lahir. `size` > 1 = lahir tersebar di dalam volumenya.
function Fx.point(folder: Instance, cframe: CFrame | Vector3, size: Vector3?): Part
	local part = Instance.new("Part")
	part.Name = "Point"
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch, part.CastShadow = false, false, false, false
	part.Transparency = 1
	part.Size = size or Vector3.new(0.1, 0.1, 0.1)
	part.CFrame = if typeof(cframe) == "Vector3" then CFrame.new(cframe) else cframe
	part.Parent = folder
	return part
end

function Fx.stream(parent: Instance, preset: string, rate: number, props: Props?): ParticleEmitter
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = preset
	for _, source in { BASE, PRESETS[preset], props or {} } do
		for key, value in source do
			if key == "Flat" then -- rebah di tanah: menghadap arah geraknya (ke atas), nyaris tidak bergerak
				emitter.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
				emitter.EmissionDirection = Enum.NormalId.Top
				emitter.SpreadAngle = Vector2.zero
				emitter.Speed = NumberRange.new(0.02)
			else
				(emitter :: any)[key] = value
			end
		end
	end
	emitter.Rate = rate
	emitter.Enabled = rate > 0
	emitter.Parent = parent
	return emitter
end

function Fx.emit(parent: Instance, preset: string, count: number, props: Props?): ParticleEmitter
	local emitter = Fx.stream(parent, preset, 0, props)
	emitter:Emit(count)
	return emitter
end

function Fx.tween(
	instance: Instance,
	time: number,
	goal: Props,
	style: Enum.EasingStyle?,
	direction: Enum.EasingDirection?
): Tween
	local info = TweenInfo.new(time, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out)
	local tween = TweenService:Create(instance, info, goal)
	tween:Play()
	return tween
end

local function attachment(folder: Instance, position: Vector3): Attachment
	local host = folder:FindFirstChild("BeamHost") :: Part?
	if not host then
		local created = Fx.point(folder, CFrame.identity)
		created.Name = "BeamHost"
		host = created
	end
	local result = Instance.new("Attachment")
	result.Position = position
	result.Parent = host
	return result
end

-- Pita menghadap kamera dari `from` ke `to`; titiknya boleh digeser tiap frame lewat `Ends`.
export type Ribbon = { Beam: Beam, From: Attachment, To: Attachment }
function Fx.ribbon(
	folder: Instance,
	from: Vector3,
	to: Vector3,
	width: number,
	color: ColorSequence,
	props: Props?
): Ribbon
	local a, b = attachment(folder, from), attachment(folder, to)
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a, b
	beam.Width0, beam.Width1 = width, width
	beam.Color = color
	beam.FaceCamera = true
	beam.LightInfluence = 0
	beam.LightEmission = 1
	beam.Segments = 1
	beam.Transparency = S(0)
	for key, value in props or {} do
		(beam :: any)[key] = value
	end
	beam.Parent = a.Parent
	return { Beam = beam, From = a, To = b }
end

function Fx.fadeRibbon(ribbon: Ribbon, time: number, width: number?)
	local goal: Props = { Width0 = width or 0, Width1 = width or 0 }
	Fx.tween(ribbon.Beam, time, goal).Completed:Once(function()
		ribbon.Beam.Enabled = false
	end)
end

-- Petir zig-zag: inti putih + cahaya berwarna. `set` mengacak ulang bentuknya (panggil beberapa kali per detik).
export type Bolt = { set: (Vector3, Vector3, number?) -> (), hide: () -> () }
local BOLT_PARTS = 7
function Fx.bolt(folder: Instance, color: Color3, width: number): Bolt
	local joints: { Attachment } = {}
	local beams: { Beam } = {}
	for index = 0, BOLT_PARTS do
		joints[index + 1] = attachment(folder, Vector3.zero)
	end
	for index = 1, BOLT_PARTS do
		for layer = 1, 2 do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = joints[index], joints[index + 1]
			beam.FaceCamera = true
			beam.Segments = 1
			beam.LightEmission, beam.LightInfluence = 1, 0
			beam.Color = ColorSequence.new(if layer == 1 then color else Color3.new(1, 1, 1))
			beam.Transparency = S(if layer == 1 then 0.25 else 0)
			beam.Brightness = if layer == 1 then 3 else 5
			beam.ZOffset = layer * 0.1
			local thick = width * (if layer == 1 then 1 else 0.42)
			beam.Width0 = thick * (1 - (index - 1) / BOLT_PARTS * 0.75)
			beam.Width1 = thick * (1 - index / BOLT_PARTS * 0.75)
			beam.Enabled = false
			beam.Parent = joints[1].Parent
			table.insert(beams, beam)
		end
	end
	local shown = false
	local function show(visible: boolean)
		if shown ~= visible then
			shown = visible
			for _, beam in beams do
				beam.Enabled = visible
			end
		end
	end
	return {
		set = function(from: Vector3, to: Vector3, jitter: number?)
			local length = (to - from).Magnitude
			local amount = length * (jitter or 0.12)
			for index = 0, BOLT_PARTS do
				local position = from:Lerp(to, index / BOLT_PARTS)
				if index > 0 and index < BOLT_PARTS then
					position += Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 2 * amount
				end
				joints[index + 1].Position = position
			end
			show(true)
		end,
		hide = function()
			show(false)
		end,
	}
end

-- Pilar cahaya tegak yang menipis lalu hilang.
function Fx.lightPillar(folder: Instance, base: Vector3, height: number, width: number, color: Color3, time: number)
	for layer = 1, 2 do
		local ribbon = Fx.ribbon(
			folder,
			base,
			base + Vector3.yAxis * height,
			width * (if layer == 1 then 1 else 0.4),
			ColorSequence.new(if layer == 1 then color else Color3.new(1, 1, 1)),
			{ Transparency = S(if layer == 1 then 0.3 else 0, 0.2, 1), Brightness = 4, ZOffset = layer * 0.2 }
		)
		Fx.fadeRibbon(ribbon, time)
	end
end

-- Gambar rebah di tanah yang diam di tempat (retakan, bekas gosong, cahaya).
function Fx.groundMark(
	folder: Instance,
	position: Vector3,
	size: number,
	texture: string,
	color: Color3,
	hold: number,
	fade: number
)
	local part =
		Fx.point(folder, CFrame.new(position + Vector3.yAxis * 0.06) * CFrame.Angles(0, math.random() * 6.28, 0))
	part.Size = Vector3.new(size * 0.4, 0.05, size * 0.4)
	local decal = Instance.new("Decal")
	decal.Face = Enum.NormalId.Top
	decal.Texture = texture
	decal.Color3 = color
	decal.Parent = part
	Fx.tween(part, 0.18, { Size = Vector3.new(size, 0.05, size) }, Enum.EasingStyle.Back)
	task.delay(hold, function()
		if decal.Parent then
			Fx.tween(decal, fade, { Transparency = 1 })
		end
	end)
end

-- Bongkah tanah terlempar; fisika klien, memantul di lantai, lalu mengecil.
function Fx.rocks(
	folder: Instance,
	position: Vector3,
	count: number,
	radius: number,
	speed: number,
	size: number,
	color: Color3
)
	for _ = 1, math.floor(count * MagicConfig.DebrisScale) do
		local angle, spread = math.random() * math.pi * 2, math.random()
		local out = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local rock = Instance.new("Part")
		rock.Name = "Debris"
		local scale = size * (0.2 + math.random() ^ 2.5 * 1.1) -- banyak serpihan kecil, sedikit bongkah besar
		rock.Size = Vector3.new(scale, scale * (0.6 + math.random() * 0.4), scale * (0.6 + math.random() * 0.5))
		rock.Color = color:Lerp(Color3.new(0, 0, 0), math.random() * 0.35)
		rock.Material = Enum.Material.Slate
		rock.CanQuery, rock.CanTouch = false, false
		rock.CollisionGroup = "Default"
		rock.CFrame = CFrame.new(position + out * radius * spread + Vector3.yAxis * (scale + 0.5))
			* CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		rock.AssemblyLinearVelocity = out * speed * (0.35 + spread * 0.6)
			+ Vector3.yAxis * speed * (0.7 + math.random() * 0.7)
		rock.AssemblyAngularVelocity = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 30
		rock.Parent = folder
		task.delay(1.3 + math.random() * 0.8, function()
			if rock.Parent then
				rock.CanCollide = false
				Fx.tween(rock, 0.4, { Size = Vector3.one * 0.05 }).Completed:Once(function()
					rock:Destroy()
				end)
			end
		end)
	end
end

-- Posisi acak di lingkaran tanah.
function Fx.onGround(center: Vector3, minRadius: number, maxRadius: number): Vector3
	local angle, radius = math.random() * math.pi * 2, minRadius + math.random() * (maxRadius - minRadius)
	return center + Vector3.new(math.cos(angle) * radius, 0.15, math.sin(angle) * radius)
end

-- Tirai hitam tepat di depan kamera: dunia hilang, hanya partikel ber-ZOffset besar yang tampak menyala di depannya.
function Fx.veil(folder: Instance): Part
	local part = Fx.point(folder, CFrame.identity)
	part.Size = Vector3.new(80, 60, 0.05)
	part.Color = Color3.new()
	part.Material = Enum.Material.Neon
	return part
end

-- Tampilkan tiap tekstur sekali supaya jurus pertama langsung lengkap. Ukurannya harus besar (hampir bening):
-- partikel mungil hanya memuat versi buram tekstur, lalu flipbook tampil kotak-kotak saat pertama dipakai.
function Fx.warmUp(folder: Instance, position: Vector3)
	local point = Fx.point(folder, position)
	for preset in PRESETS do
		Fx.stream(point, preset, 4, { Size = S(12), Transparency = S(0.99), Lifetime = NumberRange.new(0.5) })
	end
	Fx.ribbon(
		folder,
		position,
		position + Vector3.xAxis * 0.1,
		0.02,
		Fx.C(Color3.new()),
		{ Texture = TEXTURE.BrushStreak }
	)
end

return Fx
