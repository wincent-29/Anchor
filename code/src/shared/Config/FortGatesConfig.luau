--!strict
-- Gerbang Fortress: satu-satunya jalan masuk ke kastil (vault Design/Ship_and_Fortress 5.4). Pemain membuka & menutup,
-- musuh darat harus menghancurkan yang tertutup. Angka awal *(AI)*. Gerbang baru = 1 entri Gates + lubang di
-- FortressLayoutConfig dengan ukuran yang sama.

export type Gate = {
	Id: string,
	Leaf: string, -- model daun di ServerStorage.Assets.FortGates (setengah lebar & setinggi Size)
	DisplayName: string,
	Position: Vector3, -- tengah ambang bawah, relatif pusat permukaan tanah Fort
	Size: Vector3, -- X = lebar lubang, Y = tinggi, Z = tebal daun gerbang
	Yaw: number, -- derajat; 0 = menghadap dermaga / belakang
}

return {
	Health = 400, -- sebelum Workshop
	DamageLevels = 5, -- tingkat kerusakan; 1 tingkat ditambal dengan WoodPerLevel
	WoodPerLevel = 2,
	StartsOpen = false,

	OpenKey = Enum.KeyCode.E, -- menambal memakai tombol HullConfig.Repair
	ActivationDistance = 12,
	ToggleCooldown = 0.6, -- dtk antara buka & tutup

	-- Musuh memilih gerbang terbuka bila memutarnya lebih murah daripada menjebol yang tertutup.
	ClosedPathCost = 30,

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
			Position = Vector3.new(0, 0, -62),
			Size = Vector3.new(14, 12, 2),
			Yaw = 0,
		},
		{
			Id = "East",
			Leaf = "Outer",
			DisplayName = "East Gate",
			Position = Vector3.new(60, 0, -30),
			Size = Vector3.new(14, 12, 2),
			Yaw = 90,
		},
		{
			Id = "West",
			Leaf = "Outer",
			DisplayName = "West Gate",
			Position = Vector3.new(-60, 0, 24),
			Size = Vector3.new(14, 12, 2),
			Yaw = 90,
		},
		{
			Id = "Inner",
			Leaf = "Inner",
			DisplayName = "Inner Gate",
			Position = Vector3.new(0, 12, -17),
			Size = Vector3.new(15, 9, 2),
			Yaw = 0,
		},
	} :: { Gate },
}
