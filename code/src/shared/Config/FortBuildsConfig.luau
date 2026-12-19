--!strict
-- Bangunan Fortress yang ditingkatkan dengan Gold di tiangnya (boleh patungan). Angka awal *(AI)*.
-- Letak titik: Plans/FortressPlan. Titik baru = 1 entri Sites di sini dan di sana; jenis baru = 1 entri Builds + perilakunya di FortBuildService.
--
-- Levels: satu baris per level. Cost wajib; kolom lain dibaca perilakunya dan teks Detail.

local Plan = require(script.Parent.Plans.FortressPlan)

export type Level = { [string]: number }
export type Build = {
	DisplayName: string,
	MaxPerFort: number?, -- titik yang melebihi jumlah ini tidak dibuat
	Detail: string, -- string.format dengan nilai DetailKeys dari level itu
	DetailKeys: { string },
	PostOffset: Vector3, -- letak tiang dari titik bangun (+Z = belakang bangunan)
	Area: Vector3?, -- area terbuka: ukuran lantainya; isinya bertambah tiap level (World/BuildArea)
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

	AreaColor = Color3.fromRGB(96, 84, 66), -- lantai polos bila modelnya belum dipasang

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
		-- Lapangan latihan: damage senjata kru (pemain & kru AI, bukan meriam). Nanti juga berlaku untuk guard.
		Barracks = {
			DisplayName = "Barracks",
			MaxPerFort = 1,
			Detail = "+%d%% crew weapon damage",
			DetailKeys = { "DamagePercent" },
			PostOffset = Vector3.new(0, 0, -10.5),
			Area = Vector3.new(13, 0.3, 18),
			Levels = {
				{ Cost = 80, DamagePercent = 10 },
				{ Cost = 160, DamagePercent = 20 },
				{ Cost = 320, DamagePercent = 30 },
			},
		},
		-- Halaman tukang: menambah HP maksimum setiap bagian Fortress.
		Workshop = {
			DisplayName = "Workshop",
			MaxPerFort = 1,
			Detail = "+%d%% HP for every wall",
			DetailKeys = { "HealthPercent" },
			PostOffset = Vector3.new(0, 0, -10.5),
			Area = Vector3.new(13, 0.3, 18),
			Levels = {
				{ Cost = 80, HealthPercent = 20 },
				{ Cost = 160, HealthPercent = 45 },
				{ Cost = 320, HealthPercent = 80 },
			},
		},
	} :: { [string]: Build },

	-- Menara sudut, tengah tembok belakang, dan atap benteng utama (menghadap dermaga).
	Sites = {
		{
			Id = "FrontWest",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Plan.Sites.FrontWest.Position,
			Yaw = Plan.Sites.FrontWest.Yaw,
		},
		{
			Id = "FrontEast",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Plan.Sites.FrontEast.Position,
			Yaw = Plan.Sites.FrontEast.Yaw,
		},
		{
			Id = "BackWest",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Plan.Sites.BackWest.Position,
			Yaw = Plan.Sites.BackWest.Yaw,
		},
		{
			Id = "BackEast",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Plan.Sites.BackEast.Position,
			Yaw = Plan.Sites.BackEast.Yaw,
		},
		{
			Id = "Back",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Plan.Sites.Back.Position,
			Yaw = Plan.Sites.Back.Yaw,
		},
		{
			Id = "KeepRoof",
			Build = "Cannon",
			DisplayName = "Cannon",
			Position = Plan.Sites.KeepRoof.Position,
			Yaw = Plan.Sites.KeepRoof.Yaw,
		},
		{
			Id = "Workshop",
			Build = "Workshop",
			DisplayName = "Workshop",
			Position = Plan.Sites.Workshop.Position,
			Yaw = Plan.Sites.Workshop.Yaw,
		},
		{
			Id = "Barracks",
			Build = "Barracks",
			DisplayName = "Barracks",
			Position = Plan.Sites.Barracks.Position,
			Yaw = Plan.Sites.Barracks.Yaw,
		},
	} :: { Site },
}
