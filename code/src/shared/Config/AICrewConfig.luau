--!strict
-- Ship Crew AI (vault Design/Entities_and_AI 1.1, Architecture/Dynamic_Algorithms 4.7). Angka awal *(AI)*.
-- Role baru = 1 entri di Roles. Kru AI tidak pernah dihitung dalam ukuran kru (CrewScaling, wave, skor pulang).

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
	MaxCrew = 7, -- batas kru AI per sesi (8 kursi dikurangi 1 pemain)

	SayCooldown = 4, -- dtk sebelum ucapan yang sama diulang

	-- Sama untuk semua Role.
	Stats = {
		MaxHealth = 100,
		WalkSpeed = 16,
		RepairSeconds = 3, -- waktu menambal satu tingkat lubang
	},
	Kit = { Melee = "CutlassT1", Ranged = "FlintlockT1" }, -- ToolsConfig.Tools; damage-nya x ToolDamageRatio

	-- Ability Role. Yang tidak disebut sebuah Role memakai nilai netral ini.
	NeutralAbility = {
		ExtraBagSlots = 0,
		FreeCannonballChance = 0, -- peluang tembakan meriam tidak memakai Cannonball
		RepairSpeed = 1, -- pengali kecepatan menambal
		HeavyHitChance = 0, -- peluang pukulan keras (HeavyHitMultiplier)
	},
	HeavyHitMultiplier = 2,

	-- Teks ability di menu perintah: Text.CrewAi.Abilities.
	Roles = {
		Deckhand = { -- starter gratis
			DisplayName = "Deckhand",
			Color = Color3.fromRGB(86, 138, 190),
			Ability = { ExtraBagSlots = 2 },
		},
		Boarder = {
			DisplayName = "Boarder",
			Color = Color3.fromRGB(190, 92, 70),
			Ability = { HeavyHitChance = 0.2 },
		},
		Cannoneer = {
			DisplayName = "Cannoneer",
			Color = Color3.fromRGB(126, 100, 160),
			Ability = { FreeCannonballChance = 0.25 },
		},
		Repair = {
			DisplayName = "Repairman",
			Color = Color3.fromRGB(206, 160, 76),
			Ability = { RepairSpeed = 2 },
		},
	} :: { [string]: Role },
	RoleOrder = { "Deckhand", "Boarder", "Cannoneer", "Repair" }, -- urutan tombol di panel developer

	-- Damage AI dibanding pemain dengan tool yang sama. Di atas 1 karena damage pemain dikecilkan (user 2026-12-29)
	-- sedangkan kekuatan AI dijaga tetap: +-9 per pukulan, 17,5 per tembakan.
	ToolDamageRatio = { Melee = 1.125, Ranged = 2.1875 },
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

	Follow = {
		Distance = 7, -- berhenti sedekat ini dari pemain
		Spacing = 4, -- studs dari tempatnya di sekeliling pemain sebelum berhenti
		TeleportDistance = 120, -- tertinggal sejauh ini = langsung menyusul
	},

	-- Isi 1 slot = ResourcesConfig.Items.<Resource>.BagStack, sama seperti Backpack pemain.
	Bag = { Slots = 6 },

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

	-- Menembakkan meriam kapal ke kapal musuh yang sudah menyerang.
	Cannon = {
		Range = 200, -- studs
		AimSeconds = 1.5, -- membidik, ditambah waktu isi ulang meriam
		Spread = 7, -- bidikan meleset paling jauh sekian studs
		DamageRatio = 0.75, -- tengah zona Normal timing bar; pemain yang jago tetap lebih kuat
		HeldBonus = 60, -- studs; supaya tidak bolak-balik antar meriam
	},

	Loot = {
		Radius = 60, -- dari titik tempat perintah diberikan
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

	Life = {
		DownedSeconds = 30,
		RespawnSeconds = 25, -- setelah itu muncul lagi di kapal
		ReviveHealthRatio = 0.5,
		ProtectSeconds = 2,
		RegenDelay = 10, -- dtk sejak terakhir menyerang atau kena serangan
		FullRegenSeconds = 300, -- HP 0 -> 100% dalam 5 menit, sama untuk semua AI (keputusan user)
		HungryHealthRatio = 0.5, -- HP di bawah ini: sesekali minta diberi makan
		HungrySeconds = 45, -- dtk antar permintaan itu
	},

	-- Greybox. HipHeight = badan terangkat sekian studs supaya bisa menaiki tanjakan.
	Body = { Size = Vector3.new(2, 3, 1), HeadSize = 1.3, HipHeight = 0.5 },
}
