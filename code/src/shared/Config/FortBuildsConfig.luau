--!strict
-- Bangunan Fortress yang ditingkatkan dengan Gold di tiangnya (boleh patungan). Angka awal *(AI)*.
-- Titik baru = 1 entri Sites; jenis baru = 1 entri Builds + perilakunya di FortBuildService.
--
-- Levels: satu baris per level. Cost wajib; kolom lain dibaca perilakunya dan teks Detail.

export type Level = { [string]: number }
export type Build = {
	DisplayName: string,
	Detail: string, -- string.format dengan nilai DetailKeys dari level itu
	DetailKeys: { string },
	PostOffset: Vector3, -- letak tiang dari titik bangun (+Z = belakang bangunan)
	Levels: { Level },
}
export type Site = {
	Id: string,
	Build: string,
	DisplayName: string,
	Position: Vector3, -- relatif pusat permukaan tanah Fort
	Yaw: number, -- derajat; 0 = menghadap dermaga (-Z), -90 = menghadap pantai (+X)
}

return {
	-- ===== Menuang Gold =====
	Pour = {
		Steps = 12, -- satu level penuh = sekian tuangan
		Interval = 0.12, -- dtk antar tuangan selama tombol ditahan
	},

	Post = {
		Size = Vector3.new(1.5, 4, 1.5),
		Color = Color3.fromRGB(230, 190, 90),
		ActivationDistance = 8,
		DistanceTolerance = 6, -- studs tambahan di server
		-- Bukan E: tiang berdekatan dengan meriam yang memakai E.
		Key = Enum.KeyCode.C,
		GamepadKey = Enum.KeyCode.ButtonL1,
		LabelDistance = 90,
	},

	-- Alas meriam.
	Platform = { Size = Vector3.new(7, 1, 9), Color = Color3.fromRGB(134, 94, 58) },

	Builds = {
		-- Ditembakkan pemain (nanti juga guard). Damage sebelum dikali zona timing bar.
		Cannon = {
			DisplayName = "Cannon",
			Detail = "%d damage, reload %gs",
			DetailKeys = { "Damage", "Reload" },
			PostOffset = Vector3.new(6, 0, 4),
			Levels = {
				{ Cost = 60, Damage = 60, LandDamage = 20, Reload = 3, Range = 300 },
				{ Cost = 120, Damage = 80, LandDamage = 26, Reload = 2.6, Range = 320 },
				{ Cost = 240, Damage = 105, LandDamage = 34, Reload = 2.2, Range = 340 },
			},
		},
		-- Menambah HP maksimum setiap bagian Fortress.
		Workshop = {
			DisplayName = "Workshop",
			Detail = "+%d%% HP for every wall",
			DetailKeys = { "HealthPercent" },
			PostOffset = Vector3.new(0, 0, -8),
			Levels = {
				{ Cost = 80, HealthPercent = 20 },
				{ Cost = 160, HealthPercent = 45 },
				{ Cost = 320, HealthPercent = 80 },
			},
		},
	} :: { [string]: Build },

	Sites = {
		-- Teras 1: menara depan
		{
			Id = "FrontWest",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Vector3.new(-99, 16, -79),
			Yaw = 45,
		},
		{ Id = "FrontEast", Build = "Cannon", DisplayName = "Cannon", Position = Vector3.new(51, 16, -79), Yaw = -45 },
		-- Teras 2: menara belakang
		{ Id = "BackWest", Build = "Cannon", DisplayName = "Cannon", Position = Vector3.new(-102, 16, 88), Yaw = 135 },
		{ Id = "BackEast", Build = "Cannon", DisplayName = "Cannon", Position = Vector3.new(51, 16, 83), Yaw = -135 },
		-- Teras 3: menghadap pantai, dan atap benteng utama menghadap dermaga
		{ Id = "Upper", Build = "Cannon", DisplayName = "Cannon", Position = Vector3.new(-37, 30, 70), Yaw = -90 },
		{ Id = "KeepRoof", Build = "Cannon", DisplayName = "Cannon", Position = Vector3.new(-72, 46, 57), Yaw = 0 },
		{
			Id = "Workshop",
			Build = "Workshop",
			DisplayName = "Workshop",
			Position = Vector3.new(12, 16, 42),
			Yaw = 90,
		},
	} :: { Site },
}
