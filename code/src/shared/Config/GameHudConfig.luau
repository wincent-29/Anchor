--!strict
-- Ukuran & jangkauan HUD Main Game (Bag, Hotbar, minimap, map penuh). Angka awal *(AI)*.

return {
	CompactShortestSide = 500, -- layar dengan sisi terpendek di bawah ini memakai ukuran ringkas (HP)

	Minimap = {
		Size = 150, -- piksel
		CompactSize = 104,
		RadiusStuds = 240, -- jarak dunia dari pusat ke tepi lingkaran
		UpdateInterval = 0.05, -- detik
		EdgePadding = 12, -- penanda X di luar jangkauan menempel sejauh ini dari tepi (piksel)
	},

	FullMap = {
		ScreenRatio = 0.78, -- dari sisi layar terpendek
		MaxSize = 720, -- piksel
		MinIslandSize = 14, -- piksel; pulau kecil tetap terlihat
	},

	Hotbar = { SlotSize = 56, CompactSlotSize = 44, Gap = 4, BottomMargin = 8 }, -- piksel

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

	Feed = { MaxEntries = 3, Lifetime = 2.6 },
}
