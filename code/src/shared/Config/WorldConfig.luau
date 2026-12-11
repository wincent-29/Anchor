--!strict
-- Dunia Main Game: laut, Fortress pusat, dermaga (vault Design/Map_and_Exploration, Ship_and_Fortress bagian 5).
-- GREYBOX sampai Map Generator hex (Tahap 2) dan aset final ada. Angka sementara *(AI)*.

return {
	SeaLevel = 0, -- tinggi permukaan air (Y)
	OceanSize = 1600, -- sisi kotak laut (studs); nanti diganti ukuran grid hex per mode
	OceanDepth = 40,

	Fortress = {
		Size = Vector3.new(80, 14, 80), -- pulau Fort greybox (puncak = SeaLevel + 4)
		DockOffset = Vector3.new(0, 0, -95), -- posisi spawn kapal relatif pusat Fort (di luar beting)
	},

	-- Pulau uji grounding sampai Map Generator ada (dihapus saat Tahap 2).
	TestIslands = {
		{ Position = Vector3.new(0, 0, -260), Size = Vector3.new(90, 12, 90) },
	},

	-- Lebar pantai dangkal (beting) di sekeliling pulau greybox.
	ShoalWidth = 18,
	ShoalDepth = 3, -- kedalaman beting di bawah SeaLevel (lebih dangkal dari Draft kapal)
}
