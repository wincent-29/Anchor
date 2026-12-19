--!strict
-- Titik Bangun Fortress: pemain memilih bangunan untuk titik kosong lalu menuang Gold (boleh patungan).
-- Semua angka awal *(AI)*. Bangunan baru = 1 entri Builds + namanya di Categories; perilaku baru = Server/Fort/Defenses.
--
-- Levels: satu baris per level. Cost & Health wajib; kolom lain dibaca perilakunya (Kind) dan teks Detail.

export type Level = { [string]: number }
export type Build = {
	DisplayName: string,
	Kind: string,
	Summary: string, -- tampil di panel
	Detail: string, -- string.format dengan nilai DetailKeys dari level itu
	DetailKeys: { string },
	Levels: { Level },
}
export type Site = {
	Id: string,
	DisplayName: string,
	Category: string,
	Position: Vector3, -- alas bangunan, relatif pusat permukaan tanah Fort (tembok: Y = 16)
	Post: Vector3, -- tiang tempat berinteraksi
}

return {
	-- ===== Menuang Gold =====
	Pour = {
		Steps = 12, -- satu level penuh = sekian tuangan
		Interval = 0.12, -- dtk antar tuangan selama tombol ditahan
	},
	RefundRatio = 0.5, -- bagian Gold yang kembali ke penyetornya saat bangunan diganti (tuangan yang belum jadi: penuh)

	Post = {
		Size = Vector3.new(1.5, 4, 1.5),
		Color = Color3.fromRGB(230, 190, 90),
		ActivationDistance = 8,
		DistanceTolerance = 6, -- studs tambahan di server
		ChangeKey = Enum.KeyCode.C,
		ChangeGamepadKey = Enum.KeyCode.ButtonL1,
		RepairKey = Enum.KeyCode.R,
		RepairGamepadKey = Enum.KeyCode.ButtonR1,
		LabelDistance = 90,
	},
	Repair = { HealthPerWood = 40, WoodPerUse = 5, HoldDuration = 0.8 },

	UpdateInterval = 0.2, -- dtk antar keputusan bangunan
	PanelCloseDistance = 16,

	-- Kapal musuh baru bisa ditembak dari sini; lebih dekat dari ini meriam mengenai temboknya sendiri.
	CannonMinRange = 70,
	GuardColor = Color3.fromRGB(80, 130, 190),
	GuardEyeHeight = 4,

	Categories = {
		Wall = { "Cannon", "ShooterPost", "ChainNet" },
		Yard = { "Storehouse", "Barracks", "Workshop" },
		Gate = { "ThickWall", "SpikeGate" },
	} :: { [string]: { string } },

	Builds = {
		-- ===== Tembok =====
		Cannon = {
			DisplayName = "Cannon",
			Kind = "Cannon",
			Summary = "Fires at enemy ships by itself.",
			Detail = "%d damage every %gs",
			DetailKeys = { "Damage", "Reload" },
			Levels = {
				{ Cost = 60, Health = 150, Damage = 45, Reload = 5, Range = 280, Spread = 14 },
				{ Cost = 120, Health = 225, Damage = 60, Reload = 4.2, Range = 300, Spread = 11 },
				{ Cost = 240, Health = 325, Damage = 80, Reload = 3.5, Range = 320, Spread = 8 },
			},
		},
		ShooterPost = {
			DisplayName = "Shooter Post",
			Kind = "Shooters",
			Summary = "Guards shoot anything that comes close.",
			Detail = "Guards: %d, %d damage a shot",
			DetailKeys = { "Guards", "Damage" },
			Levels = {
				{ Cost = 50, Health = 120, Guards = 1, Damage = 9, Reload = 1.6, Range = 170 },
				{ Cost = 100, Health = 180, Guards = 2, Damage = 10, Reload = 1.5, Range = 180 },
				{ Cost = 200, Health = 260, Guards = 3, Damage = 12, Reload = 1.4, Range = 190 },
			},
		},
		ChainNet = {
			DisplayName = "Chain Net",
			Kind = "Slow",
			Summary = "Slows enemy ships inside the buoys.",
			Detail = "%d%% slower within %d studs",
			DetailKeys = { "SlowPercent", "Range" },
			Levels = {
				{ Cost = 40, Health = 150, SlowPercent = 25, Range = 170 },
				{ Cost = 80, Health = 225, SlowPercent = 40, Range = 190 },
				{ Cost = 160, Health = 325, SlowPercent = 55, Range = 210 },
			},
		},

		-- ===== Halaman =====
		Storehouse = {
			DisplayName = "Storehouse",
			Kind = "Storage",
			Summary = "Shared storage that stays safe when the ship sinks.",
			Detail = "%d slots",
			DetailKeys = { "Slots" },
			Levels = {
				{ Cost = 40, Health = 200, Slots = 12 },
				{ Cost = 80, Health = 275, Slots = 24 },
				{ Cost = 160, Health = 350, Slots = 40 },
			},
		},
		Barracks = {
			DisplayName = "Barracks",
			Kind = "Shooters",
			Summary = "Guards protect the yard from land enemies.",
			Detail = "Guards: %d, %d damage a shot",
			DetailKeys = { "Guards", "Damage" },
			Levels = {
				{ Cost = 50, Health = 200, Guards = 2, Damage = 12, Reload = 1.5, Range = 60 },
				{ Cost = 100, Health = 275, Guards = 3, Damage = 15, Reload = 1.4, Range = 70 },
				{ Cost = 200, Health = 350, Guards = 4, Damage = 18, Reload = 1.3, Range = 80 },
			},
		},
		Workshop = {
			DisplayName = "Workshop",
			Kind = "Repair",
			Summary = "Slowly repairs the Fortress and its buildings.",
			Detail = "+%g HP every second",
			DetailKeys = { "HealPerSecond" },
			Levels = {
				{ Cost = 60, Health = 200, HealPerSecond = 2 },
				{ Cost = 120, Health = 275, HealPerSecond = 4 },
				{ Cost = 240, Health = 350, HealPerSecond = 7 },
			},
		},

		-- ===== Gerbang =====
		ThickWall = {
			DisplayName = "Thick Wall",
			Kind = "Armor",
			Summary = "The Fortress takes less damage.",
			Detail = "-%d%% damage taken",
			DetailKeys = { "ArmorPercent" },
			Levels = {
				{ Cost = 60, Health = 300, ArmorPercent = 15 },
				{ Cost = 120, Health = 450, ArmorPercent = 25 },
				{ Cost = 240, Health = 650, ArmorPercent = 35 },
			},
		},
		SpikeGate = {
			DisplayName = "Spike Gate",
			Kind = "Spikes",
			Summary = "Hurts land enemies at the gate.",
			Detail = "%d damage every %gs",
			DetailKeys = { "Damage", "Reload" },
			Levels = {
				{ Cost = 50, Health = 200, Damage = 10, Reload = 1, Range = 20 },
				{ Cost = 100, Health = 300, Damage = 16, Reload = 1, Range = 20 },
				{ Cost = 200, Health = 425, Damage = 24, Reload = 1, Range = 20 },
			},
		},
	} :: { [string]: Build },

	Sites = {
		{
			Id = "FrontLeft",
			DisplayName = "Front Left Wall",
			Category = "Wall",
			Position = Vector3.new(-66, 16, -56),
			Post = Vector3.new(-58, 16, -48),
		},
		{
			Id = "FrontRight",
			DisplayName = "Front Right Wall",
			Category = "Wall",
			Position = Vector3.new(66, 16, -56),
			Post = Vector3.new(58, 16, -48),
		},
		{
			Id = "BackLeft",
			DisplayName = "Back Left Wall",
			Category = "Wall",
			Position = Vector3.new(-66, 16, 56),
			Post = Vector3.new(-58, 16, 48),
		},
		{
			Id = "BackRight",
			DisplayName = "Back Right Wall",
			Category = "Wall",
			Position = Vector3.new(66, 16, 56),
			Post = Vector3.new(58, 16, 48),
		},
		{
			Id = "LeftYard",
			DisplayName = "Left Yard",
			Category = "Yard",
			Position = Vector3.new(-36, 0, 6),
			Post = Vector3.new(-24, 0, 6),
		},
		{
			Id = "RightYard",
			DisplayName = "Right Yard",
			Category = "Yard",
			Position = Vector3.new(36, 0, 6),
			Post = Vector3.new(24, 0, 6),
		},
		{
			Id = "BackYard",
			DisplayName = "Back Yard",
			Category = "Yard",
			Position = Vector3.new(-36, 0, 38),
			Post = Vector3.new(-24, 0, 32),
		},
		{
			Id = "Gate",
			DisplayName = "Main Gate",
			Category = "Gate",
			Position = Vector3.new(0, 0, -66),
			Post = Vector3.new(-13, 0, -51),
		},
	} :: { Site },
}
