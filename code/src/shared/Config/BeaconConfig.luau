--!strict
-- Beacon = monolith batu (GM-06): penanda progres pulau & pembuka layer (vault Design/Map_and_Exploration bagian 5).
-- Letak Beacon Fortress ada di Plans/FortressPlan (Places.Beacon).

return {
	HoldDuration = 3, -- placeholder requirement sampai misi pulau ada; celah batu menyala selama ini
	ActivationDistance = 14, -- dari tengah monolith, setinggi PromptHeight (kakinya sendiri selebar 6)
	ActivationSlack = 6, -- toleransi server untuk latensi (studs)
	PromptHeight = 5,

	FinalScale = 1.3, -- ukuran monolith Final Island
	StoneTint = Color3.fromRGB(205, 200, 190), -- warna batu di pulau (mengalikan tekstur)
	FortressTint = Color3.fromRGB(150, 160, 156), -- senada batu berlumut Fortress

	Color = Color3.fromRGB(60, 225, 235), -- api, celah, pilar, & gelombang
	FinalColor = Color3.fromRGB(176, 120, 255),
	UnlitColor = Color3.fromRGB(62, 62, 60), -- celah & bara saat padam

	-- Bentuk dari kaki monolith, skala 1. Angkanya sama dengan assets/models/source/monolith.py: ubah keduanya.
	Shape = {
		Core = { Size = Vector3.new(4, 22.4, 4), Y = 12.2 }, -- Part "Beacon", tersembunyi di dalam mesh; menahan kamera
		Blockers = { -- kolisi tak terlihat
			{ Size = Vector3.new(11.8, 1.5, 11.8), Y = 0.75 },
			{ Size = Vector3.new(9.2, 1.5, 9.2), Y = 2.25 },
			{ Size = Vector3.new(6.4, 21.8, 6.4), Y = 13.9 },
		},
		Glow = { -- celah antar balok, dari bawah
			{ Size = Vector3.new(6.3, 0.6, 6.3), Y = 3.2 },
			{ Size = Vector3.new(5.7, 0.6, 5.7), Y = 10 },
			{ Size = Vector3.new(5, 0.6, 5), Y = 16.4 },
			{ Size = Vector3.new(4.5, 0.6, 4.5), Y = 21.8 },
		},
		Coal = { Size = Vector3.new(4.4, 0.6, 4.4), Y = 24 },
		FlameY = 24.4,
	},

	-- ===== Efek (klien) =====
	Charge = {
		CoolSeconds = 0.6, -- celah padam lagi bila tombol dilepas
		Pitch = NumberRange.new(0.7, 1.6), -- nada dengung dari mulai sampai penuh
	},
	Burst = {
		Delay = 0.35, -- hening sesaat: cahaya tersedot ke puncak sebelum meledak
		FlashSeconds = 1.2, -- pilar & lampu dari terang sekali ke keadaan tetap
		FlashLight = 5,
		Sparks = 40,
	},
	Wave = {
		Seconds = 4, -- dari monolith sampai tepi kabut pulau; kabut ikut terbuka selama ini
		FortressRadius = 60, -- Fortress tidak berkabut: gelombangnya kecil saja
		FortressSeconds = 1.6,
		Rings = { { Delay = 0, Height = 2.2, Transparency = 0.6 }, { Delay = 0.3, Height = 1.1, Transparency = 0.8 } },
		StartRadius = 7,
		PuffRate = 34, -- gumpalan kabut yang terdorong di tepi gelombang, per detik
		PuffHeight = 16,
		PuffSize = 26,
		PuffTransparency = 0.6,
	},
	Flame = {
		Rate = 34,
		Size = 4,
		Transparency = 0.5,
		Speed = NumberRange.new(9, 14), -- makin cepat makin tinggi apinya
		LightRange = 30,
		LightBrightness = 1.1,
		SparkRate = 5,
	},
	Pillar = { -- pilar cahaya ke langit; terlihat dari pulau lain
		Height = 260,
		FadeIn = 0.06, -- bagian bawah yang memudar supaya apinya terlihat (0..1 dari Height)
		-- Berlapis dari inti ke luar supaya tepinya lembut.
		Layers = {
			{ Width = 1.6, BurstWidth = 5, Transparency = 0.6, BurstTransparency = 0.1 },
			{ Width = 3.4, BurstWidth = 9, Transparency = 0.8, BurstTransparency = 0.45 },
			{ Width = 5.6, BurstWidth = 14, Transparency = 0.9, BurstTransparency = 0.7 },
		},
	},
	Sound = {
		Charge = { Asset = "rbxassetid://74763443042701", Volume = 0.5 },
		Burst = { Asset = "rbxassetid://79774212748546", Volume = 0.9 },
		Range = 320, -- terdengar sejauh ini (studs), makin jauh makin pelan
	},
}
