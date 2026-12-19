--!strict
-- Layout polos Fortress: dijalani & dinilai dulu, baru dibuat modelnya di Blender skala 1:1 (vault Content_Workflow 2.4).
-- Position = titik tengah ALAS blok, relatif pusat permukaan tanah Fort. Dermaga di -Z, belakang di +Z. Satuan studs.
-- Letak Titik Bangun: FortBuildsConfig.Sites. Letak Merchant & titik perbaikan: MerchantConfig & FortressConfig.

export type Block = {
	Name: string,
	Size: Vector3,
	Position: Vector3,
	Shape: string?, -- "Ramp" = tanjakan; bagian tertinggi di +Z sebelum diputar Yaw
	Yaw: number?, -- derajat
	MirrorX: boolean?, -- buat juga di sisi seberangnya
	MirrorZ: boolean?,
	Tone: string?, -- kunci Tones (bawaan "Wall")
	Label: string?, -- tulisan di atas blok
}

return {
	-- Abu-abu berbeda terang supaya bentuk terbaca tanpa warna & tekstur.
	Tones = {
		Wall = Color3.fromRGB(150, 150, 150),
		Walk = Color3.fromRGB(178, 178, 178),
		Edge = Color3.fromRGB(118, 118, 118),
		Pad = Color3.fromRGB(200, 200, 200),
	} :: { [string]: Color3 },
	LabelHeight = 4, -- tinggi tulisan di atas blok
	LabelDistance = 130, -- jarak pandang tulisan

	Blocks = {
		-- Tembok keliling: tinggi 16, jalan di atasnya selebar 10. Sudut = bastion 22 x 22.
		{ Name = "SideWall", Size = Vector3.new(10, 16, 90), Position = Vector3.new(-70, 0, 0), MirrorX = true },
		{ Name = "BackWall", Size = Vector3.new(110, 16, 10), Position = Vector3.new(0, 0, 60) },
		{ Name = "FrontWall", Size = Vector3.new(41, 16, 10), Position = Vector3.new(-34.5, 0, -60), MirrorX = true },
		{
			Name = "Bastion",
			Size = Vector3.new(22, 16, 22),
			Position = Vector3.new(-66, 0, -56),
			MirrorX = true,
			MirrorZ = true,
			Tone = "Walk",
		},

		-- Pagar tepi luar tembok.
		{
			Name = "SideParapet",
			Size = Vector3.new(1.5, 3, 90),
			Position = Vector3.new(-74.25, 16, 0),
			MirrorX = true,
			Tone = "Edge",
		},
		{
			Name = "EndParapet",
			Size = Vector3.new(110, 3, 1.5),
			Position = Vector3.new(0, 16, -64.25),
			MirrorZ = true,
			Tone = "Edge",
		},
		{
			Name = "BastionParapetSide",
			Size = Vector3.new(1.5, 3, 22),
			Position = Vector3.new(-76.25, 16, -56),
			MirrorX = true,
			MirrorZ = true,
			Tone = "Edge",
		},
		{
			Name = "BastionParapetEnd",
			Size = Vector3.new(22, 3, 1.5),
			Position = Vector3.new(-66, 16, -66.25),
			MirrorX = true,
			MirrorZ = true,
			Tone = "Edge",
		},

		-- Gerbang: bukaan 16 x 13, atasnya menyambung dengan jalan tembok.
		{ Name = "GatePillar", Size = Vector3.new(6, 16, 10), Position = Vector3.new(-11, 0, -60), MirrorX = true },
		{ Name = "GateTop", Size = Vector3.new(16, 3, 10), Position = Vector3.new(0, 13, -60), Tone = "Walk" },

		-- Dua jalur naik ke tembok (kemiringan 30 derajat).
		{
			Name = "WallRamp",
			Shape = "Ramp",
			Yaw = 180,
			Size = Vector3.new(10, 16, 28),
			Position = Vector3.new(-60, 0, 16),
			MirrorX = true,
			Tone = "Walk",
		},
		{
			Name = "WallLanding",
			Size = Vector3.new(10, 16, 12),
			Position = Vector3.new(-60, 0, -4),
			MirrorX = true,
			Tone = "Walk",
		},

		-- Teras Beacon di belakang + menara sebagai siluet dari laut.
		{ Name = "BeaconTerrace", Size = Vector3.new(28, 8, 20), Position = Vector3.new(0, 0, 40), Tone = "Walk" },
		{
			Name = "TerraceRamp",
			Shape = "Ramp",
			Size = Vector3.new(12, 8, 14),
			Position = Vector3.new(0, 0, 23),
			Tone = "Walk",
		},
		{ Name = "Tower", Size = Vector3.new(14, 26, 8), Position = Vector3.new(0, 8, 46) },

		-- Tempat layanan yang belum punya sistem.
		{
			Name = "Blacksmith",
			Size = Vector3.new(10, 6, 8),
			Position = Vector3.new(-28, 0, -40),
			Tone = "Edge",
			Label = "Blacksmith (soon)",
		},
		{
			Name = "Shipwright",
			Size = Vector3.new(10, 6, 8),
			Position = Vector3.new(-46, 0, -26),
			Tone = "Edge",
			Label = "Shipwright (soon)",
		},

		-- Dermaga.
		{ Name = "Pier", Size = Vector3.new(14, 1, 55), Position = Vector3.new(0, -1, -97.5), Tone = "Pad" },
		{
			Name = "PierPost",
			Size = Vector3.new(2, 14, 2),
			Position = Vector3.new(-7, -12, -80),
			MirrorX = true,
			Tone = "Edge",
		},
		{
			Name = "PierPost",
			Size = Vector3.new(2, 14, 2),
			Position = Vector3.new(-7, -12, -124),
			MirrorX = true,
			Tone = "Edge",
		},
	} :: { Block },
}
