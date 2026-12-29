--!strict
-- Gerbang Fortress: satu-satunya jalan masuk ke kastil (vault Design/Ship_and_Fortress 5.4). Pemain membuka & menutup,
-- musuh darat harus menghancurkan yang tertutup. Angka awal *(AI)*. Letak & ukuran lubangnya di
-- Plans/FortressPlan. Gerbang baru = 1 entri Gates di sini dan di sana + lubang di baloknya.

local Fortress = require(script.Parent.Balancing.Fortress)
local Plan = require(script.Parent.Plans.FortressPlan)

export type Gate = {
	Id: string,
	Leaf: string, -- model daun di ServerStorage.Assets.FortGates (setengah lebar & setinggi Size)
	DisplayName: string,
	Position: Vector3, -- tengah ambang bawah, relatif pusat permukaan tanah Fort
	Size: Vector3, -- X = lebar lubang, Y = tinggi, Z = tebal daun gerbang
	Yaw: number, -- derajat; 0 = menghadap dermaga / belakang
}

return {
	Health = Fortress.Gates.Health,
	DamageLevels = 5, -- tingkat kerusakan; 1 tingkat ditambal dengan WoodPerLevel
	WoodPerLevel = Fortress.Gates.WoodPerLevel,
	StartsOpen = false,
	StartLevel = Fortress.Gates.StartLevel,

	ActivationDistance = 6,
	-- Titik tombol di ambang gerbang: buka/tutup di tengah, tambal di sisi (gerbang hancur: tambal di tengah).
	PromptHeight = 3,
	RepairSide = 5, -- studs dari tengah
	ToggleCooldown = 0.6, -- dtk antara buka & tutup

	-- Musuh memilih gerbang terbuka bila memutarnya lebih murah daripada menjebol yang tertutup.
	ClosedPathCost = 30,

	MarkScale = 0.8, -- ukuran retakan di tiap daun gerbang (lihat HullConfig.Visual)
	MarkLift = 0.95, -- jarak retakan dari tengah tebal daun, di depan pelat besinya

	Swing = { OpenAngle = 96, OpenTime = 0.7, CloseTime = 0.45 }, -- derajat, dtk

	-- Hanya bila model daunnya tidak ada (greybox).
	Color = Color3.fromRGB(122, 84, 50),
	OpenTransparency = 0.85,
	LabelDistance = 90,
	LabelHeight = 9, -- di atas lubang gerbang, melewati gerigi tembok

	Gates = {
		{
			Id = "Front",
			Leaf = "Outer",
			DisplayName = "Front Gate",
			Position = Plan.Gates.Front.Position,
			Size = Plan.Gates.Front.Size,
			Yaw = Plan.Gates.Front.Yaw,
		},
		{
			Id = "East",
			Leaf = "Outer",
			DisplayName = "East Gate",
			Position = Plan.Gates.East.Position,
			Size = Plan.Gates.East.Size,
			Yaw = Plan.Gates.East.Yaw,
		},
		{
			Id = "West",
			Leaf = "Outer",
			DisplayName = "West Gate",
			Position = Plan.Gates.West.Position,
			Size = Plan.Gates.West.Size,
			Yaw = Plan.Gates.West.Yaw,
		},
		{
			Id = "Inner",
			Leaf = "Inner",
			DisplayName = "Inner Gate",
			Position = Plan.Gates.Inner.Position,
			Size = Plan.Gates.Inner.Size,
			Yaw = Plan.Gates.Inner.Yaw,
		},
	} :: { Gate },
}
