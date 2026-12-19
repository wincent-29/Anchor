--!strict
-- Dunia Main Game: laut, Fortress pusat, dermaga, grid hex pointy-top berlapis, Beacon & kabut
-- (vault Design/Map_and_Exploration, Ship_and_Fortress bagian 5).
-- Pulau masih GREYBOX (prefab = ukuran + warna) sampai aset final ada. Angka awal *(AI)*.

local Plan = require(script.Parent.Plans.FortressPlan)

return {
	SeaLevel = 0, -- tinggi permukaan air (Y)
	OceanDepth = 40,
	OceanMargin = 600, -- laut tambahan di luar sel terluar (studs) untuk Terrain Water renang

	Fortress = {
		Size = Vector3.new(200, 14, 200), -- pulau Fort (puncak = SeaLevel + 4); isinya di FortressLayoutConfig
		DockOffset = Plan.Places.Dock.Position, -- kapal bersandar di samping dermaga, haluan menghadap laut (-Z)
		BeaconOffset = Plan.Places.Beacon.Position, -- kaki Beacon relatif permukaan Fort (atap benteng utama)
		SpawnOffset = Plan.Places.Spawn.Position, -- di balik gerbang utama, menghadap tangga besar
	},

	-- Lebar pantai dangkal (beting) di sekeliling pulau greybox.
	ShoalWidth = 18,
	ShoalDepth = 3, -- kedalaman beting di bawah SeaLevel (lebih dangkal dari Draft kapal)

	-- ===== Map Generator hex (Tahap 2) =====
	Map = {
		-- ===== UKURAN GRID (ubah angka ini saja) =====
		-- HexRadius = jari-jari 1 sel hex (pusat -> sudut), studs. Generator, batas kabut kapal, dinding kabut,
		-- dan ukuran laut renang semuanya membaca angka ini.
		--   Lebar sel sisi-ke-sisi = sqrt(3) x R (960 -> ~1663 stud); ujung-ke-ujung = 2 x R (1920 stud).
		--   Lebar peta ~ 2 x ((Layer - 1) x sqrt(3) x R + R): 3 layer ~8570 stud, 4 layer ~11900 stud (R = 960).
		--   Pulau terbesar (+ beting + IslandMargin) harus muat di sel; generator memberi warning bila tidak.
		HexRadius = 960,
		DebugSeed = nil :: number?, -- isi angka untuk mengulang peta tertentu (Studio)
		NeighborPenalty = 1.6, -- makin besar, pulau makin menyebar (bobot = 1 / (1 + tetanggaPulau * penalti))
		InnerNeighborWeight = 0.5, -- tetangga pulau di layer dalam dihitung setengah
		IslandMargin = 30, -- jarak aman tepi beting ke tepi sel saat digeser acak (studs)
		MaxJitterRatio = 0.25, -- geser acak pusat pulau maks. (fraksi HexRadius), tetap dibatasi ukuran sel

		-- Bobot tipe pulau per layer (makin luar makin bagus & berbahaya). Layer tanpa entri memakai entri terakhir.
		TypeWeights = {
			[2] = { Type1 = 75, Type2 = 25, Type3 = 0 },
			[3] = { Type1 = 35, Type2 = 40, Type3 = 25 },
			[4] = { Type1 = 10, Type2 = 45, Type3 = 45 },
		},

		-- Chained Island: maksimal 1 rantai per sesi, wajib berisi minimal 1 pulau Tipe 3.
		Chain = {
			Enabled = true,
			MinLength = 2,
			MaxLength = 3,
		},

		-- Pool prefab GREYBOX per tipe (Smart Prefab Placement). Id = kontrak nama prefab final
		-- di ServerStorage.Assets.Islands.<Id> nanti (Design Backlog GM-05).
		Prefabs = {
			Type1 = {
				{ Id = "T1_Cove", Size = Vector3.new(70, 12, 60), Color = Color3.fromRGB(226, 205, 150) },
				{ Id = "T1_Reef", Size = Vector3.new(60, 10, 80), Color = Color3.fromRGB(216, 200, 140) },
				{ Id = "T1_Palms", Size = Vector3.new(80, 12, 70), Color = Color3.fromRGB(206, 196, 130) },
			},
			Type2 = {
				{ Id = "T2_Outpost", Size = Vector3.new(110, 14, 95), Color = Color3.fromRGB(170, 190, 120) },
				{ Id = "T2_Ruins", Size = Vector3.new(95, 14, 115), Color = Color3.fromRGB(160, 170, 130) },
				{ Id = "T2_Harbor", Size = Vector3.new(120, 14, 100), Color = Color3.fromRGB(150, 185, 110) },
			},
			Type3 = {
				{ Id = "T3_Village", Size = Vector3.new(150, 16, 130), Color = Color3.fromRGB(120, 160, 90) },
				{ Id = "T3_Temple", Size = Vector3.new(135, 16, 150), Color = Color3.fromRGB(110, 140, 100) },
				{ Id = "T3_Volcano", Size = Vector3.new(160, 18, 140), Color = Color3.fromRGB(130, 110, 100) },
			},
			Final = {
				{ Id = "Final_Citadel", Size = Vector3.new(180, 20, 180), Color = Color3.fromRGB(90, 80, 95) },
			},
		},
	},

	-- ===== Beacon (penanda progres pulau & pembuka layer) =====
	Beacon = {
		HoldDuration = 3, -- placeholder requirement sampai misi pulau ada
		ActivationDistance = 12,
		Size = Vector3.new(3, 12, 3),
		UnlitColor = Color3.fromRGB(105, 85, 65),
		LitColor = Color3.fromRGB(255, 170, 60),
		LightRange = 26, -- lebih besar dari ini membuat tembok benteng silau
		LightBrightness = 1.2,
	},

	-- ===== Kabut (vault Design/Map_and_Exploration bagian 3) =====
	-- Tipe 0 = bening (layer selesai & sekitar Beacon menyala), 1 = laut layer yang sedang dijelajahi,
	-- 2 = pulau yang Beacon-nya belum menyala, 3 = semua layer terkunci.
	Fog = {
		Color = Color3.fromRGB(108, 122, 135), -- dinding & kubah (Neon: tampil jauh lebih terang dari angkanya)
		PuffColor = Color3.fromRGB(214, 222, 230), -- gumpalan
		TransitionSeconds = 5, -- lama kabut layer menyusut / berganti saat layer terbuka
		ClearRadiusRatio = 1.1, -- radius bening di sekitar Beacon menyala (fraksi HexRadius)

		-- Tipe 3: batas keras di tepi layer terbuka. Kapal yang haluannya masuk sel terkunci didorong balik.
		BoundaryPushSpeed = 10, -- studs/detik ke arah pusat
		BoundaryProbeAhead = 45, -- cek sel di depan haluan (studs) agar kapal berhenti sebelum menembus kabut
		Boundary = {
			-- Lapis dinding dari dalam ke luar; tinggi bertingkat supaya tepi atasnya memudar.
			Layers = {
				{ Offset = 0, Height = 80 },
				{ Offset = 14, Height = 115 },
				{ Offset = 28, Height = 150 },
			},
			FarTransparency = 0.15, -- tiap lapis, dilihat dari jauh: tidak tembus pandang
			NearTransparency = 0.42, -- tiap lapis, dilihat dari dekat: siluet samar
			NearDistance = 90, -- studs
			FarDistance = 320,
			PassDistance = 15, -- dinding larut sejauh ini di baliknya; hanya terlihat bila pemain sendiri di dalam kabut
			RecedeDistance = 90, -- dinding lama mundur sejauh ini sambil memudar
			PuffRate = 3, -- gumpalan per detik tiap sisi sel
			PuffHeight = 50,
			PuffDepth = 20,
			PuffDistance = 420, -- gumpalan hanya dibuat sedekat ini dari kamera (hemat HP)
		},

		-- Kamera pemain tidak boleh menembus kabut tipe 2 & 3 (Client/Fog/FogCamera).
		Camera = {
			Margin = 10, -- jarak kamera dari dinding layer terkunci (studs)
			DomeMargin = 4, -- jarak kamera dari kubah pulau
			StepSize = 5, -- kerapatan pengecekan sepanjang arah kamera; makin kecil makin teliti & berat
			ReturnSpeed = 6, -- kecepatan mundur lagi setelah jalur bebas
			MinDistance = 1, -- kamera sedekat ini (orang pertama) tidak perlu dicek
		},

		-- Tipe 2: kubah di sekeliling pulau.
		Island = {
			Margin = 6, -- jarak kubah terdalam dari tepi beting (studs)
			ShellScales = { 1, 1.12, 1.24 } :: { number },
			HeightRatio = 0.55, -- tinggi dibanding jari-jari
			Transparency = 0.34, -- tiap lapis
			ApproachDistance = 80, -- kubah mulai larut sejauh ini dari tepinya saat pemain mendekat (studs)
			AppearSeconds = 1,
			ClearSeconds = 4, -- kubah menyusut setelah Beacon menyala
			ShrunkScale = 0.6, -- ukuran terakhir saat menghilang
			PuffRate = 4,
			PuffHeight = 24,
			PuffDistance = 420,
		},

		-- Gumpalan ParticleEmitter untuk tipe 2 & 3.
		Puff = {
			Texture = "rbxasset://textures/particles/smoke_main.dds",
			Size = 60,
			Transparency = 0.8,
			Lifetime = NumberRange.new(7, 11),
		},

		-- Tipe 1 & bagian dalam pulau berkabut: Lighting.Atmosphere, berlaku untuk seluruh pandangan pemain.
		Sea = { Density = 0.45, Haze = 2.2 },
		InsideIsland = { Density = 0.5, Haze = 2.4 },
		AirBlendSeconds = 2.5, -- transisi dari bening ke penuh
	},
}
