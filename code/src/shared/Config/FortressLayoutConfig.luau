--!strict
-- Layout Fortress (disetujui user). Modelnya dibuat 1:1 dari angka di sini oleh assets/models/source/fortress.py:
-- setelah mengubah balok, jalankan lagi skrip itu & pasang ulang (generators/Fortress.luau).
-- Position = titik tengah ALAS blok, relatif pusat permukaan tanah Fort (laut = Y -4). Satuan studs.
-- Denah: dermaga di -Z; pantai mengelilingi kastil 128 x 132. Semua teras di tengah: halaman (Y 0) -> teras 2 (Y 12)
--   -> teras 3 (Y 22) -> atap benteng utama + Beacon (Y 36). Jalan di atas tembok luar: Y 16.
-- Semua jalan masuk lewat gerbang: FortGatesConfig. Meriam & Workshop: FortBuildsConfig.Sites. Retakan:
--   FortressConfig.Sections. Merchant: MerchantConfig.
-- Balok wajib padat sampai ke tanah: tidak boleh ada rongga yang tidak bisa dimasuki (NPC bisa terjebak di sana).

export type Block = {
	Name: string,
	Size: Vector3,
	Position: Vector3,
	Shape: string?, -- "Ramp" = tanjakan, tertinggi di +Z; "Corner" = sudut landai, tertinggi di +X -Z (sebelum Yaw)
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

-- ===== Tembok luar (tebal 8, tinggi 16) & halaman (Y 0) =====
add({ Name = "Courtyard", Size = Vector3.new(112, 0.2, 116), Position = Vector3.new(0, 0, 0), Tone = "Walk" })
add({ Name = "FrontWall", Size = Vector3.new(57, 16, 8), Position = Vector3.new(-35.5, 0, -62), Tone = "Walk" })
add({ Name = "FrontWall", Size = Vector3.new(57, 16, 8), Position = Vector3.new(35.5, 0, -62), Tone = "Walk" })
add({ Name = "FrontGateTop", Size = Vector3.new(14, 4, 8), Position = Vector3.new(0, 12, -62), Tone = "Walk" })
add({ Name = "BackWall", Size = Vector3.new(128, 16, 8), Position = Vector3.new(0, 0, 62), Tone = "Walk" })
add({ Name = "EastWall", Size = Vector3.new(8, 16, 21), Position = Vector3.new(60, 0, -47.5), Tone = "Walk" })
add({ Name = "EastWall", Size = Vector3.new(8, 16, 81), Position = Vector3.new(60, 0, 17.5), Tone = "Walk" })
add({ Name = "EastGateTop", Size = Vector3.new(8, 4, 14), Position = Vector3.new(60, 12, -30), Tone = "Walk" })
add({ Name = "WestWall", Size = Vector3.new(8, 16, 75), Position = Vector3.new(-60, 0, -20.5), Tone = "Walk" })
add({ Name = "WestWall", Size = Vector3.new(8, 16, 27), Position = Vector3.new(-60, 0, 44.5), Tone = "Walk" })
add({ Name = "WestGateTop", Size = Vector3.new(8, 4, 14), Position = Vector3.new(-60, 12, 24), Tone = "Walk" })
bastion(-60, -62, -1, -1)
bastion(60, -62, 1, -1)
bastion(-60, 62, -1, 1)
bastion(60, 62, 1, 1)
add({ Name = "BackBastion", Size = Vector3.new(20, 28, 15), Position = Vector3.new(0, -12, 72.5), Tone = "Walk" })
battlement(Vector3.new(-9.25, 16, 66), Vector3.new(-9.25, 16, 80))
battlement(Vector3.new(9.25, 16, 66), Vector3.new(9.25, 16, 80))
battlement(Vector3.new(-43, 16, -65.25), Vector3.new(43, 16, -65.25))
battlement(Vector3.new(-43, 16, 65.25), Vector3.new(-10, 16, 65.25))
battlement(Vector3.new(10, 16, 65.25), Vector3.new(43, 16, 65.25))
battlement(Vector3.new(-63.25, 16, -45), Vector3.new(-63.25, 16, 45))
battlement(Vector3.new(63.25, 16, -45), Vector3.new(63.25, 16, 45))

-- Tanjakan dari halaman ke atas tembok.
add({
	Name = "WallRamp",
	Shape = "Ramp",
	Size = Vector3.new(7, 16, 28),
	Position = Vector3.new(52.5, 0, 14),
	Tone = "Pad",
})
add({ Name = "WallLanding", Size = Vector3.new(7, 16, 6), Position = Vector3.new(52.5, 0, 31), Tone = "Walk" })
add({
	Name = "WallRamp",
	Shape = "Ramp",
	Yaw = 180,
	Size = Vector3.new(7, 16, 28),
	Position = Vector3.new(-52.5, 0, -6),
	Tone = "Pad",
})
add({ Name = "WallLanding", Size = Vector3.new(7, 16, 6), Position = Vector3.new(-52.5, 0, -23), Tone = "Walk" })

add({
	Name = "Blacksmith",
	Size = Vector3.new(12, 8, 10),
	Position = Vector3.new(-38, 0, -46),
	Tone = "Edge",
	Label = "Blacksmith (soon)",
})
add({
	Name = "Shipwright",
	Size = Vector3.new(12, 8, 10),
	Position = Vector3.new(38, 0, -46),
	Tone = "Edge",
	Label = "Shipwright (soon)",
})

-- ===== Teras 2 (Y 12) =====
add({ Name = "MiddleTerrace", Size = Vector3.new(82, 12, 70), Position = Vector3.new(0, 0, 15), Tone = "Walk" })
add({
	Name = "GrandStair",
	Shape = "Ramp",
	Size = Vector3.new(14, 12, 20),
	Position = Vector3.new(0, 0, -30),
	Tone = "Pad",
})
add({ Name = "StairTurret", Size = Vector3.new(6, 13, 6), Position = Vector3.new(-10.5, 12, -17) })
add({ Name = "StairTurret", Size = Vector3.new(6, 13, 6), Position = Vector3.new(10.5, 12, -17) })
add({ Name = "InnerGateTop", Size = Vector3.new(15, 3, 4), Position = Vector3.new(0, 21, -17) })
battlement(Vector3.new(-41, 12, -19.25), Vector3.new(-13.5, 12, -19.25))
battlement(Vector3.new(13.5, 12, -19.25), Vector3.new(41, 12, -19.25))
battlement(Vector3.new(-40.25, 12, -18), Vector3.new(-40.25, 12, 48))
battlement(Vector3.new(40.25, 12, -18), Vector3.new(40.25, 12, 48))
battlement(Vector3.new(-41, 12, 49.25), Vector3.new(41, 12, 49.25))
add({
	Name = "Barracks",
	Size = Vector3.new(10, 8, 16),
	Position = Vector3.new(34, 12, 24),
	Tone = "Edge",
	Label = "Barracks (soon)",
})
add({
	Name = "Workshop",
	Size = Vector3.new(10, 8, 14),
	Position = Vector3.new(-34, 12, 26),
	Tone = "Edge",
	Label = "Workshop",
})
add({
	Name = "Storehouse",
	Size = Vector3.new(14, 9, 9),
	Position = Vector3.new(-29, 12, -1),
	Tone = "Edge",
	Label = "Storehouse",
})

-- ===== Teras 3 (Y 22) & benteng utama =====
add({ Name = "UpperTerrace", Size = Vector3.new(50, 10, 40), Position = Vector3.new(0, 12, 24), Tone = "Walk" })
add({
	Name = "UpperStair",
	Shape = "Ramp",
	Size = Vector3.new(12, 10, 16),
	Position = Vector3.new(0, 12, -4),
	Tone = "Pad",
})
battlement(Vector3.new(-25, 22, 4.75), Vector3.new(-6, 22, 4.75))
battlement(Vector3.new(6, 22, 4.75), Vector3.new(25, 22, 4.75))

-- Benteng utama bisa dimasuki: pintu di depan, tanjakan di dinding belakang naik ke atap.
add({ Name = "KeepBack", Size = Vector3.new(40, 14, 3), Position = Vector3.new(0, 22, 38.5) })
add({ Name = "KeepSide", Size = Vector3.new(3, 14, 20), Position = Vector3.new(-18.5, 22, 27) })
add({ Name = "KeepSide", Size = Vector3.new(3, 14, 20), Position = Vector3.new(18.5, 22, 27) })
add({ Name = "KeepFront", Size = Vector3.new(14, 14, 3), Position = Vector3.new(-13, 22, 15.5) })
add({ Name = "KeepFront", Size = Vector3.new(14, 14, 3), Position = Vector3.new(13, 22, 15.5) })
add({ Name = "KeepDoorTop", Size = Vector3.new(12, 3, 3), Position = Vector3.new(0, 33, 15.5) })
add({
	Name = "KeepStair",
	Shape = "Ramp",
	Yaw = -90,
	Size = Vector3.new(8, 14, 24),
	Position = Vector3.new(0, 22, 33),
	Tone = "Pad",
})
add({ Name = "KeepLanding", Size = Vector3.new(5, 14, 8), Position = Vector3.new(-14.5, 22, 33), Tone = "Walk" })
add({ Name = "KeepRoof", Size = Vector3.new(34, 2, 12), Position = Vector3.new(0, 34, 23), Tone = "Walk" })
add({ Name = "KeepRoof", Size = Vector3.new(9, 2, 8), Position = Vector3.new(12.5, 34, 33), Tone = "Walk" })
battlement(Vector3.new(-17, 36, 14.75), Vector3.new(-7, 36, 14.75))
battlement(Vector3.new(7, 36, 14.75), Vector3.new(17, 36, 14.75))
battlement(Vector3.new(-17, 36, 39.25), Vector3.new(17, 36, 39.25))
battlement(Vector3.new(-19.25, 36, 17), Vector3.new(-19.25, 36, 37))
battlement(Vector3.new(19.25, 36, 17), Vector3.new(19.25, 36, 37))
add({ Name = "KeepTurret", Size = Vector3.new(6, 22, 6), Position = Vector3.new(20, 22, 14) })
add({ Name = "KeepTurret", Size = Vector3.new(6, 22, 6), Position = Vector3.new(20, 22, 40) })
add({ Name = "KeepTurret", Size = Vector3.new(6, 22, 6), Position = Vector3.new(-20, 22, 14) })
add({ Name = "FlagTurret", Size = Vector3.new(6, 30, 6), Position = Vector3.new(-20, 22, 40) })
add({ Name = "FlagPole", Size = Vector3.new(1, 20, 1), Position = Vector3.new(-20, 52, 40), Tone = "Edge" })
add({ Name = "Flag", Size = Vector3.new(13, 6, 0.5), Position = Vector3.new(-13, 65, 40), Tone = "Pad" })

-- ===== Pantai landai di semua sisi: musuh darat bisa mendarat dari mana saja =====
for index, side in
	{ Vector3.new(0, -7, -109), Vector3.new(-109, -7, 0), Vector3.new(0, -7, 109), Vector3.new(109, -7, 0) }
do
	add({
		Name = "BeachSlope",
		Shape = "Ramp",
		Yaw = (index - 1) * 90,
		Size = Vector3.new(200, 7, 18),
		Position = side,
		Tone = "Beach",
	})
end
for index, corner in
	{ Vector3.new(109, -7, -109), Vector3.new(-109, -7, -109), Vector3.new(-109, -7, 109), Vector3.new(109, -7, 109) }
do
	add({
		Name = "BeachCorner",
		Shape = "Corner",
		Yaw = (index + 1) * 90,
		Size = Vector3.new(18, 7, 18),
		Position = corner,
		Tone = "Beach",
	})
end

-- Batu karang & barikade di pantai. Jauhkan dari tembok supaya tidak bisa dipakai memanjat.
local rocks: { { any } } = {
	{ Vector3.new(-94, -6, -84), Vector3.new(20, 14, 16), 24 },
	{ Vector3.new(-97, -6, 66), Vector3.new(14, 11, 24), -14 },
	{ Vector3.new(-52, -6, 100), Vector3.new(26, 13, 14), 10 },
	{ Vector3.new(90, -6, 92), Vector3.new(22, 17, 16), -22 },
	{ Vector3.new(98, -6, 22), Vector3.new(12, 10, 18), 16 },
	{ Vector3.new(74, -6, -98), Vector3.new(24, 12, 13), -12 },
}
for _, rock in rocks do
	add({ Name = "Rock", Position = rock[1], Size = rock[2], Yaw = rock[3], Tone = "Rock" })
end
add({ Name = "Barricade", Size = Vector3.new(2, 4, 14), Position = Vector3.new(84, 0, -46), Tone = "Edge" })
add({ Name = "Barricade", Size = Vector3.new(2, 4, 14), Position = Vector3.new(84, 0, -12), Tone = "Edge" })
add({ Name = "Barricade", Size = Vector3.new(2, 4, 14), Position = Vector3.new(-84, 0, 8), Tone = "Edge" })
add({ Name = "Barricade", Size = Vector3.new(2, 4, 14), Position = Vector3.new(-84, 0, 40), Tone = "Edge" })

-- ===== Dermaga =====
add({ Name = "Pier", Size = Vector3.new(14, 1, 56), Position = Vector3.new(0, -1, -127), Tone = "Pad" })
for _, x in { -7, 7 } do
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
	-- Setelah model Fortress terpasang: balok menjadi kolisi & inti di dalam mesh.
	Core = {
		Color = Color3.fromRGB(176, 160, 132), -- sewarna tekstur temboknya
		RampDrop = 1.2, -- inti tanjakan diturunkan sejauh ini supaya tidak menembus undakan
		-- Mesh-nya tidak membungkus balok ini. Tanjakan selalu disembunyikan (diganti undakan).
		Hidden = {
			Barricade = true,
			Flag = true,
			FlagPole = true,
			Pier = true,
			PierPost = true,
			Rock = true,
		} :: { [string]: boolean },
	},

	LabelHeight = 6.5, -- tinggi tulisan di atas blok (melewati atapnya)
	LabelDistance = 130, -- jarak pandang tulisan

	Blocks = blocks,
}
