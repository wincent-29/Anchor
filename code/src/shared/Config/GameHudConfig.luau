--!strict
-- Ukuran & jangkauan HUD Main Game (Bag, Hotbar, minimap, map penuh). Angka awal *(AI)*.

export type Activity = { Seat: string?, Prompt: string?, Life: boolean?, Hud: { string }, Inputs: { string } }

return {
	CompactShortestSide = 500, -- layar dengan sisi terpendek di bawah ini memakai ukuran ringkas (HP)

	Minimap = {
		Size = 150, -- piksel
		CompactSize = 104,
		RadiusStuds = 500, -- jarak dunia dari pusat ke tepi lingkaran
		UpdateInterval = 0.05, -- detik
		EdgePadding = 12, -- penanda X di luar jangkauan menempel sejauh ini dari tepi (piksel)
	},

	FullMap = {
		ScreenRatio = 0.78, -- dari sisi layar terpendek
		MaxSize = 720, -- piksel
		MinIslandSize = 14, -- piksel; pulau kecil tetap terlihat
	},

	Hotbar = {
		SlotSize = 56, -- piksel
		CompactSlotSize = 44,
		Gap = 6,
		BottomMargin = 8,
		RarityThickness = 2,
		-- Slot tambahan di atas Hotbar (alat uji Unlimited Slots di panel DEV).
		ExtraSlotSize = 38,
		ExtraColumns = 10,
	},

	-- Panel item (Backpack, container, barrel kapal, teman kru).
	Panel = {
		Columns = 4,
		Rows = 4.5, -- baris yang terlihat; setengah baris = petunjuk bisa digulir
		CompactRows = 2.6,
		CellSize = 72, -- piksel
		CompactCellSize = 60,
		Gap = 6,
	},

	-- Panel Merchant (Sell & Buy berdampingan).
	Merchant = {
		SectionWidth = 310, -- piksel
		CompactSectionWidth = 270,
		Height = 400,
		CompactHeight = 280,
		RowHeight = 48,
	},

	-- Ikon kapal dengan cincin HP.
	ShipHealth = {
		SegmentHealth = 300, -- 1 sektor cincin = HP sebanyak ini
		Size = 64, -- piksel
		Thickness = 8,
		Ticks = 72, -- kehalusan cincin
		DividerWidth = 3,
	},

	-- Peringatan Aggressive Wave & bar HP Fortress (di bawah bar atas).
	Wave = {
		Top = 58, -- piksel dari tepi atas
		Width = 340,
		AlertHeight = 28,
		FortressHeight = 18,
		FortressLinger = 5, -- dtk bar HP Fortress tetap tampil setelah HP-nya berubah
		UpdateInterval = 0.1,
	},

	-- Panel tumbang / mati dan penanda teman yang tumbang.
	Life = {
		Width = 300, -- piksel
		BottomMargin = 16, -- Hotbar disembunyikan selama panel ini tampil
		MarkerSize = Vector2.new(130, 26),
		MarkerHeight = 4, -- studs di atas pusat badan
	},

	-- Daftar kru AI & menu perintahnya (kiri layar, di bawah minimap).
	CrewAi = {
		Width = 170, -- piksel
		CompactWidth = 140,
		CardHeight = 44,
		CompactCardHeight = 40,
		Gap = 4,
		ButtonTextSize = 18,
		AbilityTextSize = 14,
		MenuWidth = 300, -- menu perintah, 2 kolom tombol
		MenuButtonHeight = 44,
		MarkerSize = Vector2.new(170, 44),
		MarkerHeight = 3.6, -- studs di atas pusat badan
		MarkerDistance = 70,
		SaySeconds = 2.5, -- lama ucapan tampil
		UpdateInterval = 0.25,
		PromptDistance = 5, -- buka perintah AI di dekat pemain (studs)
	},

	-- Captain's Wheel: setengah kemudi di atas Hotbar. Tahan, geser kiri / kanan, lepas.
	ShipWheel = {
		IdleSize = 92, -- piksel; diameter kemudi saat tidak ditahan (yang terlihat setengahnya)
		OpenSize = 330, -- saat ditahan
		CompactIdleSize = 80,
		CompactOpenSize = 270,
		Gap = 26, -- jarak dari Hotbar; tempat tulisan status
		StatusWidth = 260,
		StatusHeight = 20,
		DeadZone = 34, -- geseran (piksel) sebelum sebuah sisi terpilih
		StickDeadZone = 0.45,
		OpenSeconds = 0.14,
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
