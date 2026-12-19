--!strict
-- Layout polos Fortress: dijalani & dinilai dulu, baru dibuat modelnya di Blender skala 1:1 (vault Content_Workflow 2.4).
-- Position = titik tengah ALAS blok, relatif pusat permukaan tanah Fort (laut = Y -4). Satuan studs.
-- Denah: dermaga di -Z, pantai di +X. Tiga teras: halaman depan (Y 0) -> halaman tengah (Y 16) -> benteng utama (Y 30),
--   atap benteng utama + Beacon di Y 46.
-- Meriam & Workshop: FortBuildsConfig.Sites. Retakan: FortressConfig.Sections. Merchant: MerchantConfig.

export type Block = {
	Name: string,
	Size: Vector3,
	Position: Vector3,
	Shape: string?, -- "Ramp" = tanjakan; bagian tertinggi di +Z sebelum diputar Yaw
	Yaw: number?, -- derajat
	Count: number?, -- buat berderet sebanyak ini
	Step: Vector3?, -- jarak antar salinannya
	Tone: string?, -- kunci Tones (bawaan "Wall")
	Label: string?, -- tulisan di atas blok
}

local LIP = Vector3.new(0, 1.5, 1.5) -- pagar rendah di tepi tembok
local MERLON = Vector3.new(3, 2, 1.5) -- gigi tembok di atas pagar
local MERLON_STEP = 6

local blocks: { Block } = {}

local function add(block: Block)
	table.insert(blocks, block)
end

-- Pagar bergerigi dari satu titik ke titik lain.
local function battlement(from: Vector3, to: Vector3)
	local span = to - from
	local length = span.Magnitude
	local direction = span.Unit
	local yaw = math.deg(math.atan2(-direction.Z, direction.X))
	add({
		Name = "Lip",
		Size = LIP + Vector3.new(length, 0, 0),
		Position = from + span / 2,
		Yaw = yaw,
		Tone = "Edge",
	})
	local count = math.floor(length / MERLON_STEP)
	if count > 0 then
		local margin = (length - (count - 1) * MERLON_STEP) / 2
		add({
			Name = "Merlon",
			Size = MERLON,
			Position = from + direction * margin + Vector3.new(0, LIP.Y, 0),
			Yaw = yaw,
			Count = count,
			Step = direction * MERLON_STEP,
			Tone = "Edge",
		})
	end
end

-- Menara sudut menyerong 45 derajat; sisi yang menghadap laut dibiarkan terbuka untuk meriam.
local function bastion(x: number, z: number, outX: number, outZ: number)
	add({
		Name = "Bastion",
		Size = Vector3.new(24, 28, 24),
		Position = Vector3.new(x, -12, z),
		Yaw = 45,
		Tone = "Walk",
	})
	battlement(Vector3.new(x, 16, z + outZ * 16), Vector3.new(x - outX * 9, 16, z + outZ * 7))
	battlement(Vector3.new(x + outX * 16, 16, z), Vector3.new(x + outX * 7, 16, z - outZ * 9))
end

-- ===== Teras 1: tembok luar & halaman depan (Y 0; tembok 16, jalan di atasnya selebar 10) =====
add({ Name = "FrontWall", Size = Vector3.new(77, 16, 10), Position = Vector3.new(-65.5, 0, -79), Tone = "Walk" })
add({ Name = "FrontWall", Size = Vector3.new(69, 16, 10), Position = Vector3.new(21.5, 0, -79), Tone = "Walk" })
add({ Name = "MainGateTop", Size = Vector3.new(14, 4, 10), Position = Vector3.new(-20, 12, -79), Tone = "Walk" })
add({ Name = "WestWall", Size = Vector3.new(10, 16, 162), Position = Vector3.new(-99, 0, 7), Tone = "Walk" })
add({ Name = "EastWall", Size = Vector3.new(10, 16, 37), Position = Vector3.new(51, 0, -65.5), Tone = "Walk" })
add({ Name = "EastWall", Size = Vector3.new(10, 16, 121), Position = Vector3.new(51, 0, 27.5), Tone = "Walk" })
add({ Name = "BeachGateTop", Size = Vector3.new(10, 4, 14), Position = Vector3.new(51, 12, -40), Tone = "Walk" })
add({ Name = "BackWall", Size = Vector3.new(22, 16, 10), Position = Vector3.new(35, 0, 83), Tone = "Walk" })
bastion(-99, -79, -1, -1)
bastion(51, -79, 1, -1)
bastion(-102, 88, -1, 1)
bastion(51, 83, 1, 1)
battlement(Vector3.new(-82, 16, -83.25), Vector3.new(34, 16, -83.25))
battlement(Vector3.new(-103.25, 16, -62), Vector3.new(-103.25, 16, 70))
battlement(Vector3.new(55.25, 16, -62), Vector3.new(55.25, 16, 43))
battlement(Vector3.new(55.25, 16, 57), Vector3.new(55.25, 16, 66))

-- Tanjakan dari halaman depan ke tembok pantai.
add({
	Name = "WallRamp",
	Shape = "Ramp",
	Size = Vector3.new(10, 16, 28),
	Position = Vector3.new(41, 0, -18),
	Tone = "Walk",
})
add({ Name = "WallLanding", Size = Vector3.new(10, 16, 12), Position = Vector3.new(41, 0, 2), Tone = "Walk" })

add({
	Name = "Blacksmith",
	Size = Vector3.new(12, 8, 10),
	Position = Vector3.new(-82, 0, -62),
	Tone = "Edge",
	Label = "Blacksmith (soon)",
})
add({
	Name = "Shipwright",
	Size = Vector3.new(12, 8, 10),
	Position = Vector3.new(-70, 0, -32),
	Tone = "Edge",
	Label = "Shipwright (soon)",
})

-- ===== Teras 2: halaman tengah (Y 16) =====
add({ Name = "MiddleTerrace", Size = Vector3.new(118, 16, 112), Position = Vector3.new(-35, 0, 32), Tone = "Walk" })
add({
	Name = "GrandStair",
	Shape = "Ramp",
	Size = Vector3.new(16, 16, 28),
	Position = Vector3.new(-20, 0, -38),
	Tone = "Pad",
})
battlement(Vector3.new(-94, 16, -23.25), Vector3.new(-28, 16, -23.25))
battlement(Vector3.new(-12, 16, -23.25), Vector3.new(24, 16, -23.25))
battlement(Vector3.new(23.25, 16, -22), Vector3.new(23.25, 16, 77))
battlement(Vector3.new(-30, 16, 87.25), Vector3.new(34, 16, 87.25))
add({ Name = "StairTurret", Size = Vector3.new(7, 11, 7), Position = Vector3.new(-32.5, 16, -20.5) })
add({ Name = "StairTurret", Size = Vector3.new(7, 11, 7), Position = Vector3.new(-7.5, 16, -20.5) })
add({
	Name = "Barracks",
	Size = Vector3.new(14, 10, 18),
	Position = Vector3.new(13, 16, 10),
	Tone = "Edge",
	Label = "Barracks (soon)",
})
add({
	Name = "Workshop",
	Size = Vector3.new(12, 10, 14),
	Position = Vector3.new(14, 16, 42),
	Tone = "Edge",
	Label = "Workshop",
})
add({
	Name = "Storehouse",
	Size = Vector3.new(22, 12, 12),
	Position = Vector3.new(0, 16, 78),
	Tone = "Edge",
	Label = "Storehouse",
})

-- ===== Teras 3: benteng utama (Y 30) =====
add({ Name = "UpperTerrace", Size = Vector3.new(64, 14, 54), Position = Vector3.new(-62, 16, 61), Tone = "Walk" })
add({
	Name = "UpperStair",
	Shape = "Ramp",
	Size = Vector3.new(12, 14, 26),
	Position = Vector3.new(-62, 16, 21),
	Tone = "Pad",
})
battlement(Vector3.new(-94, 30, 34.75), Vector3.new(-68, 30, 34.75))
battlement(Vector3.new(-56, 30, 34.75), Vector3.new(-30, 30, 34.75))
battlement(Vector3.new(-30.75, 30, 36), Vector3.new(-30.75, 30, 62))
battlement(Vector3.new(-30.75, 30, 79), Vector3.new(-30.75, 30, 88))
battlement(Vector3.new(-45, 30, 87.25), Vector3.new(-32, 30, 87.25))

-- Benteng berongga: pintu di depan, tanjakan di dinding belakang naik ke atap.
add({ Name = "KeepBack", Size = Vector3.new(40, 16, 3), Position = Vector3.new(-70, 30, 86.5) })
add({ Name = "KeepSide", Size = Vector3.new(3, 16, 30), Position = Vector3.new(-88.5, 30, 70) })
add({ Name = "KeepSide", Size = Vector3.new(3, 16, 30), Position = Vector3.new(-51.5, 30, 70) })
add({ Name = "KeepFront", Size = Vector3.new(14, 16, 3), Position = Vector3.new(-83, 30, 53.5) })
add({ Name = "KeepFront", Size = Vector3.new(14, 16, 3), Position = Vector3.new(-57, 30, 53.5) })
add({ Name = "KeepDoorTop", Size = Vector3.new(12, 4, 3), Position = Vector3.new(-70, 42, 53.5) })
add({
	Name = "KeepStair",
	Shape = "Ramp",
	Yaw = -90,
	Size = Vector3.new(8, 16, 24),
	Position = Vector3.new(-70, 30, 81),
	Tone = "Pad",
})
add({ Name = "KeepLanding", Size = Vector3.new(5, 16, 8), Position = Vector3.new(-84.5, 30, 81), Tone = "Walk" })
add({ Name = "KeepRoof", Size = Vector3.new(34, 2, 22), Position = Vector3.new(-70, 44, 66), Tone = "Walk" })
add({ Name = "KeepRoof", Size = Vector3.new(9, 2, 8), Position = Vector3.new(-57.5, 44, 81), Tone = "Walk" })
battlement(Vector3.new(-86, 46, 52.75), Vector3.new(-79, 46, 52.75))
battlement(Vector3.new(-65, 46, 52.75), Vector3.new(-54, 46, 52.75))
battlement(Vector3.new(-86, 46, 87.25), Vector3.new(-54, 46, 87.25))
battlement(Vector3.new(-89.25, 46, 56), Vector3.new(-89.25, 46, 84))
battlement(Vector3.new(-50.75, 46, 56), Vector3.new(-50.75, 46, 84))
add({ Name = "KeepTurret", Size = Vector3.new(8, 26, 8), Position = Vector3.new(-49, 30, 51) })
add({ Name = "KeepTurret", Size = Vector3.new(8, 26, 8), Position = Vector3.new(-49, 30, 89) })
add({ Name = "KeepTurret", Size = Vector3.new(8, 26, 8), Position = Vector3.new(-91, 30, 51) })
add({ Name = "FlagTurret", Size = Vector3.new(8, 36, 8), Position = Vector3.new(-91, 30, 89) })
add({ Name = "FlagPole", Size = Vector3.new(1, 22, 1), Position = Vector3.new(-91, 66, 89), Tone = "Edge" })
add({ Name = "Flag", Size = Vector3.new(14, 7, 0.5), Position = Vector3.new(-83.5, 80, 89), Tone = "Pad" })

-- ===== Pantai (+X): musuh darat mendarat di sini =====
add({ Name = "BeachSand", Size = Vector3.new(54, 0.2, 160), Position = Vector3.new(83, 0, 10), Tone = "Beach" })
add({
	Name = "BeachSlope",
	Shape = "Ramp",
	Yaw = -90,
	Size = Vector3.new(130, 7, 18),
	Position = Vector3.new(119, -7, 15),
	Tone = "Beach",
	Label = "Beach",
})
-- Jalur samping: reruntuhan batu dari pantai ke atas tembok.
add({
	Name = "RubbleRamp",
	Shape = "Ramp",
	Yaw = -90,
	Size = Vector3.new(12, 16, 30),
	Position = Vector3.new(71, 0, 50),
	Tone = "Rock",
})
for _, spot in { Vector3.new(80, 0, -56), Vector3.new(92, 0, -22), Vector3.new(84, 0, 12) } do
	add({ Name = "Barricade", Size = Vector3.new(2, 4, 16), Position = spot, Tone = "Edge" })
end

-- ===== Batu karang di kaki kastil =====
local rocks: { { any } } = {
	{ Vector3.new(-106, -12, -40), Vector3.new(26, 14, 44), 18 },
	{ Vector3.new(-108, -12, 20), Vector3.new(24, 20, 50), -12 },
	{ Vector3.new(-70, -12, 98), Vector3.new(54, 18, 22), 10 },
	{ Vector3.new(-6, -12, 100), Vector3.new(60, 13, 20), -9 },
	{ Vector3.new(-66, -12, -98), Vector3.new(50, 13, 20), 9 },
	{ Vector3.new(40, -12, -98), Vector3.new(56, 15, 20), -11 },
	{ Vector3.new(102, -12, -78), Vector3.new(30, 26, 34), 24 },
	{ Vector3.new(96, -12, 96), Vector3.new(38, 22, 24), -20 },
}
for _, rock in rocks do
	add({ Name = "Rock", Position = rock[1], Size = rock[2], Yaw = rock[3], Tone = "Rock" })
end

-- ===== Dermaga =====
add({ Name = "Pier", Size = Vector3.new(14, 1, 55), Position = Vector3.new(-20, -1, -127.5), Tone = "Pad" })
for _, x in { -27, -13 } do
	for _, z in { -110, -154 } do
		add({ Name = "PierPost", Size = Vector3.new(2, 14, 2), Position = Vector3.new(x, -12, z), Tone = "Edge" })
	end
end

return {
	-- Abu-abu berbeda terang supaya bentuk terbaca tanpa warna & tekstur.
	Tones = {
		Wall = Color3.fromRGB(150, 150, 150),
		Walk = Color3.fromRGB(172, 172, 172),
		Edge = Color3.fromRGB(118, 118, 118),
		Pad = Color3.fromRGB(200, 200, 200),
		Beach = Color3.fromRGB(216, 212, 200),
		Rock = Color3.fromRGB(98, 100, 102),
	} :: { [string]: Color3 },
	LabelHeight = 4, -- tinggi tulisan di atas blok
	LabelDistance = 130, -- jarak pandang tulisan

	Blocks = blocks,
}
