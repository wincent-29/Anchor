--!strict
-- Warna & potongan efek yang dipakai bersama oleh 4 jurus kupu-kupu (merah-hitam) dan Thunder Sphere (putih-biru-ungu).

local Fx = require(script.Parent.Parent.Fx)
local C, S = Fx.C, Fx.S

-- Merah menyala penuh (additive) jadi pucat di siang hari; hanya warna petir yang boleh.
local function emission(color: Color3): number
	return if color.B > 0.8 then 1 else 0.3
end

local Palette = {
	White = Color3.new(1, 1, 1),
	Pink = Color3.fromRGB(255, 120, 170),
	Magenta = Color3.fromRGB(255, 30, 100),
	Red = Color3.fromRGB(225, 12, 34),
	DeepRed = Color3.fromRGB(120, 4, 20),
	Orange = Color3.fromRGB(255, 110, 50),
	Black = Color3.fromRGB(12, 4, 10),
	Sand = Color3.fromRGB(236, 216, 176),
	Rock = Color3.fromRGB(168, 142, 108),
	Violet = Color3.fromRGB(130, 80, 255),
	Blue = Color3.fromRGB(50, 110, 255),
	Cyan = Color3.fromRGB(110, 230, 255),
	Dusk = Color3.fromRGB(70, 62, 96),
}

-- Kupu-kupu beterbangan: tiga warna, yang besar lebih sedikit. `parent` = titik atau volume.
function Palette.butterflies(parent: Instance, count: number, speed: number, size: number, life: number)
	local kinds = { { Palette.Red, 0.6, 1 }, { Palette.Orange, 0.15, 0.7 }, { Palette.Magenta, 0.25, 1.15 } }
	for _, kind in kinds :: { { any } } do
		local scale = size * kind[3]
		Fx.emit(parent, "Butterfly", math.ceil(count * kind[2]), {
			Color = C(kind[1]),
			Speed = NumberRange.new(speed * 0.35, speed),
			Lifetime = NumberRange.new(life * 0.55, life),
			Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, scale * 0.3),
				NumberSequenceKeypoint.new(0.15, scale, scale * 0.4),
				NumberSequenceKeypoint.new(0.75, scale * 0.8, scale * 0.3),
				NumberSequenceKeypoint.new(1, 0),
			}),
			ZOffset = 2,
		})
	end
end

-- Awan kartun datar yang meledak keluar lalu tercabik (bentuknya dari flipbook).
function Palette.puffs(
	parent: Instance,
	count: number,
	color: ColorSequence,
	speed: number,
	size: number,
	life: number,
	extra: Fx.Props?
)
	local props: Fx.Props = {
		Color = color,
		Speed = NumberRange.new(speed * 0.5, speed),
		Drag = 5,
		Lifetime = NumberRange.new(life * 0.7, life),
		Size = S(size * 0.45, size * 0.95, size * 1.1),
		RotSpeed = NumberRange.new(-40, 40),
	}
	for key, value in extra or {} do
		props[key] = value
	end
	Fx.emit(parent, "SmokePuff", count, props)
end

-- Badan ledakan merah: gumpalan kecil beraneka warna (merah, gelap, hitam, krem) di atas kabut merah lembut.
function Palette.cloud(parent: Instance, count: number, speed: number, size: number, life: number)
	Fx.emit(parent, "Mist", math.ceil(count * 0.6), {
		Color = C(Palette.Red, Palette.DeepRed),
		Speed = NumberRange.new(speed * 0.3, speed * 0.8),
		Drag = 5,
		Lifetime = NumberRange.new(life * 0.8, life * 1.3),
		Size = S(size, size * 2.2),
		Transparency = S(0.2, 0.55, 1),
		ZOffset = -2,
	})
	local kinds = {
		{ Palette.Red, Palette.DeepRed, 0.35, 1, 2 },
		{ Palette.Magenta, Palette.Red, 0.2, 0.75, 3 },
		{ Palette.Black, Palette.Black, 0.3, 1.15, 1 },
		{ Palette.Sand, Palette.Rock, 0.2, 0.8, 0 },
	}
	for _, kind in kinds :: { { any } } do
		Palette.puffs(parent, math.ceil(count * kind[3]), C(kind[1], kind[2]), speed, size * kind[4], life, {
			Transparency = S(0.05, 0.15, 0.4),
			ZOffset = kind[5],
		})
	end
end

-- Debu pasir menyapu tanah ke segala arah.
function Palette.dust(folder: Instance, position: Vector3, count: number, speed: number, size: number)
	local ring = Fx.point(folder, position + Vector3.yAxis * 0.8, Vector3.new(2, 0.2, 2))
	local flat: Fx.Props = { SpreadAngle = Vector2.new(180, 0), EmissionDirection = Enum.NormalId.Front }
	Fx.emit(ring, "Mist", count * 2, {
		Color = C(Palette.Sand),
		Speed = NumberRange.new(speed * 0.4, speed * 1.2),
		Drag = 4,
		Lifetime = NumberRange.new(0.9, 1.9),
		Size = S(size * 0.6, size * 1.7, size * 2.3),
		Transparency = S(0.25, 0.6, 1),
		LightInfluence = 0.6,
		SpreadAngle = flat.SpreadAngle,
		EmissionDirection = flat.EmissionDirection,
	})
	flat.Transparency = S(0.1, 0.4, 0.9)
	flat.LightInfluence = 0.6
	Palette.puffs(ring, math.ceil(count * 0.6), C(Palette.Sand), speed * 0.8, size * 0.6, 0.9, flat)
end

-- Pecahan cahaya memanjang searah lemparannya.
function Palette.shards(parent: Instance, count: number, color: Color3, speed: number, size: number, life: number)
	Fx.emit(parent, "Shard", count, {
		Color = C(Palette.White, color, color),
		LightEmission = emission(color),
		Brightness = 3,
		Speed = NumberRange.new(speed * 0.4, speed),
		Drag = 4,
		Lifetime = NumberRange.new(life * 0.4, life),
		Size = S(size, size * 0.7, 0),
		Squash = S(0.6),
	})
end

-- Cincin kejut: rebah di tanah (`flat`) atau menghadap kamera.
function Palette.ring(
	parent: Instance,
	color: Color3,
	from: number,
	to: number,
	time: number,
	flat: boolean?,
	zOffset: number?
)
	Fx.emit(parent, "RingBreak", 1, {
		Color = if color.B > 0.8 then C(Palette.White, color, color) else C(color),
		LightEmission = emission(color),
		Brightness = 3,
		Lifetime = NumberRange.new(time),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, from),
			NumberSequenceKeypoint.new(0.25, from + (to - from) * 0.62),
			NumberSequenceKeypoint.new(1, to),
		}),
		Flat = flat or nil,
		ZOffset = zOffset or 1,
	})
end

function Palette.glow(
	parent: Instance,
	color: Color3,
	from: number,
	to: number,
	time: number,
	brightness: number?,
	zOffset: number?
)
	Fx.emit(parent, "Glow", 1, {
		Color = C(color),
		LightEmission = if color.B > 0.8 then 1 else 0.6,
		Brightness = brightness or 2,
		Lifetime = NumberRange.new(time),
		Size = S(from, to),
		Transparency = S(0, 0.2, 1),
		ZOffset = zOffset or 0,
	})
end

-- Bintang 4 sudut: melebar sekejap lalu menyempit.
function Palette.star(parent: Instance, color: Color3, size: number, time: number)
	for layer, tint in { color, Palette.White } do
		local scale = size * (if layer == 1 then 1 else 0.62)
		Fx.emit(parent, "StarFlare", 1, {
			Color = C(tint),
			LightEmission = emission(tint),
			Brightness = if layer == 1 then 2.5 else 4,
			Lifetime = NumberRange.new(time),
			Size = S(scale * 0.3, scale, scale * 0.15),
			ZOffset = 4 + layer,
		})
	end
end

return Palette
