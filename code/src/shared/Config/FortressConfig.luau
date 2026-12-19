--!strict
-- HP Fortress per bagian, retakan yang bisa ditambal, dan Storehouse (vault Design/Ship_and_Fortress bagian 5).
-- Angka awal *(AI)*. Semua posisi relatif pusat permukaan tanah Fort (sama dengan FortressLayoutConfig).

export type Section = {
	DisplayName: string,
	Center: Vector3, -- damage masuk ke bagian yang pusatnya terdekat dengan titik kena
	Crack: Vector3, -- tempat retakan muncul & ditambal
	Normal: Vector3, -- arah muka retakan (menjauhi tembok / lantai)
}

return {
	SectionHealth = 375, -- HP tiap bagian sebelum Workshop; HP Fortress = jumlah semua bagian
	CrackLevels = 5, -- tingkat retakan = HP bagian yang hilang dibagi rata menjadi sekian tingkat

	Sections = {
		{
			DisplayName = "Front Wall",
			Center = Vector3.new(-36, 8, -66),
			Crack = Vector3.new(-24, 5, -58),
			Normal = Vector3.zAxis,
		},
		{
			DisplayName = "Gate Wall",
			Center = Vector3.new(36, 8, -66),
			Crack = Vector3.new(24, 5, -58),
			Normal = Vector3.zAxis,
		},
		{
			DisplayName = "East Wall",
			Center = Vector3.new(64, 8, 5),
			Crack = Vector3.new(56, 5, -12),
			Normal = -Vector3.xAxis,
		},
		{
			DisplayName = "West Wall",
			Center = Vector3.new(-64, 8, -5),
			Crack = Vector3.new(-56, 5, -36),
			Normal = Vector3.xAxis,
		},
		{
			DisplayName = "Back Wall",
			Center = Vector3.new(36, 8, 66),
			Crack = Vector3.new(24, 5, 58),
			Normal = -Vector3.zAxis,
		},
		{
			DisplayName = "Corner Wall",
			Center = Vector3.new(-36, 8, 66),
			Crack = Vector3.new(-24, 5, 58),
			Normal = -Vector3.zAxis,
		},
		{
			DisplayName = "Terrace",
			Center = Vector3.new(0, 14, -20),
			Crack = Vector3.new(20, 6, -20),
			Normal = -Vector3.zAxis,
		},
		{
			DisplayName = "Keep",
			Center = Vector3.new(0, 32, 24),
			Crack = Vector3.new(-12, 27, 14),
			Normal = -Vector3.zAxis,
		},
	} :: { Section },

	-- Aggressive Wave tidak bisa menurunkan HP di bawah bagian ini, jadi Fortress hanya bisa hancur di Final Siege.
	RaidHealthFloor = 0.2,

	-- Tombol & lama menahan sama dengan lubang kapal (HullConfig.Repair).
	Repair = { WoodPerLevel = 1, ActivationDistance = 11 },

	Crack = {
		Lift = 0.25, -- jarak cakram dari balok tembok, lebih tebal daripada kulit mesh-nya
		Scale = 2.4, -- ukuran cakram dibanding lubang kapal
		LabelHeight = 4,
		LabelDistance = 260, -- tulisan letak retakan tembus tembok sampai jarak ini
	},

	-- Kapal musuh membidik tembok yang terdekat, bukan pusatnya: kotak kastil tanpa pantai.
	Aim = { Center = Vector3.zero, HalfX = 64, HalfZ = 66, Height = 10 },

	-- Barrel Storehouse: selalu ada, tanpa batas slot. Panel menampilkan slot kosong cadangan sebanyak ini.
	Storehouse = { Offset = Vector3.new(-29, 12, -9), SpareSlots = 10 },
}
