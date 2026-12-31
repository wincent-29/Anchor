--!strict
-- Shop Lobby (Design Backlog LB-07, desain di vault Design/Systems_and_UX bagian 0): katalog, panggung 3D
-- (3D Stage Preview), kamera orbit, dan kartu ViewportFrame. Semua angka tuning ada di sini.
-- Isi katalog mengikuti Content_Lists/Ship_Components_and_Tools; statistik dibaca dari ShipsConfig & CombatConfig
-- (tidak disalin) oleh klien Shop/Catalog.

export type Category = "Hull" | "Helm" | "Sail" | "Cannon" | "Figurehead"

export type Item = {
	Id: string,
	Category: Category,
	DisplayName: string,
	Tier: number,
	Flavor: string, -- satu kalimat pendek di panel detail (bahasa Inggris)
	Ship: string, -- model preview di ReplicatedStorage.ShipPreviews.<Ship>
	Part: string, -- anak model kapal yang ditampilkan saat mode "part"
	Price: number, -- Pearl; 0 = tidak dijual
	Starter: boolean, -- bagian paket starter (semua pemain sudah punya)
}

return {
	-- Urutan chip kategori di tab Ship. Kategori tanpa item tetap tampil (kartu "More soon").
	Categories = { "Hull", "Helm", "Sail", "Cannon", "Figurehead" } :: { Category },
	DefaultCategory = "Cannon" :: Category,

	Catalog = {
		{
			Id = "StarterHull",
			Category = "Hull",
			DisplayName = "Starter Hull",
			Tier = 1,
			Flavor = "A sturdy flat-deck hull. Room for four sailors.",
			Ship = "StarterShip",
			Part = "HullModel",
			Price = 0,
			Starter = true,
		},
		{
			Id = "StarterHelm",
			Category = "Helm",
			DisplayName = "Starter Helm",
			Tier = 1,
			Flavor = "A plain wooden wheel. Steady and honest.",
			Ship = "StarterShip",
			Part = "Helm",
			Price = 0,
			Starter = true,
		},
		{
			Id = "StarterSail",
			Category = "Sail",
			DisplayName = "Starter Sail",
			Tier = 1,
			Flavor = "Plain white canvas that catches every breeze.",
			Ship = "StarterShip",
			Part = "Sail",
			Price = 0,
			Starter = true,
		},
		{
			Id = "StarterCannon",
			Category = "Cannon",
			DisplayName = "Starter Cannon",
			Tier = 1,
			Flavor = "Sturdy, loud, and always ready.",
			Ship = "StarterShip",
			Part = "StarterCannon",
			Price = 0,
			Starter = true,
		},
	} :: { Item },

	-- Salinan model untuk tampilan (server membuatnya dari ServerStorage.Assets.Ships saat start).
	Preview = {
		FolderName = "ShipPreviews", -- di ReplicatedStorage
		-- Anak/turunan yang dibuang dari salinan: hanya tampilan yang tersisa.
		StripNames = { "Colliders", "Deck", "Ladder" },
		StripInvisibleParts = true, -- Part dengan Transparency 1 (penanda letak, kolisi)
	},

	-- Panggung 3D: hanya ada di klien (tidak terlihat pemain lain), jauh di atas Lobby agar latarnya langit.
	Stage = {
		Position = Vector3.new(0, 420, 1600),
		TemplatePath = "ShopStage", -- ReplicatedStorage.Assets.<nama>: Part "Podium" (atas = lantai panggung)
		-- Model diskalakan agar sisi terpanjangnya sebesar ini: meriam kecil & lambung besar sama-sama pas di podium.
		-- Bentuknya tetap sama persis dengan model game, hanya ukurannya.
		DisplaySize = 16,
		-- Model melayang sedikit di atas podium agar bayangannya terlihat.
		Lift = 0.2,
	},

	-- Kamera orbit (drag = putar, scroll/pinch = zoom). Sudut dalam derajat.
	Camera = {
		FieldOfView = 40,
		StartYaw = 215, -- 3/4 dari haluan (haluan kapal = -Z)
		StartPitch = 18,
		MinPitch = -5,
		MaxPitch = 60,
		FitPadding = 1.25, -- jarak awal = jarak pas seluruh model x ini
		MinZoom = 0.55, -- batas zoom relatif jarak awal
		MaxZoom = 1.6,
		DragDegreesPerPixel = 0.35,
		WheelStep = 0.1, -- perubahan zoom per putaran roda
		PinchPower = 1, -- 1 = mengikuti jari
		Smoothing = 14, -- makin besar makin cepat mengejar target
		IdleSpin = 12, -- derajat/dtk saat dibiarkan
		IdleDelay = 2.5, -- dtk tanpa sentuhan sebelum berputar sendiri
		GamepadSpin = 140, -- derajat/dtk stik kanan penuh
		GamepadZoom = 0.9, -- perubahan zoom/dtk trigger penuh
		GamepadDeadzone = 0.15,
	},

	-- Kartu daftar: model asli di ViewportFrame, sudut tetap.
	Card = {
		Yaw = 215,
		Pitch = 20,
		FieldOfView = 30,
		FitPadding = 1.1,
		Ambient = Color3.fromRGB(170, 150, 130),
		LightColor = Color3.fromRGB(255, 240, 220),
		LightDirection = Vector3.new(-1, -1.4, -0.6),
	},
}
