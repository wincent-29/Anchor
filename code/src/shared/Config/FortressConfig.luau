--!strict
-- HP & perbaikan Fortress (vault Design/Ship_and_Fortress bagian 5). Angka awal *(AI)*.

return {
	MaxHealth = 3000,

	-- Aggressive Wave tidak bisa menurunkan HP di bawah bagian ini, jadi Fortress hanya bisa hancur di Final Siege.
	RaidHealthFloor = 0.2,

	Repair = {
		HealthPerWood = 40,
		WoodPerUse = 5, -- paling banyak per sekali tahan
		HoldDuration = 1.2, -- dtk
		ActivationDistance = 9,
		DistanceTolerance = 6, -- studs tambahan di server
		Key = Enum.KeyCode.R, -- sama dengan tambal kapal
		Offset = Vector3.new(16, 0, -46), -- dari pusat permukaan Fort; dermaga ada di arah -Z
	},

	-- Kapal musuh membidik tepi Fortress yang terdekat, bukan pusatnya.
	Aim = { EdgeInset = 6, Height = 6 }, -- studs dari tepi ke dalam & di atas permukaan tanah

	-- Greybox titik perbaikan.
	Post = { Size = Vector3.new(4, 4, 4), Color = Color3.fromRGB(150, 104, 62) },
}
