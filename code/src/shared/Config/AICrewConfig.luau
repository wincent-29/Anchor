--!strict
-- Ship Crew AI (vault Design/Entities_and_AI 1.1, Architecture/Dynamic_Algorithms 4.7). Angka awal *(AI)*.
-- Role baru = 1 entri di Roles. Kru AI tidak pernah dihitung dalam ukuran kru (CrewScaling, wave, skor pulang).

local Team = require(script.Parent.Balancing.Team)

-- Role TIDAK membatasi tugas: semua AI bisa menambal, menembak meriam, bertarung, menolong, dan loot (keputusan user).
export type Role = {
	DisplayName: string,
	Color: Color3, -- greybox: warna badan
	Ability: { [string]: number }, -- hanya yang berbeda dari NeutralAbility
}

export type SupplyItem = { Low: number, Fill: number, Keep: number }

return {
	-- Kru AI yang langsung muncul saat sesi mulai, mis. { "Deckhand" }. Kosong = hanya lewat panel DEV, sampai
	-- kepemilikan & slot kru dari Lobby dibuat.
	StartingCrew = {} :: { string },
	MaxCrew = Team.CrewAi.MaxCrew,

	SayCooldown = 4, -- dtk sebelum ucapan yang sama diulang

	Stats = Team.CrewAi.Stats,
	Kit = { Melee = "CutlassT1", Ranged = "FlintlockT1" }, -- ToolsConfig.Tools; damage-nya x ToolDamageRatio

	NeutralAbility = Team.CrewAi.NeutralAbility,
	HeavyHitMultiplier = Team.CrewAi.HeavyHitMultiplier,

	-- Teks ability di menu perintah: Text.CrewAi.Abilities.
	Roles = {
		Deckhand = { -- starter gratis
			DisplayName = "Deckhand",
			Color = Color3.fromRGB(86, 138, 190),
			Ability = Team.CrewAi.Abilities.Deckhand,
		},
		Boarder = {
			DisplayName = "Boarder",
			Color = Color3.fromRGB(190, 92, 70),
			Ability = Team.CrewAi.Abilities.Boarder,
		},
		Cannoneer = {
			DisplayName = "Cannoneer",
			Color = Color3.fromRGB(126, 100, 160),
			Ability = Team.CrewAi.Abilities.Cannoneer,
		},
		Repair = {
			DisplayName = "Repairman",
			Color = Color3.fromRGB(206, 160, 76),
			Ability = Team.CrewAi.Abilities.Repair,
		},
	} :: { [string]: Role },
	RoleOrder = { "Deckhand", "Boarder", "Cannoneer", "Repair" }, -- urutan tombol di panel developer

	ToolDamageRatio = Team.CrewAi.ToolDamageRatio,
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
		LowHealthRatio = Team.CrewAi.LowHealthRatio,
		DangerRadius = 18, -- studs
		ReviveSafeRadius = 16, -- musuh sedekat ini dari teman yang tumbang = belum aman
		EmergencySeconds = 8, -- sisa waktu setelah dikurangi waktu jalan
		FightRange = 45, -- studs dari AI
	},

	ReviveRange = 160, -- teman yang tumbang lebih jauh dari ini tidak dihampiri
	LeashRange = 60, -- musuh lebih jauh dari ini dari pemain / titik loot tidak dikejar

	Follow = {
		Distance = 7, -- berhenti sedekat ini dari pemain
		Spacing = 4, -- studs dari tempatnya di sekeliling pemain sebelum berhenti
		TeleportDistance = 120, -- tertinggal sejauh ini = langsung menyusul
	},

	-- Isi 1 slot = ResourcesConfig.Items.<Resource>.BagStack, sama seperti Backpack pemain.
	Bag = Team.CrewAi.Bag,

	-- Bekal yang diambil AI sendiri dari barrel kapal. Food tidak diambil: AI tidak makan sendiri.
	-- Low = isi ulang bila kurang dari ini, Fill = diisi sampai, Keep = sisa di barrel yang tidak disentuh AI.
	Supply = {
		Items = {
			Wood = { Low = 2, Fill = 5, Keep = 5 },
			Cannonball = { Low = 2, Fill = 5, Keep = 3 },
			Bullet = { Low = 4, Fill = 12, Keep = 6 },
		} :: { [string]: SupplyItem },
		FetchSeconds = 0.8,
		AskSeconds = 20, -- dtk antar ucapan minta bahan yang habis
	},

	Cannon = Team.CrewAi.Cannon,

	Loot = {
		Radius = 60, -- dari titik tempat perintah diberikan
		OpenSeconds = 1.5, -- membuka & mengambil isi satu container
		ReachDistance = 6,
	},

	Deck = {
		CellSize = 1.5, -- kerapatan petak jalan di dek
		RayTop = 24, -- tinggi awal pencarian lantai dek (lokal Hull); di atas geladak kemudi tertinggi
		RayLength = 44, -- sampai lantai dek bawah terdalam
		BodyClearance = Vector3.new(1.4, 4, 1.4), -- ruang kosong yang dibutuhkan badan
		MaxStep = 1.6, -- beda tinggi petak yang masih bisa dilalui
		WalkSpeed = 9, -- berkeliling santai
		RoamPause = { Min = 2, Max = 6 }, -- dtk diam di tiap titik
		AttendRadius = 7, -- pemain sedekat ini: berhenti berkeliling dan menghadapnya
		AttendSeconds = 20, -- paling lama; setelah itu berkeliling lagi sampai pemain menjauh dulu
		KeepClear = 4, -- tidak berhenti sedekat ini dari kursi kemudi & meriam
		BigHoleLevel = 3, -- lubang setingkat ini ke atas ditambal sebelum membalas tembakan
	},

	Move = {
		DirectDistance = 14, -- lebih dekat dari ini jalan lurus tanpa mencari jalur
		RepathSeconds = 1,
		WaypointReach = 2,
		StuckSeconds = 1.2,
		StuckDistance = 1,
		StuckLimit = 4, -- macet berturut-turut sebanyak ini = langsung pindah ke tujuan
		EdgeMargin = 3, -- jarak dari tepi pulau
		LevelHeight = 3, -- beda tinggi lebih dari ini = lantai lain, belum sampai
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

	Life = Team.CrewAi.Life,

	-- Greybox. HipHeight = badan terangkat sekian studs supaya bisa menaiki tanjakan.
	Body = { Size = Vector3.new(2, 3, 1), HeadSize = 1.3, HipHeight = 0.5 },
}
