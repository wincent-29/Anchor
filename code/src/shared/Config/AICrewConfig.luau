--!strict
-- Ship Crew AI (vault Design/Entities_and_AI 1.1, Architecture/Dynamic_Algorithms 4.7). Angka awal *(AI)*.
-- Role baru = 1 entri di Roles. Kru AI tidak pernah dihitung dalam ukuran kru (CrewScaling, wave, skor pulang).

export type Role = {
	DisplayName: string,
	Color: Color3, -- greybox: warna badan
	Tool: string, -- paket tool tetap (ToolsConfig.Tools); angkanya ikut tool itu x ToolDamageRatio
	MaxHealth: number,
	WalkSpeed: number,
	RepairSeconds: number, -- waktu menambal satu tingkat lubang
}

return {
	-- Kru AI yang langsung muncul saat sesi mulai, mis. { "Deckhand" }. Kosong = hanya lewat panel DEV, sampai
	-- kepemilikan & slot kru dari Lobby dibuat.
	StartingCrew = {} :: { string },
	MaxCrew = 7, -- batas kru AI per sesi (8 kursi dikurangi 1 pemain)

	Roles = {
		-- Starter gratis: serba bisa tanpa keunggulan.
		Deckhand = {
			DisplayName = "Deckhand",
			Color = Color3.fromRGB(86, 138, 190),
			Tool = "ShovelT1",
			MaxHealth = 100,
			WalkSpeed = 16,
			RepairSeconds = 3,
		},
		Boarder = {
			DisplayName = "Boarder",
			Color = Color3.fromRGB(190, 92, 70),
			Tool = "ShovelT1",
			MaxHealth = 150,
			WalkSpeed = 16,
			RepairSeconds = 4,
		},
		Cannoneer = {
			DisplayName = "Cannoneer",
			Color = Color3.fromRGB(126, 100, 160),
			Tool = "FlintlockT1",
			MaxHealth = 90,
			WalkSpeed = 16,
			RepairSeconds = 4,
		},
		Repair = {
			DisplayName = "Repairman",
			Color = Color3.fromRGB(206, 160, 76),
			Tool = "ShovelT1",
			MaxHealth = 100,
			WalkSpeed = 16,
			RepairSeconds = 1.5,
		},
	} :: { [string]: Role },
	RoleOrder = { "Deckhand", "Boarder", "Cannoneer", "Repair" }, -- urutan tombol di panel developer

	ToolDamageRatio = 0.5, -- damage AI dibanding pemain dengan tool yang sama
	ThinkInterval = 0.25, -- dtk antar keputusan

	-- Penentu aksi (CrewAi/Brain). Aksi dengan skor tertinggi yang dijalankan.
	Brain = {
		Weights = {
			Survive = 100, -- mundur
			EmergencyRevive = 90, -- waktu teman hampir habis: tolong walau ada musuh
			Protect = 75, -- lawan musuh di dekat teman yang tumbang
			Revive = 70, -- area sudah aman
			Fight = 50,
			UnsafeRevive = 30, -- masih ada musuh dan waktunya masih panjang
			Order = 20, -- jalankan perintah pemain
		},
		StickyBonus = 5, -- tambahan untuk aksi yang sedang berjalan, supaya tidak bolak-balik
		CrewAiFactor = 0.8, -- pengali skor menolong sesama AI; pemain didahulukan
		LowHealthRatio = 0.3, -- HP di bawah ini = mundur bila ada musuh dekat
		DangerRadius = 18, -- studs
		ReviveSafeRadius = 16, -- musuh sedekat ini dari teman yang tumbang = belum aman
		EmergencySeconds = 8, -- sisa waktu setelah dikurangi waktu jalan
		FightRange = 45, -- studs dari AI
	},

	ReviveRange = 160, -- teman yang tumbang lebih jauh dari ini tidak dihampiri
	LeashRange = 60, -- musuh lebih jauh dari ini dari pemain / titik loot tidak dikejar
	RangedStandoff = 35, -- jarak menembak paket tool jarak jauh

	Follow = {
		Distance = 7, -- berhenti sedekat ini dari pemain
		Spacing = 4, -- studs dari tempatnya di sekeliling pemain sebelum berhenti
		TeleportDistance = 120, -- tertinggal sejauh ini = langsung menyusul
	},

	Loot = {
		Radius = 60, -- dari titik tempat perintah diberikan
		BagSlots = 4,
		OpenSeconds = 1.5, -- membuka & mengambil isi satu container
		ReachDistance = 6,
	},

	Deck = {
		CellSize = 1.5, -- kerapatan petak jalan di dek
		RayTop = 10, -- tinggi awal pencarian lantai dek (lokal Hull)
		RayLength = 9,
		BodyClearance = Vector3.new(1.6, 4, 1.6), -- ruang kosong yang dibutuhkan badan
		MaxStep = 1.6, -- beda tinggi petak yang masih bisa dilalui
		WalkSpeed = 9, -- berkeliling santai
		RoamPause = { Min = 2, Max = 6 }, -- dtk diam di tiap titik
		KeepClear = 4, -- tidak berhenti sedekat ini dari kursi kemudi & meriam
		KeepWood = 5, -- sisa Wood di stok kapal yang tidak dipakai AI
	},

	Move = {
		DirectDistance = 14, -- lebih dekat dari ini jalan lurus tanpa mencari jalur
		RepathSeconds = 1,
		WaypointReach = 3,
		StuckSeconds = 1.2,
		StuckDistance = 1,
		StuckLimit = 4, -- macet berturut-turut sebanyak ini = langsung pindah ke tujuan
		EdgeMargin = 3, -- jarak dari tepi pulau
		FallBelow = 6, -- jatuh sejauh ini di bawah permukaan pulau = dikembalikan
	},

	-- Menyeberang antara kapal dan darat (lompatan melengkung).
	Transit = {
		BoardDistance = 45, -- di darat: lari dulu sampai sedekat ini dari kapal
		Speed = 40, -- studs/dtk
		MinSeconds = 0.6,
		MaxSeconds = 5,
		ArcHeight = 8,
		LandingOffset = 6, -- mendarat sejauh ini dari tujuan
	},

	Life = {
		DownedSeconds = 30,
		RespawnSeconds = 25, -- setelah itu muncul lagi di kapal
		ReviveHealthRatio = 0.5,
		ProtectSeconds = 2,
		RegenDelay = 6, -- dtk sejak terakhir kena serangan
		RegenPerSecond = 4,
	},

	Body = { Size = Vector3.new(2, 3, 1), HeadSize = 1.3 }, -- greybox
}
