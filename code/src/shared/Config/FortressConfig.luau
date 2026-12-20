--!strict
-- HP Fortress per bagian, retakan yang bisa ditambal, dan barrel stok (vault Design/Ship_and_Fortress bagian 5).
-- Angka awal *(AI)*. Semua posisi relatif pusat permukaan tanah Fort dan tersimpan di Plans/FortressPlan.

local Plan = require(script.Parent.Plans.FortressPlan)

export type Section = {
	DisplayName: string,
	Center: Vector3, -- damage masuk ke bagian yang pusatnya terdekat dengan titik kena
	Crack: Vector3, -- tempat retakan muncul & ditambal
	Normal: Vector3, -- arah muka retakan (menjauhi tembok / lantai)
	StartLevel: number, -- tingkat retakan saat sesi mulai (0 = utuh); Beacon tidak memperbaikinya
}

local function facing(yaw: number): Vector3
	return CFrame.Angles(0, math.rad(yaw), 0).LookVector
end

return {
	SectionHealth = 375, -- HP tiap bagian sebelum Workshop; HP Fortress = jumlah semua bagian
	CrackLevels = 5, -- tingkat retakan = HP bagian yang hilang dibagi rata menjadi sekian tingkat

	Sections = {
		{
			DisplayName = "Front Wall",
			StartLevel = 4,
			Center = Plan.Walls.FrontWall.Position,
			Crack = Plan.Cracks.FrontWall.Position,
			Normal = facing(Plan.Cracks.FrontWall.Yaw),
		},
		{
			DisplayName = "Gate Wall",
			StartLevel = 3,
			Center = Plan.Walls.GateWall.Position,
			Crack = Plan.Cracks.GateWall.Position,
			Normal = facing(Plan.Cracks.GateWall.Yaw),
		},
		{
			DisplayName = "East Wall",
			StartLevel = 4,
			Center = Plan.Walls.EastWall.Position,
			Crack = Plan.Cracks.EastWall.Position,
			Normal = facing(Plan.Cracks.EastWall.Yaw),
		},
		{
			DisplayName = "West Wall",
			StartLevel = 2,
			Center = Plan.Walls.WestWall.Position,
			Crack = Plan.Cracks.WestWall.Position,
			Normal = facing(Plan.Cracks.WestWall.Yaw),
		},
		{
			DisplayName = "Back Wall",
			StartLevel = 3,
			Center = Plan.Walls.BackWall.Position,
			Crack = Plan.Cracks.BackWall.Position,
			Normal = facing(Plan.Cracks.BackWall.Yaw),
		},
		{
			DisplayName = "Corner Wall",
			StartLevel = 4,
			Center = Plan.Walls.CornerWall.Position,
			Crack = Plan.Cracks.CornerWall.Position,
			Normal = facing(Plan.Cracks.CornerWall.Yaw),
		},
		{
			DisplayName = "Terrace",
			StartLevel = 2,
			Center = Plan.Walls.Terrace.Position,
			Crack = Plan.Cracks.Terrace.Position,
			Normal = facing(Plan.Cracks.Terrace.Yaw),
		},
		{
			DisplayName = "Keep",
			StartLevel = 2,
			Center = Plan.Walls.Keep.Position,
			Crack = Plan.Cracks.Keep.Position,
			Normal = facing(Plan.Cracks.Keep.Yaw),
		},
	} :: { Section },

	-- Aggressive Wave tidak bisa menurunkan HP di bawah bagian ini, jadi Fortress hanya bisa hancur di Final Siege.
	RaidHealthFloor = 0.2,

	-- Tombol & lama menahan sama dengan lubang kapal (HullConfig.Repair).
	Repair = { WoodPerLevel = 1, ActivationDistance = 11 },

	Crack = {
		Lift = 0.25, -- jarak retakan dari balok tembok, lebih tebal daripada kulit mesh-nya
		Scale = 1.35, -- ukuran retakan tembok (lihat HullConfig.Visual)
		LabelHeight = 4,
		LabelDistance = 260, -- tulisan letak retakan tembus tembok sampai jarak ini
	},

	-- Kapal musuh membidik tembok yang terdekat, bukan pusatnya: kotak kastil tanpa pantai.
	Aim = { Center = Vector3.zero, HalfX = 64, HalfZ = 66, Height = 10 },

	-- Barrel stok: selalu ada, tanpa batas slot, isinya sama di semua barrel (4 per lantai).
	Barrels = {
		Places = Plan.Barrels,
		Height = 4,
		Diameter = 3.2,
		Color = Color3.fromRGB(70, 44, 30), -- greybox; jauh lebih gelap dari barrel pulau
		SpareSlots = 10, -- slot kosong cadangan yang ditampilkan panel
	},
}
