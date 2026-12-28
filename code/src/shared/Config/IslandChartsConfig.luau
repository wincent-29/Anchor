--!strict
-- Gambar pulau dari atas untuk peta (Client/Ui/MapView), dibuat tools/island_chart.py dari model aslinya.
-- `Span` = lebar gambar dalam stud (spans.json); pusat gambar = pusat pulau. Pulau tanpa entri = bentuk warna polos.
-- Model pulau direvisi: jalankan alatnya lagi, unggah, ganti `Image` & `Span` di sini.

export type Chart = { Image: string, Span: number }

return {
	LandRatio = 1 / 1.13, -- bagian gambar yang berisi daratan (sisanya air dangkal)
	RebuiltSuffix = "_Rebuilt", -- wujud kedua pulau (IslandPlansConfig.Dress)
	Images = {
		DS1_SignalCove = { Image = "rbxassetid://85851551091608", Span = 216 },
		DS2_Havenbrook = { Image = "rbxassetid://93147019983842", Span = 868 },
		DS2_Havenbrook_Rebuilt = { Image = "rbxassetid://99649419404946", Span = 868 },
		DS3_RedtideHold = { Image = "rbxassetid://138750155777467", Span = 519 },
		Fortress = { Image = "rbxassetid://88690284752438", Span = 351 },
		T1_AmberMeadow = { Image = "rbxassetid://135100830401933", Span = 233 },
		T1_MistyPines = { Image = "rbxassetid://74191438591955", Span = 237 },
		T1_MossyHollow = { Image = "rbxassetid://106176514410862", Span = 223 },
		T1_OldCampsite = { Image = "rbxassetid://74818635563573", Span = 241 },
		T1_Palms = { Image = "rbxassetid://133297610166843", Span = 223 },
		T1_VerdantGorge = { Image = "rbxassetid://81434175995856", Span = 235 },
		T2_Harbor = { Image = "rbxassetid://97091588657050", Span = 485 },
		T2_Lighthouse = { Image = "rbxassetid://90506508245581", Span = 482 },
		T2_Outpost = { Image = "rbxassetid://88808258820919", Span = 482 },
		T2_SailorsRest = { Image = "rbxassetid://126758388551250", Span = 482 },
		T2_ShipbreakerYard = { Image = "rbxassetid://133473827123837", Span = 485 },
		T2_SmugglersDen = { Image = "rbxassetid://134826795524236", Span = 482 },
		T3_FloodgateValley = { Image = "rbxassetid://120906081946917", Span = 887 },
		T3_PinewatchFort = { Image = "rbxassetid://86446690190392", Span = 873 },
		T3_TimberfallChute = { Image = "rbxassetid://126747225281041", Span = 862 },
	} :: { [string]: Chart },
}
