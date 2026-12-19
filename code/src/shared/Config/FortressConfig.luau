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
			Center = Vector3.new(-60, 8, -84),
			Crack = Vector3.new(-50, 5, -74),
			Normal = Vector3.zAxis,
		},
		{
			DisplayName = "Gate Wall",
			Center = Vector3.new(18, 8, -84),
			Crack = Vector3.new(26, 5, -74),
			Normal = Vector3.zAxis,
		},
		{
			DisplayName = "Beach Wall",
			Center = Vector3.new(56, 8, -10),
			Crack = Vector3.new(46, 5, 26),
			Normal = -Vector3.xAxis,
		},
		{
			DisplayName = "Corner Wall",
			Center = Vector3.new(52, 8, 84),
			Crack = Vector3.new(35, 5, 78),
			Normal = -Vector3.zAxis,
		},
		{
			DisplayName = "Back Yard",
			Center = Vector3.new(-10, 12, 88),
			Crack = Vector3.new(-21, 16, 80),
			Normal = Vector3.yAxis,
		},
		{
			DisplayName = "West Wall",
			Center = Vector3.new(-104, 8, -20),
			Crack = Vector3.new(-94, 5, -42),
			Normal = Vector3.xAxis,
		},
		{
			DisplayName = "Cliff Wall",
			Center = Vector3.new(-104, 12, 64),
			Crack = Vector3.new(-99, 16, 46),
			Normal = Vector3.yAxis,
		},
		{
			DisplayName = "Keep",
			Center = Vector3.new(-70, 38, 62),
			Crack = Vector3.new(-83, 35, 52),
			Normal = -Vector3.zAxis,
		},
	} :: { Section },

	-- Aggressive Wave tidak bisa menurunkan HP di bawah bagian ini, jadi Fortress hanya bisa hancur di Final Siege.
	RaidHealthFloor = 0.2,

	-- Tombol & lama menahan sama dengan lubang kapal (HullConfig.Repair).
	Repair = { WoodPerLevel = 1, ActivationDistance = 11 },

	Crack = {
		Scale = 2.4, -- ukuran cakram dibanding lubang kapal
		LabelHeight = 4,
		LabelDistance = 260, -- tulisan letak retakan tembus tembok sampai jarak ini
	},

	-- Kapal musuh membidik tembok yang terdekat, bukan pusatnya: kotak kastil tanpa pantai.
	Aim = { Center = Vector3.new(-24, 0, 2), HalfX = 78, HalfZ = 84, Height = 10 },

	-- Barrel Storehouse: selalu ada, tanpa batas slot. Panel menampilkan slot kosong cadangan sebanyak ini.
	Storehouse = { Offset = Vector3.new(0, 16, 69), SpareSlots = 10 },
}
