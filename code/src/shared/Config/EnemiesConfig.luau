--!strict
-- Musuh Roaming & kapal Aggressive Wave (vault Design/Entities_and_AI bagian 2). Roaming TIDAK PERNAH menyerang Fort;
-- kapal wave boleh. Kapan & seberapa kuat wave datang: AggressiveWaveConfig.
-- Jumlah musuh darat per pulau: IslandContentConfig. Letaknya: IslandLayoutsConfig ("Enemy").
-- HP, damage, kecepatan, & jarak: Balancing/Enemies dan Balancing/EnemyShips; di sini hanya tampilan & cara kerjanya.
-- Musuh baru = 1 entri di sini + 1 baris di sana.

local Enemies = require(script.Parent.Balancing.Enemies)
local EnemyShips = require(script.Parent.Balancing.EnemyShips)
local withStats = require(script.Parent.Parent.Utils.WithStats)

export type ModeScale = {
	Health: number,
	Damage: number,
	AttackSpeed: number,
	ChaseSpeed: number,
}

export type LandEnemy = {
	DisplayName: string,
	Health: number,
	WalkSpeed: number,
	Damage: number,
	AttackRange: number,
	AttackWindup: number, -- dtk ancang-ancang; pemain bisa mundur untuk menghindar
	AttackCooldown: number,
	DetectRange: number,
	LeashRange: number, -- berhenti mengejar bila sejauh ini dari tempat asalnya
	Gold: number, -- untuk seluruh kru, dibagi rata
	LootChance: number,
	Color: Color3,
	HeadColor: Color3,
	BodySize: Vector3,
	Species: string, -- kelompok di panel DEV & galeri
	Level: number, -- 1..4 = d1..d4 (4 = miniboss)
	Height: number?, -- tinggi badan sampai ubun-ubun bila modelnya ada di ServerStorage.Assets.Enemies.<Id> (studs)
	Ranged: boolean?, -- menembak / melempar: EnemyShotsConfig. AttackRange & Damage di sini = pukulan popor saat terpojok
	ArmorColor: Color3?, -- zirah sebagian: tanda tingkat sedang (greybox)
	KnockTaken: number?, -- pengali jarak dorongan yang diterima (bawaan 1)
}

export type ShipEnemy = {
	Level: number?, -- tingkat 1-4; kapal bertingkat tidak memakai LayerHealth
	Model: string?, -- cetakan di ServerStorage.Assets.EnemyShips bila beda dari id kapal
	DisplayName: string,
	Health: number,
	PatrolSpeed: number,
	ChaseSpeed: number,
	TurnSpeed: number, -- rad/dtk
	DetectRange: number,
	LoseRange: number,
	PreferredRange: number, -- jarak yang dijaga saat menembak dari samping
	FireRange: number,
	FireArcDegrees: number, -- menembak bila target sedekat ini dari arah samping kapal
	ReloadTime: number, -- jeda antar salvo
	SalvoInterval: number?, -- jeda antar peluru dalam satu salvo (jumlahnya = moncong "Muzzle" di sisi itu)
	Damage: number, -- per peluru
	Spread: number, -- peluru jatuh paling jauh sekian stud dari sasaran
	ExtraClearance: number?, -- kapal besar: tambahan jarak aman dari daratan & kapal lain (studs)
	SinkDepth: number?, -- pengganti ShipSpawn.SinkDepth (tiang tinggi harus tenggelam lebih dalam)
	SinkSeconds: number?,
	Gold: number,
	Color: Color3,
}

return {
	LayerHealth = Enemies.LayerHealth :: { [number]: number },
	ModeScaling = Enemies.ModeScaling :: { [string]: ModeScale },

	Land = withStats("Enemies.Land", {
		Skeleton = {
			Species = "Skeleton",
			Level = 1,
			Height = 5,
			DisplayName = "Skeleton",
			Color = Color3.fromRGB(240, 240, 236), -- greybox: putih = Skeleton, hijau = Drowned, merah = Pirate (user)
			BodySize = Vector3.new(2, 3, 1),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		-- Skeleton d1-d4 (vault World_and_Enemies 4.2, user 2026-12-25). Angka *(AI)*; jarak & tempo dirinci di fase algoritma.
		SkeletonGunner = {
			Species = "Skeleton",
			Level = 1,
			Height = 5,
			Ranged = true,
			DisplayName = "Skeleton Crossbowman",
			Color = Color3.fromRGB(240, 240, 236),
			BodySize = Vector3.new(2, 3, 1),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		ArmoredSkeleton = {
			Species = "Skeleton",
			Level = 2,
			Height = 5.5,
			DisplayName = "Armored Skeleton",
			Color = Color3.fromRGB(240, 240, 236),
			BodySize = Vector3.new(2.2, 3.3, 1.1),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		ArmoredSkeletonGunner = {
			Species = "Skeleton",
			Level = 2,
			Height = 5.5,
			Ranged = true,
			DisplayName = "Armored Crossbowman",
			Color = Color3.fromRGB(240, 240, 236),
			BodySize = Vector3.new(2.2, 3.3, 1.1),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		FogCaptain = {
			Species = "Skeleton",
			Level = 3,
			Height = 6.5,
			DisplayName = "Fog Captain",
			Color = Color3.fromRGB(240, 240, 236),
			BodySize = Vector3.new(2.6, 3.9, 1.3),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		FogCaptainArbalest = {
			Species = "Skeleton",
			Level = 3,
			Height = 6.5,
			Ranged = true,
			DisplayName = "Fog Captain Arbalest",
			Color = Color3.fromRGB(240, 240, 236),
			BodySize = Vector3.new(2.6, 3.9, 1.3),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		-- Miniboss: pulau Tipe 3, kadang di Final Siege (belum dipasang di pulau mana pun).
		BoneWarden = {
			Species = "Skeleton",
			Level = 4,
			Height = 8,
			DisplayName = "Bone Warden",
			Color = Color3.fromRGB(240, 240, 236),
			BodySize = Vector3.new(3.2, 4.8, 1.6),
			HeadColor = Color3.fromRGB(255, 255, 252),
		},
		-- Drowned d1-d4 (vault World_and_Enemies 4.2, user 2026-12-25): lambat, pukulan berat, sulit dipentalkan. Angka *(AI)*;
		-- jarak & tempo dirinci di fase algoritma. Hijau = warna greybox bila modelnya belum ada.
		Drowned = {
			Species = "Drowned",
			Level = 1,
			Height = 5,
			DisplayName = "Drowned",
			Color = Color3.fromRGB(58, 150, 84),
			BodySize = Vector3.new(2.3, 3, 1.2),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		DrownedHarpooner = {
			Species = "Drowned",
			Level = 1,
			Height = 5,
			Ranged = true,
			DisplayName = "Drowned Harpooner",
			Color = Color3.fromRGB(58, 150, 84),
			BodySize = Vector3.new(2.3, 3, 1.2),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		BarnacledDrowned = {
			Species = "Drowned",
			Level = 2,
			Height = 5.5,
			DisplayName = "Barnacled Drowned",
			Color = Color3.fromRGB(28, 84, 52),
			BodySize = Vector3.new(2.7, 3.4, 1.5),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		BarnacledHarpooner = {
			Species = "Drowned",
			Level = 2,
			Height = 5.5,
			Ranged = true,
			DisplayName = "Barnacled Harpooner",
			Color = Color3.fromRGB(28, 84, 52),
			BodySize = Vector3.new(2.7, 3.4, 1.5),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		AbyssalDrowned = {
			Species = "Drowned",
			Level = 3,
			Height = 6.5,
			DisplayName = "Abyssal Drowned",
			Color = Color3.fromRGB(28, 84, 52),
			BodySize = Vector3.new(2.6, 3.9, 1.3),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		AbyssalHarpooner = {
			Species = "Drowned",
			Level = 3,
			Height = 6.5,
			Ranged = true,
			DisplayName = "Abyssal Harpooner",
			Color = Color3.fromRGB(28, 84, 52),
			BodySize = Vector3.new(2.6, 3.9, 1.3),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		-- Miniboss: pulau Tipe 3, kadang di Final Siege (belum dipasang di pulau mana pun).
		TideWarden = {
			Species = "Drowned",
			Level = 4,
			Height = 8,
			DisplayName = "Tide Warden",
			Color = Color3.fromRGB(28, 84, 52),
			BodySize = Vector3.new(3.4, 4.8, 1.8),
			HeadColor = Color3.fromRGB(96, 190, 118),
		},
		-- Pirate d1-d4 (vault World_and_Enemies 4.2, user 2026-12-25): cepat, pukulan ringan dengan jeda pendek. Angka *(AI)*;
		-- jarak & tempo dirinci di fase algoritma. Merah = warna greybox bila modelnya belum ada.
		Pirate = {
			Species = "Pirate",
			Level = 1,
			Height = 5,
			DisplayName = "Deckhand",
			Color = Color3.fromRGB(184, 40, 40),
			BodySize = Vector3.new(2, 3, 1),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
		PirateGunner = {
			Species = "Pirate",
			Level = 1,
			Height = 5,
			Ranged = true,
			DisplayName = "Deckhand Gunner",
			Color = Color3.fromRGB(184, 40, 40),
			BodySize = Vector3.new(2, 3, 1),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
		Marauder = {
			Species = "Pirate",
			Level = 2,
			Height = 5.5,
			DisplayName = "Marauder",
			Color = Color3.fromRGB(112, 20, 28),
			BodySize = Vector3.new(2.4, 3.4, 1.3),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
		MarauderGunner = {
			Species = "Pirate",
			Level = 2,
			Height = 5.5,
			Ranged = true,
			DisplayName = "Marauder Gunner",
			Color = Color3.fromRGB(112, 20, 28),
			BodySize = Vector3.new(2.4, 3.4, 1.3),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
		Corsair = {
			Species = "Pirate",
			Level = 3,
			Height = 6.5,
			DisplayName = "Corsair",
			Color = Color3.fromRGB(112, 20, 28),
			BodySize = Vector3.new(2.4, 3.9, 1.3),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
		CorsairGunner = {
			Species = "Pirate",
			Level = 3,
			Height = 6.5,
			Ranged = true,
			DisplayName = "Corsair Gunner",
			Color = Color3.fromRGB(112, 20, 28),
			BodySize = Vector3.new(2.4, 3.9, 1.3),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
		-- Miniboss: pulau Tipe 3 (belum dipasang di pulau mana pun).
		BroadsideCaptain = {
			Species = "Pirate",
			Level = 4,
			Height = 8,
			DisplayName = "Broadside Captain",
			Color = Color3.fromRGB(112, 20, 28),
			BodySize = Vector3.new(3.2, 4.8, 1.7),
			HeadColor = Color3.fromRGB(224, 92, 84),
		},
	}, Enemies.Land) :: { [string]: LandEnemy },

	Ships = withStats("EnemyShips.Ships", {
		-- Pirate (Raiders): HP, meriam, dan salvo sama dengan faksi lain setingkat, tetapi paling cepat & lincah dan menembak
		-- dari jarak paling jauh. Angka *(AI)*.
		PirateSloop = {
			Level = 1,
			DisplayName = "Pirate Sloop",
			ExtraClearance = 4,
			SinkDepth = 34,
			SinkSeconds = 4,
			Color = Color3.fromRGB(120, 52, 48),
		},
		PirateBrigantine = {
			Level = 2,
			DisplayName = "Pirate Brigantine",
			ExtraClearance = 17,
			SinkDepth = 57,
			SinkSeconds = 5,
			Color = Color3.fromRGB(120, 52, 48),
		},
		PirateGalleon = {
			Level = 3,
			DisplayName = "Pirate Galleon",
			ExtraClearance = 29,
			SinkDepth = 69,
			SinkSeconds = 6,
			Color = Color3.fromRGB(120, 52, 48),
		},
		PirateManOWar = {
			Level = 4,
			DisplayName = "Pirate Man o' War",
			ExtraClearance = 44,
			SinkDepth = 83,
			SinkSeconds = 7,
			Color = Color3.fromRGB(120, 52, 48),
		},
		-- Khusus Aggressive Wave: lebih cepat dari Sloop biasa, sedikit di bawah StarterShip (MaxSpeed 60).
		RaiderSloop = {
			Model = "PirateSloop",
			DisplayName = "Raider Sloop",
			ExtraClearance = 4,
			SinkDepth = 34,
			SinkSeconds = 4,
			Color = Color3.fromRGB(48, 40, 52),
		},
		-- Skeleton (The Fog): lambat, tebal, berani mendekat. Tingkat = jumlah tiang. Jumlah peluru per salvo = jumlah meriam
		-- di model (2 / 3 / 5 / 7 per sisi).
		SkeletonSloop = {
			Level = 1,
			DisplayName = "Skeleton Sloop",
			ExtraClearance = 4,
			SinkDepth = 34,
			SinkSeconds = 4,
			Color = Color3.fromRGB(74, 70, 66),
		},
		SkeletonBrigantine = {
			Level = 2,
			DisplayName = "Skeleton Brigantine",
			ExtraClearance = 17,
			SinkDepth = 57,
			SinkSeconds = 5,
			Color = Color3.fromRGB(74, 70, 66),
		},
		SkeletonGalleon = {
			Level = 3,
			DisplayName = "Skeleton Galleon",
			ExtraClearance = 29,
			SinkDepth = 69,
			SinkSeconds = 6,
			Color = Color3.fromRGB(74, 70, 66),
		},
		SkeletonManOWar = {
			Level = 4,
			DisplayName = "Skeleton Man o' War",
			ExtraClearance = 44,
			SinkDepth = 83,
			SinkSeconds = 7,
			Color = Color3.fromRGB(74, 70, 66),
		},
		-- Drowned (The Fog): HP, meriam, dan salvo sama dengan Skeleton setingkat, tetapi sedikit lebih cepat dan menembak dari
		-- jarak menengah. Angka *(AI)*.
		DrownedSloop = {
			Level = 1,
			DisplayName = "Drowned Sloop",
			ExtraClearance = 4,
			SinkDepth = 34,
			SinkSeconds = 4,
			Color = Color3.fromRGB(62, 78, 74),
		},
		DrownedBrigantine = {
			Level = 2,
			DisplayName = "Drowned Brigantine",
			ExtraClearance = 17,
			SinkDepth = 57,
			SinkSeconds = 5,
			Color = Color3.fromRGB(62, 78, 74),
		},
		DrownedGalleon = {
			Level = 3,
			DisplayName = "Drowned Galleon",
			ExtraClearance = 29,
			SinkDepth = 69,
			SinkSeconds = 6,
			Color = Color3.fromRGB(62, 78, 74),
		},
		DrownedManOWar = {
			Level = 4,
			DisplayName = "Drowned Man o' War",
			ExtraClearance = 44,
			SinkDepth = 83,
			SinkSeconds = 7,
			Color = Color3.fromRGB(62, 78, 74),
		},
	}, EnemyShips.Ships) :: { [string]: ShipEnemy },

	-- Musuh baru dibuat saat layernya terbuka, dicicil satu per satu supaya server tidak tersendat.
	LayerRelease = { Interval = 0.05 }, -- dtk antar musuh

	-- Pencarian jalur musuh darat di medan bertingkat (Fortress & pulau yang punya layout). Di Fortress musuh juga
	-- menyerbu: tanpa batas jarak pulang dan menghancurkan gerbang yang menghalangi.
	Siege = {
		AgentRadius = 1.5,
		AgentHeight = 5,
		RepathSeconds = 1, -- jeda mencari jalur saat sasaran berpindah
		RepathDistance = 6, -- sasaran bergeser sejauh ini = cari jalur lagi
		RefreshSeconds = 4, -- cari ulang walau sasaran diam (gerbang bisa dibuka / hancur)
		NudgeDistance = 3, -- sasaran menempel dinding: jalur dicari ke titik sejauh ini di sekelilingnya (studs)
		WaypointReach = 2,
		WaypointHeight = 4.5, -- jalur di bibir tanjakan bisa 2 stud di bawah lantai; harus tetap < beda tinggi dua teras
		BeachRaid = { EnemyId = "Skeleton", Count = 4, Distance = 88, Spread = 5 }, -- tombol uji di panel DEV
	},

	-- Tempat melihat semua musuh sebagai patung + lapangan uji di sebelahnya (panel DEV "Enemy Gallery"; EnemyGalleryService).
	Gallery = {
		Origin = Vector3.new(-300, -320, -500), -- jauh di bawah laut, terpisah dari contoh pulau (WorldConfig.Showcase)
		GroundSize = Vector3.new(170, 4, 150),
		GroundColor = Color3.fromRGB(104, 112, 104),
		PlinthColor = Color3.fromRGB(96, 92, 88),
		PlinthSize = Vector3.new(8, 1, 8),
		Spacing = 13, -- jarak antar patung (studs)
		RowGap = 16, -- jarak antar baris (melee di depan, penembak di belakang)
		RowZ = -30, -- baris terdepan dari pusat lantai; patung menghadap +Z ke titik datang
		RowRise = 3, -- tiap baris di belakang lebih tinggi
		ArrivalZ = 0,
		LabelDistance = 120,
		LabelPixels = 40, -- piksel per stud tulisan di alas
		PlayerColor = Color3.fromRGB(140, 168, 189), -- boneka pembanding setinggi pemain
	},

	-- Galeri khusus kapal musuh + 2 plot perbandingan (panel DEV "Enemy Ship Gallery"; EnemyShipGalleryService).
	ShipGallery = {
		Origin = Vector3.new(-300, -320, -1450), -- jauh di bawah laut, terpisah dari EnemyGallery & Showcase
		GroundSize = Vector3.new(460, 4, 640),
		GroundColor = Color3.fromRGB(82, 92, 98),
		WaterColor = Color3.fromRGB(48, 128, 162),
		WaterTransparency = 0.68,
		WaterHeight = 10, -- tinggi garis air di atas lantai (studs), cukup untuk lunas d4 tanpa menembus lantai
		DeckSize = Vector3.new(120, 2, 24), -- panggung pandang di depan 2 plot perbandingan
		DeckColor = Color3.fromRGB(122, 102, 82),
		DeckZ = 250, -- posisi Z panggung pandang dari pusat lantai
		CompareZ = 160, -- posisi Z dua plot perbandingan (Slot 1 kiri, Slot 2 kanan)
		CompareGap = 18, -- jarak bersih antar tepi lambung Slot 1 & Slot 2 (studs)
		ComparePlateColor = Color3.fromRGB(66, 74, 82),
		ComparePlateSize = Vector3.new(34, 6, 1.5),
		GalleryStartZ = -10, -- baris pertama galeri kapal musuh di belakang plot perbandingan
		RowGap = 140, -- jarak antar baris faksi (studs); cukup untuk panjang Man o' War (104 studs)
		ColumnGap = 24, -- jarak bersih antar lambung kapal dalam satu baris (studs)
		LabelOffsetZ = 14, -- jarak papan nama di depan haluan/buritan kapal (studs)
		LabelSize = Vector3.new(26, 4.5, 1.2),
		LabelColor = Color3.fromRGB(46, 50, 56),
		LabelDistance = 320,
		LabelPixels = 28,
		DefaultSlots = {
			{ Kind = "Enemy", ShipId = "RaiderSloop" },
			{ Kind = "Player", ShipId = "Wavebreaker" },
		},
	},

	-- Cara mayat menghilang per Species: tergeletak selama Delay, lalu memudar selama Fade. Fog = larut menjadi kabut yang
	-- ikut hilang (faksi The Fog). Delay menunggu klip Death (EnemyAnimationsConfig); jenis tanpa klip langsung larut.
	LandDeath = {
		Skeleton = { Fog = true, Delay = 1.1, Fade = 2.4 },
		Drowned = { Fog = true, Delay = 1.1, Fade = 2.4 },
		Pirate = { Fog = false, Delay = 0.76, Fade = 0.35, Smoke = true }, -- hilang di balik bom asap yang ia banting (detik ke-0,76 klip Death)
	} :: { [string]: { Fog: boolean, Delay: number, Fade: number, Smoke: boolean? } },
	-- Bom asap Raiders. Size = fraksi Height.
	EscapeSmoke = {
		Color = Color3.fromRGB(118, 100, 82),
		Light = Color3.fromRGB(255, 196, 120), -- kilat saat bomnya pecah
		Count = 26,
		Size = 0.75,
		Speed = NumberRange.new(3, 9), -- studs/dtk
		Lifetime = NumberRange.new(0.9, 1.7),
		Transparency = 0.05, -- saat paling pekat
	},
	DeathFog = {
		Color = Color3.fromRGB(206, 216, 226),
		Interval = 0.06, -- dtk antar gumpalan selama tubuh memudar
		Size = 0.55, -- fraksi Height
		Rise = 1.2, -- studs/dtk
		Lifetime = NumberRange.new(1.4, 2.4),
		Transparency = 0.25, -- saat paling pekat
	},

	LandSpawn = {
		-- Musuh bermodel R15: pusat HumanoidRootPart & tebalnya sebagai bagian dari Height (sendi: skeleton_kit.py).
		RigRootRatio = 0.58494,
		RespawnSeconds = Enemies.RespawnSeconds,
		RespawnClearDistance = Enemies.RespawnClearDistance,
		ThinkInterval = 0.15, -- dtk antar keputusan AI
		ActiveDistance = 220, -- musuh diam bila tidak ada pemain sedekat ini (hemat server)
		EdgeMargin = 4, -- tidak berjalan lebih dekat dari ini ke tepi pulau (studs)
		WanderRadius = 8, -- berkeliaran sejauh ini dari titik asal (studs)
		WanderSpeedRatio = 0.4, -- kecepatan berkeliaran (fraksi WalkSpeed)
		LayoutLeash = Enemies.LayoutLeash,
		CoastFall = 4, -- pengganti FallBelow di pulau ber-layout: di bawah undakan terendah = tercebur
		CoastMargin = 22, -- pemain di batu tepi air sejauh ini dari Ground masih dianggap di pulau (studs)
		CeilingHeight = 180, -- pemain setinggi ini di atas pulau diabaikan (showcase ada di bawah Fortress)
		HomeHeight = 3, -- beda tinggi dari titik asal yang dianggap teras lain: pulang dulu lewat jalur (studs)
		WanderPause = { Min = 2, Max = 5 }, -- jeda antar titik keliaran (dtk)
		StuckSeconds = 1, -- dianggap macet bila tidak maju sejauh StuckDistance selama ini
		StuckDistance = 1,
		FallBelow = 8, -- lebih rendah dari permukaan pulau sejauh ini = jatuh ke laut, kembali ke titik asal
		AttackHeight = 6, -- beda tinggi paling jauh yang masih bisa dipukul (studs)
		AttackReachBonus = Enemies.AttackReachBonus,
		AlertSeconds = Enemies.AlertSeconds,
		LeashKeepRatio = Enemies.LeashKeepRatio,
		HeadSize = 1.2,
		ArmorPlate = { Height = 0.45, Outset = 0.15 }, -- pelat dada: tinggi (fraksi badan) & tonjolan (studs)
		RootSize = Vector3.new(2, 2, 1),
		SpawnLift = 0.3, -- angkat sedikit saat muncul (studs)
		StopReissueDistance = 1.5, -- MoveTo diulang bila tujuan bergeser lebih dari ini
		MoveReissueSeconds = 3,
		HumanoidHealth = 1e9, -- Humanoid.Health tidak dipakai; isi besar agar tidak mati sendiri
	},

	-- Kapal musuh berpatroli di sel laut kosong. Peluang per sel kosong di tiap layer.
	ShipSpawn = {
		ChancePerCell = EnemyShips.ChancePerCell :: { [number]: number },
		MaxPerLayer = EnemyShips.MaxPerLayer :: { [number]: number },
		ShipId = "PirateSloop", -- bila layer tidak ada di ClassWeights
		ClassWeights = EnemyShips.ClassWeights :: { [number]: { [string]: number } },
		RespawnSeconds = EnemyShips.RespawnSeconds,
		RespawnClearDistance = EnemyShips.RespawnClearDistance,
		PatrolRadiusRatio = 0.5, -- jari-jari patroli (fraksi HexRadius)
		ActiveDistance = 1300, -- kapal musuh diam bila kapal pemain lebih jauh dari ini
		MinLayer = 2, -- tidak pernah masuk layer di bawah ini (Fort aman)
		HullSize = Vector3.new(10, 5, 28), -- greybox; kapal bermodel memakai ukuran Hull cetakannya
		Acceleration = 9, -- studs/dtk²
		ThinkInterval = 0.2,
		PlacementTries = 8,
		PlacementCellRatio = 0.4, -- sebaran titik muncul dari pusat sel (fraksi jari-jari dalam sel)
		LandClearance = 30, -- jarak aman dari tepi beting (studs)
		AvoidShipRadius = 45, -- jarak aman minimum saat spawn / patroli
		-- Kapal musuh tidak menumpuk: pengejar dibagi ke beberapa jalur dan saling menjauh bila terlalu dekat.
		ChaseLanes = { 0, 48, 96 } :: { number }, -- tambahan jarak dari PreferredRange per jalur (studs)
		OrbitFollowGap = 65, -- jarak minimal antar pengejar searah di orbit yang sama (studs)
		SeparationRadius = 95, -- mulai saling menjauh sedekat ini (studs)
		SeparationWeight = 1.8, -- kuatnya menjauh dibanding arah tujuan
		SeparationSidestep = 0.65, -- menghindar ke kanan bila kapal lain tepat di depan
		SeparationMinSpeed = 0.3, -- perlambatan paling kuat di belakang kapal lain (fraksi kecepatan)
		ProbeDistances = { 45, 90, 140 } :: { number }, -- titik periksa di depan haluan (studs)
		AvoidAnglesDegrees = { 0, 25, -25, 50, -50, 80, -80, 120, -120 } :: { number },
		-- Penghindar tabrakan prediktif (CPA & kurva belok di ShipBrain).
		AvoidLookahead = 4.2, -- horizon waktu prediksi lintasan kapal (dtk)
		AvoidLargeShipBonus = 1.8, -- tambahan horizon (dtk) untuk kapal lambat belok (Galleon / Man o' War)
		AvoidTimeSteps = { 0.6, 1.4, 2.4, 3.6 } :: { number }, -- titik waktu simulasi lintasan kandidat (dtk)
		AvoidHeadingDegrees = { 0, 18, -18, 36, -36, 58, -58, 84, -84, 115, -115, 148, -148, 180 } :: { number },
		AvoidHullMargin = 14, -- jarak aman bersih antar tepi lambung saat manuver (studs)
		AvoidEmergencyMargin = 8, -- lebih dekat dari ini di jalur depan = rem darurat (studs)
		AvoidEmergencyTime = 2.2, -- tCPA di bawah ini memicu rem darurat & belok tajam (dtk)
		AvoidStarboardBias = 0.08, -- bias halus ke kanan (aturan laut COLREGs) saat berpapasan lurus
		AvoidHysteresisBonus = 0.16, -- bonus mempertahankan sisi belok sebelumnya agar tidak goyang kiri-kanan
		AvoidHeadingWeight = 0.35, -- ongkos menyimpang dari arah tujuan
		AvoidDangerWeight = 6.0, -- bobot penalti potensi tabrakan kapal lain
		AvoidLandWeight = 8.0, -- bobot penalti daratan / batas layer
		AvoidSlowSpeedRatio = 0.45, -- kecepatan alternatif saat ruang sempit
		AvoidBrakeSpeedRatio = 0.1, -- kecepatan saat rem darurat
		WaypointReach = 60, -- titik patroli dianggap tercapai bila sedekat ini
		WaypointTimeout = 40, -- ganti titik patroli bila belum tercapai selama ini (dtk)
		FirstShotDelay = EnemyShips.FirstShotDelay,
		MuzzleHeight = 3, -- greybox: tinggi moncong di atas pusat Hull (studs)
		MuzzleOutset = 1, -- moncong keluar dari sisi lambung (studs)
		SinkSeconds = 2.5,
		SinkDepth = 9,
		SinkTiltDegrees = 25,
		TestSpawn = { MinDistance = 100, MaxDistance = 140, Tries = 12 }, -- alat uji DEV: jarak dari pemain (studs)
		WreckageLinger = 0, -- tambahan jeda sebelum puing muncul (dtk)
		PitchRollScale = 0.6, -- goyangan ombak dibanding kapal pemain
		MastColor = Color3.fromRGB(86, 62, 40),
		SailColor = Color3.fromRGB(110, 28, 30),
		DeckColor = Color3.fromRGB(176, 140, 90),
		CannonColor = Color3.fromRGB(40, 40, 44),
	},
}
