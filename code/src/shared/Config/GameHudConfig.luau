--!strict
-- Perilaku HUD Main Game. Bentuk, ukuran, dan letak elemen ada di StarterGui (assets/ui/builders/GameHud.luau).

export type Activity = { Seat: string?, Prompt: string?, Life: boolean?, Hud: { string }, Inputs: { string } }

return {
	CompactShortestSide = 500, -- layar dengan sisi terpendek di bawah ini memakai susunan HP

	-- Skala seluruh HUD (Ui/Hud).
	Layout = {
		Reference = Vector2.new(1280, 720), -- layar acuan desain PC
		CompactReference = Vector2.new(812, 375), -- layar acuan desain HP
		MinScale = 0.7,
		MaxScale = 1.25,
		CompactMaxScale = 1.4, -- tablet
		LargeJumpSide = 500, -- sisi terpendek di atas ini: tombol lompat Roblox memakai ukuran besar (120 px)
		-- Geseran tambahan di tablet supaya tidak menutupi tombol lompat besar, menurut Attribute JumpSide.
		TabletJumpShift = {
			Left = UDim2.fromOffset(-44, -14),
			Above = UDim2.fromOffset(0, -72),
		} :: { [any]: UDim2 },
		PressPop = 0.92, -- tombol aksi mengecil sebentar saat ditekan
		DisabledTint = Color3.fromRGB(170, 160, 150),
		DisabledTransparency = 0.45,
	},

	Minimap = {
		RadiusStuds = 500, -- jarak dunia dari pusat ke tepi lingkaran (di kapal / laut)
		UpdateInterval = 0.05, -- detik
		IconScale = 0.72, -- ukuran ikon dibanding Sea Chart
		EdgePadding = 14, -- penanda di luar jangkauan menempel sejauh ini dari tepi (piksel)
		-- Di pulau / Fortress dan tidak di kapal: zoom dekat supaya layout pulaunya terbaca.
		Land = {
			SpanRatio = 0.55, -- radius = lebar pulau x ini, dibatasi MinRadius & MaxRadius
			MinRadius = 110, -- stud
			MaxRadius = 180, -- stud; makin kecil makin dekat di pulau besar
			EnterMargin = 10, -- stud di luar tepi pulau yang sudah dihitung di pulau
			LeaveMargin = 40, -- baru dianggap pergi sejauh ini, supaya tidak bolak-balik zoom di pantai
			Smoothing = 8, -- makin besar makin cepat (8 = sekitar 0,5 detik)
			PlayerScale = 1.6, -- pengali panah pemain, supaya tidak tenggelam di gambar pulau
		},
	},

	-- Sea Chart layar penuh (MapController, Ui/ChartCamera, Ui/ChartInput).
	FullMap = {
		MinIslandSize = 40, -- piksel; pulau kecil tetap terlihat
		MarkTapRadius = 20, -- piksel: ketukan sedekat ini dari tanda = menghapusnya
		FitMargin = 0.9, -- bagian layar yang diisi seluruh peta saat zoom paling jauh
		IslandFill = 0.8, -- zoom paling dekat di atas pulau: pulau mengisi sebanyak ini dari sisi layar terpendek
		HexFill = 1, -- zoom paling dekat di laut kosong: 1 grid mengisi sebanyak ini
		FocusReach = 0.75, -- pulau dianggap dituju bila titik zoom sedekat ini (x lebar gambarnya)
		WheelStep = 1.22, -- pengali zoom per takik roda mouse
		WheelMax = 3, -- takik sekaligus paling banyak (roda bebas / trackpad)
		ButtonStep = 1.6, -- pengali zoom per ketukan tombol + / -
		HoldRate = 2.6, -- pengali zoom per detik (trigger gamepad, tombol = dan -)
		PanSpeed = 0.9, -- layar per detik (stick gamepad, tombol panah)
		Smoothing = 14, -- makin besar makin cepat sampai ke zoom tujuan
		DragThreshold = 8, -- piksel; gerak di bawah ini tetap dihitung ketukan
		NameHexSize = 230, -- piksel: nama pulau muncul saat tinggi 1 grid mencapai ini
	},

	-- Menyeret tool keluar dari Hotbar untuk menjatuhkannya (Ui/DragOut).
	DragOut = {
		Threshold = 10, -- piksel; gerak di bawah ini tetap dihitung ketukan
		Margin = 14, -- piksel di luar tepi Hotbar yang masih dihitung di dalam
		GhostScale = 1.15, -- ukuran ikon yang diseret dibanding ikon di slot
		SourceTransparency = 0.7, -- ikon di slot selama diseret
		SuppressTime = 0.1, -- detik setelah dilepas: ketukan slot itu diabaikan
		HintColor = Color3.fromHex("fff3d6"),
		ZIndex = 50,
	},

	-- Aura tool di Hotbar (Ui/TierAura). Angka = transparansi (0 pekat, 1 hilang) saat redup & saat terang;
	-- Slot = pendar di luar slot, Shape = pendar mengikuti bentuk tool. Warnanya ToolsConfig.TierColors.
	TierAura = {
		PulseSeconds = 2.4,
		Tiers = {
			[1] = { Slot = { Rest = 1, Peak = 0.75 }, Shape = { Rest = 0.6, Peak = 0.4 } },
			[2] = { Slot = { Rest = 0.55, Peak = 0.2 }, Shape = { Rest = 0.6, Peak = 0.3 } },
			[3] = { Slot = { Rest = 0.4, Peak = 0.05 }, Shape = { Rest = 0.6, Peak = 0.25 } },
			[4] = { Slot = { Rest = 0.2, Peak = 0 }, Shape = { Rest = 0.45, Peak = 0.1 } },
		} :: { [number]: { Slot: { Rest: number, Peak: number }, Shape: { Rest: number, Peak: number } } },
	},

	-- HP pemain di kiri bawah.
	PlayerHealth = {
		LowRatio = 0.3, -- di bawah ini bar berdenyut
		PulseSeconds = 0.8,
		PulsePop = 1.04,
	},

	-- Ikon kapal dengan cincin HP.
	ShipHealth = {
		SegmentHealth = 300, -- 1 sektor cincin = HP sebanyak ini
		Thickness = 10, -- piksel
		Ticks = 72, -- kehalusan cincin
		DividerWidth = 3,
	},

	-- Peringatan Aggressive Wave & bar HP Fortress (di bawah bar atas).
	Wave = {
		FortressLinger = 5, -- dtk bar HP Fortress tetap tampil setelah HP-nya berubah
		UpdateInterval = 0.1,
	},

	-- Penanda teman yang tumbang.
	Life = {
		MarkerSize = Vector2.new(156, 40), -- piksel
		MarkerHeight = 4, -- studs di atas pusat badan
	},

	-- Daftar kru AI & menu perintahnya (kiri layar).
	CrewAi = {
		CardStep = 63, -- piksel dari kartu ke kartu (PC, ke bawah)
		CompactCardStep = 52, -- HP: lingkaran berjajar ke samping
		VisibleCards = 3, -- sisanya digulir
		MarkerSize = Vector2.new(170, 44),
		MarkerHeight = 3.6, -- studs di atas pusat badan
		MarkerDistance = 70,
		SaySeconds = 2.5, -- lama ucapan tampil
		UpdateInterval = 0.25,
		PromptDistance = 5, -- buka perintah AI di dekat pemain (studs)
	},

	-- Balon taktik NPC & tampilan uji otaknya (SquadController).
	Squad = {
		MaxDistance = 60,
		SaySeconds = 1.8,
		BubbleSize = Vector2.new(160, 24),
		BubbleTextSize = 15,
		BubbleHeight = 4, -- studs di atas badan
		Wordless = { Skeleton = true, Drowned = true } :: { [string]: boolean }, -- memakai tanda, bukan kata
		DebugSize = Vector2.new(190, 36),
		DebugHeight = 5.5,
	},

	-- Captain's Wheel. Tahan, geser kiri / kanan, lepas.
	ShipWheel = {
		DeadZone = 34, -- geseran (piksel) sebelum sebuah sisi terpilih
		StickDeadZone = 0.45,
		OpenPop = 0.7, -- membesar dari skala ini saat dibuka
		TurnSeconds = 0.14,
		TurnDegrees = 28, -- kemudi berputar ke sisi yang dipilih
		UpdateInterval = 0.1,
	},

	Feed = { MaxEntries = 3, Lifetime = 2.6 },

	-- Quest pulau: kartu tujuan, penanda dunia, dan tulisan besar (QuestController, Ui/Quest*).
	Quest = {
		UpdateInterval = 0.25, -- detik; hitung mundur & jarak ke pulau
		ApproachDistance = 350, -- kartu misi utama tampil sejauh ini dari tepi pulau (studs)
		LeaveMargin = 25, -- kartu yang sudah tampil baru hilang sejauh ini lewat batasnya (studs)
		IslandHeight = 250, -- lebih tinggi / rendah dari ini = bukan di pulau itu (contoh di bawah laut)
		SideHold = 4, -- quest sampingan tampil minimal selama ini sebelum diganti quest lain (detik)
		DoneSeconds = 4, -- lama tulisan "Complete!"
		UrgentSeconds = 15, -- sisa waktu saat hitung mundur berganti warna
		Colors = {
			Main = Color3.fromRGB(255, 206, 105),
			Side = Color3.fromRGB(125, 205, 255),
			Done = Color3.fromRGB(140, 220, 130),
			Urgent = Color3.fromRGB(255, 135, 70),
			Text = Color3.new(1, 1, 1),
			Outline = Color3.fromRGB(25, 20, 16),
		} :: { [string]: Color3 },
		-- PC: di bawah pesan singkat, di atas tombol Bag. HP: kanan sudah penuh (minimap, pesan, Bag, tombol aksi),
		-- jadi di kiri, antara kru AI dan joystick.
		Cards = {
			Size = Vector2.new(260, 96), -- satu kartu
			CompactSize = Vector2.new(245, 62),
			Gap = 6,
			Anchor = Vector2.new(1, 0),
			Position = UDim2.new(1, -12, 0, 384),
			CompactAnchor = Vector2.zero,
			CompactPosition = UDim2.fromOffset(12, 148),
			CompactScale = 0.85,
			BackColor = Color3.fromRGB(28, 24, 22),
			BackTransparency = 0.25,
			SlideDistance = 60, -- piksel
			SlideSeconds = 0.3,
			StepPop = 1.06,
		},
		Marker = {
			Size = Vector2.new(72, 64), -- piksel
			Center = Vector2.new(36, 26), -- titik tujuan di dalam gambar
			CompactScale = 0.85,
			DiamondSize = 15,
			TipSize = 9,
			PointerRadius = 15,
			-- Penanda berhenti di kotak ini (bagian layar dari tepi) supaya tidak menutupi HUD di pinggir.
			Edge = { Side = 0.24, Top = 0.24, Bottom = 0.25 },
			CompactEdge = { Side = 0.32, Top = 0.28, Bottom = 0.28 },
			NearDistance = 12, -- memudar bila pemain sedekat ini (studs)
			AimRadius = 26, -- memudar bila bidikan sedekat ini (piksel)
			FadedTransparency = 0.8,
			FadeSpeed = 12, -- makin besar makin cepat
		},
		-- Di bawah peringatan wave, HP Fortress, dan kabar FogHud.
		Banner = {
			Position = UDim2.new(0.5, 0, 0, 268),
			CompactPosition = UDim2.new(0.5, 0, 0, 175),
			Size = Vector2.new(620, 52),
			CompactSize = Vector2.new(560, 46),
			CompactScale = 0.55,
			HoldSeconds = 4, -- termasuk muncul, sebelum memudar
			FadeSeconds = 0.3,
			GapSeconds = 0.25,
			MaxQueue = 4, -- yang paling lama menunggu dibuang
			Pop = 1.12,
		},
	},

	-- Mode aktivitas kapal: selama aktif, HUD di SecondaryHud disembunyikan kecuali yang disebut `Hud`, panel ditutup,
	-- prompt lain mati, dan hanya input di `Inputs` yang jalan. HP pemain, HP kapal, dan pesan selalu tampil.
	Activity = {
		SecondaryHud = {
			"TopBar",
			"MapHud",
			"InventoryHud",
			"InventoryPanel",
			"MerchantPanel",
			"WeaponHud",
			"CrosshairHud",
			"ToolSkillHud",
			"DigHud",
			"CrewAiHud",
			"ShipWheelHud",
			"QuestHud",
			"QuestMarkerHud",
		} :: { string },
		AlwaysInputs = { "ToggleDevPanel" } :: { string },
		-- Aktivitas baru = 1 entri. `Seat` = nama Seat yang diduduki; `Prompt` = nama ProximityPrompt yang ditahan;
		-- `Life` = berlaku selama pemain tumbang / mati (mengalahkan yang lain).
		List = {
			Helm = {
				Seat = "HelmSeat",
				Hud = { "TopBar", "MapHud", "ShipWheelHud", "QuestHud", "QuestMarkerHud" },
				Inputs = { "ToggleMap", "ShipWheel" },
			},
			Cannon = {
				Seat = "CannonSeat",
				Hud = { "QuestHud", "QuestMarkerHud" },
				Inputs = { "UseTool", "LeaveCannon" },
			},
			Repair = { Prompt = "RepairPrompt", Hud = {}, Inputs = {} },
			Revive = { Prompt = "RevivePrompt", Hud = {}, Inputs = {} },
			Downed = { Life = true, Hud = {}, Inputs = {} },
			Push = { Prompt = "PushPrompt", Hud = { "TopBar", "QuestHud", "QuestMarkerHud" }, Inputs = {} },
		} :: { [string]: Activity },
	},
}
