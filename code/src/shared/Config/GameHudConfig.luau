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
		RadiusStuds = 500, -- jarak dunia dari pusat ke tepi lingkaran
		UpdateInterval = 0.05, -- detik
		IconScale = 0.72, -- ukuran ikon dibanding Sea Chart
		EdgePadding = 14, -- penanda di luar jangkauan menempel sejauh ini dari tepi (piksel)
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
		} :: { string },
		AlwaysInputs = { "ToggleDevPanel" } :: { string },
		-- Aktivitas baru = 1 entri. `Seat` = nama Seat yang diduduki; `Prompt` = nama ProximityPrompt yang ditahan;
		-- `Life` = berlaku selama pemain tumbang / mati (mengalahkan yang lain).
		List = {
			Helm = {
				Seat = "HelmSeat",
				Hud = { "TopBar", "MapHud", "ShipWheelHud" },
				Inputs = { "ToggleMap", "ShipWheel" },
			},
			Cannon = { Seat = "CannonSeat", Hud = {}, Inputs = { "UseTool", "LeaveCannon" } },
			Repair = { Prompt = "RepairPrompt", Hud = {}, Inputs = {} },
			Revive = { Prompt = "RevivePrompt", Hud = {}, Inputs = {} },
			Downed = { Life = true, Hud = {}, Inputs = {} },
			Push = { Prompt = "PushPrompt", Hud = { "TopBar" }, Inputs = {} },
		} :: { [string]: Activity },
	},
}
