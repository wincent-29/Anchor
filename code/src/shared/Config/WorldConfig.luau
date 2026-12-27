--!strict
-- Dunia Main Game: laut, Fortress pusat, dermaga, grid hex pointy-top berlapis & kabut (Beacon: BeaconConfig)
-- (vault Design/Map_and_Exploration, Ship_and_Fortress bagian 5).
-- Pulau masih GREYBOX (prefab = ukuran + warna) sampai aset final ada. Angka awal *(AI)*.

local Plan = require(script.Parent.Plans.FortressPlan)

return {
	SeaLevel = 0, -- tinggi permukaan air (Y)
	OceanMargin = 600, -- dasar laut tambahan di luar sel terluar (studs)

	Fortress = {
		Size = Vector3.new(200, 14, 200), -- pulau Fort (puncak = SeaLevel + GroundHeight); isinya di FortressLayoutConfig
		DockOffset = Plan.Places.Dock.Position, -- kapal bersandar di samping dermaga, haluan menghadap laut (-Z)
		BeaconOffset = Plan.Places.Beacon.Position, -- kaki Beacon relatif permukaan Fort (halaman, kiri tangga besar)
		SpawnOffset = Plan.Places.Spawn.Position, -- di balik gerbang utama, menghadap tangga besar
	},

	-- Daratan & beting (Part tak terlihat: batas aman kapal musuh) di sekeliling pulau greybox.
	GroundHeight = 4, -- puncak daratan di atas SeaLevel
	ShoalWidth = 18,
	ShoalThickness = 2,
	ShoalDepth = 3, -- kedalaman beting di bawah SeaLevel (lebih dangkal dari Draft kapal)

	-- ===== Dasar laut & kaki pulau (Server/World/Seabed) =====
	-- Contoh pulau untuk panel DEV, jauh di bawah dasar laut (ShowcaseService).
	Showcase = {
		Origin = Vector3.new(-300, -320, 480), -- pulau pertama; berikutnya berjajar ke +X. Batas jatuh dunia = Y -500
		Gap = 20, -- sela antar laut contoh (studs)
		SeaSize = 640, -- lebar laut terkecil; pulau besar memakai lebarnya sendiri + SeaMargin di tiap sisi
		SeaMargin = 130,
		SeaColor = Color3.fromRGB(64, 140, 170),
		PoleSize = Vector3.new(0.6, 6, 0.6),
		PoleColors = {
			Tool = Color3.fromRGB(80, 170, 255),
			Mark = Color3.fromRGB(230, 60, 60),
			Guard = Color3.fromRGB(110, 230, 110), -- NPC yang bisa diajak
			FogSpawn = Color3.fromRGB(240, 240, 240), -- tempat musuh misi keluar dari kabut
		} :: { [string]: Color3 },
		-- Kapal diam di contoh pulau, hanya untuk menilai jarak & skala. Letak = Hull relatif tengah pulau, Y dari SeaLevel.
		Ships = {
			T3_PinewatchFort = {
				{ Id = "SkeletonManOWar", Position = Vector3.new(-430, 1.8, 10), Yaw = 0 }, -- sasaran West Battery
				{ Id = "SkeletonManOWar", Position = Vector3.new(432, 1.8, 24), Yaw = 180 }, -- sasaran East Battery
				{ Id = "SkeletonManOWar", Position = Vector3.new(-30, 1.8, 392), Yaw = 90 }, -- sasaran South Battery
				{ Id = "SkeletonManOWar", Position = Vector3.new(-4, 5, -346), Yaw = 176, Pitch = 5 }, -- kandas di Wreck Beach
			},
		} :: { [string]: { { Id: string, Position: Vector3, Yaw: number, Pitch: number? } } },
		EnemyPoleColor = Color3.fromRGB(255, 140, 40), -- titik Enemy kosong di pulau yang susunan musuhnya belum diputuskan
	},

	Seabed = {
		Depth = 40, -- kedalaman lantai laut di bawah SeaLevel; kaki pulau (mesh) dibuat untuk angka ini
		Thickness = 4,
		TileSize = 2000, -- lebar maksimal satu Part lantai (batas Roblox 2048)
		-- Butiran pasir. Tint x warna rata-rata tekstur = Color di bawah; ubah keduanya bersama.
		Texture = {
			Id = "rbxassetid://87541085824770",
			Size = 48,
			Transparency = 0.2,
			Tint = Color3.fromRGB(25, 130, 200),
		},
		Color = Color3.fromRGB(22, 104, 132), -- = warna air, supaya tepi area jernih tidak terlihat (DEEP di source/island_foot.py)
		Foot = {
			MeshWidth = 100, -- lebar pulau pada mesh IslandFoot
			FortressWidth = 172, -- lebih kecil dari Fortress: air di samping dermaga cukup dalam untuk kapal, dan batunya tidak menembus pelat pasir
			GreyboxTop = 5, -- puncak balok pengganti di bawah SeaLevel bila mesh belum dipasang
		},
	},

	-- ===== Pesisir di klien (Client/Controllers/ShoreController) =====
	Shore = {
		-- Air di sekitar pemain menjadi jernih saat dekat pantai, sehingga dasar dangkal terlihat dari atas.
		WaterTransparency = 0.5, -- 0 = solid, makin besar makin jernih
		ClearDistance = 110, -- jernih penuh sampai sejauh ini dari tepi daratan (studs)
		SolidDistance = 220, -- kembali solid mulai jarak ini
		-- Buih yang mengikuti garis air di pantai.
		Foam = {
			Points = 120, -- titik keliling pulau
			PointsPerFrame = 6, -- titik yang dipindai tiap frame saat mendekati pulau baru
			ScanInside = 3, -- pemindaian lereng mulai sejauh ini di dalam tepi daratan (studs)
			ScanOutside = 27,
			ScanStep = 1.5,
			ShowDistance = 260,
			MaxFog = 0.2, -- buih baru tampil saat kubah kabut pulau tinggal setipis ini (0..1)
			Width = 2.4,
			WidthJitter = 0.35, -- beda lebar antar titik
			Lift = 0.15, -- di atas permukaan air
			Color = Color3.fromRGB(240, 250, 250),
			Transparency = 0.4,
		},
	},

	-- ===== Map Generator hex (Tahap 2) =====
	Map = {
		-- ===== UKURAN GRID (ubah angka ini saja) =====
		-- HexRadius = jari-jari 1 sel hex (pusat -> sudut), studs. Generator, batas kabut kapal, dinding kabut,
		-- dan ukuran laut renang semuanya membaca angka ini.
		--   Lebar sel sisi-ke-sisi = sqrt(3) x R (960 -> ~1663 stud); ujung-ke-ujung = 2 x R (1920 stud).
		--   Lebar peta ~ 2 x ((Layer - 1) x sqrt(3) x R + R): 3 layer ~8570 stud, 4 layer ~11900 stud (R = 960).
		--   Pulau terbesar (+ beting + IslandMargin) harus muat di sel; generator memberi warning bila tidak.
		HexRadius = 960,
		FirstIslandLayer = 2, -- layer terdalam yang berisi pulau; acuan bonus "makin dalam makin bagus"
		DebugSeed = nil :: number?, -- isi angka untuk mengulang peta tertentu (Studio)
		NeighborPenalty = 1.6, -- makin besar, pulau makin menyebar (bobot = 1 / (1 + tetanggaPulau * penalti))
		InnerNeighborWeight = 0.5, -- tetangga pulau di layer dalam dihitung setengah
		IslandMargin = 30, -- jarak aman tepi beting ke tepi sel saat digeser acak (studs)
		MaxJitterRatio = 0.25, -- geser acak pusat pulau maks. (fraksi HexRadius), tetap dibatasi ukuran sel

		-- Peluang tipe pulau dalam persen, sama di semua layer (keputusan user 2026-12-22). Tidak berlaku untuk
		-- Final Island dan pulau Chained Island, yang tipenya sudah tetap.
		TypeWeights = { Type1 = 50, Type2 = 30, Type3 = 20 },

		-- Chained Island: satu cerita per peta. Semua pulaunya muncul bersama, urut dari layer dalam ke luar, dan tidak
		-- pernah muncul di luar ceritanya. Cerita baru = 1 entri di sini + titik spawn tiap Id di IslandLayoutsConfig.
		Chain = {
			Enabled = true,
			Stories = {
				{
					Id = "BrokenCompass",
					Islands = {
						{
							Id = "C1_NeedleRock",
							Type = "Type1",
							Size = Vector3.new(80, 12, 70),
							Color = Color3.fromRGB(150, 160, 175),
						},
						{
							Id = "C1_StarObservatory",
							Type = "Type3",
							Size = Vector3.new(135, 16, 150),
							Color = Color3.fromRGB(125, 135, 155),
						},
						{
							Id = "C1_LastBearing",
							Type = "Type2",
							Size = Vector3.new(95, 14, 115),
							Color = Color3.fromRGB(205, 195, 165),
						},
					},
				},
				{
					Id = "LostConvoy",
					Islands = {
						{
							Id = "C2_WreckShoals",
							Type = "Type1",
							Size = Vector3.new(60, 10, 80),
							Color = Color3.fromRGB(215, 205, 170),
						},
						{
							Id = "C2_SalvageCamp",
							Type = "Type2",
							Size = Vector3.new(120, 14, 100),
							Color = Color3.fromRGB(165, 125, 90),
						},
						{
							Id = "C2_BlackmastHold",
							Type = "Type3",
							Size = Vector3.new(150, 16, 130),
							Color = Color3.fromRGB(95, 90, 90),
						},
					},
				},
				{
					Id = "RivalCaptain",
					Islands = {
						{
							Id = "C3_TradersRest",
							Type = "Type2",
							Size = Vector3.new(110, 14, 95),
							Color = Color3.fromRGB(150, 190, 115),
						},
						{
							Id = "C3_DecoyIsle",
							Type = "Type1",
							Size = Vector3.new(70, 12, 60),
							Color = Color3.fromRGB(105, 130, 95),
						},
						{
							Id = "C3_CrimsonBay",
							Type = "Type3",
							Size = Vector3.new(160, 18, 140),
							Color = Color3.fromRGB(165, 95, 75),
						},
					},
				},
			},
		},

		-- Pool prefab GREYBOX per tipe (Smart Prefab Placement). Id = kontrak nama prefab final
		-- di ServerStorage.Assets.Islands.<Id> nanti (Design Backlog GM-05).
		Prefabs = {
			Type1 = {
				{ Id = "T1_MossyHollow", Size = Vector3.new(150, 12, 140), Color = Color3.fromRGB(196, 180, 144) },
				{ Id = "T1_OldCampsite", Size = Vector3.new(165, 12, 135), Color = Color3.fromRGB(196, 180, 144) },
				{ Id = "T1_VerdantGorge", Size = Vector3.new(160, 12, 150), Color = Color3.fromRGB(212, 200, 178) },
				{ Id = "T1_MistyPines", Size = Vector3.new(160, 12, 150), Color = Color3.fromRGB(206, 192, 158) },
				{ Id = "T1_AmberMeadow", Size = Vector3.new(164, 12, 146), Color = Color3.fromRGB(226, 206, 160) },
				{ Id = "T1_Palms", Size = Vector3.new(150, 12, 130), Color = Color3.fromRGB(206, 196, 130) },
			},
			Type2 = {
				{ Id = "T2_ShipbreakerYard", Size = Vector3.new(370, 12, 318), Color = Color3.fromRGB(196, 180, 144) },
				{ Id = "T2_Outpost", Size = Vector3.new(370, 12, 318), Color = Color3.fromRGB(206, 192, 158) },
				{ Id = "T2_Lighthouse", Size = Vector3.new(370, 12, 318), Color = Color3.fromRGB(226, 206, 160) },
				{ Id = "T2_Harbor", Size = Vector3.new(370, 12, 318), Color = Color3.fromRGB(232, 214, 168) },
				{ Id = "T2_SailorsRest", Size = Vector3.new(370, 12, 318), Color = Color3.fromRGB(196, 180, 144) },
				{ Id = "T2_SmugglersDen", Size = Vector3.new(370, 12, 318), Color = Color3.fromRGB(212, 200, 178) },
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
		-- Pulau percobaan gaya: hanya ada di showcase (panel DEV), tidak pernah diundi ke peta (keputusan user 2026-12-24).
		References = {
			Type3 = {
				{ Id = "T3_CorsairsHollow", Size = Vector3.new(540, 12, 520), Color = Color3.fromRGB(206, 196, 130) },
				-- Pulau sungguhan, masih dinilai user. Pindah ke Prefabs.Type3 setelah script quest-nya jadi: Beacon-nya terkurung sangkar.
				{
					Id = "T3_TimberfallChute",
					Size = Vector3.new(740, 12, 636),
					Color = Color3.fromRGB(214, 186, 150),
				},
				-- Layout polos, menunggu penilaian user.
				{
					Id = "T3_FloodgateValley",
					Size = Vector3.new(740, 12, 636),
					Color = Color3.fromRGB(212, 200, 178),
				},
				{
					Id = "T3_PinewatchFort",
					Size = Vector3.new(740, 12, 636),
					Color = Color3.fromRGB(206, 192, 158),
				},
			},
			-- Versi lama, hanya pembanding (dihapus sesudah user memilih).
			Type2 = {
				{
					Id = "T2_ShipbreakerYard_Old",
					Old = true,
					Size = Vector3.new(370, 12, 318),
					Color = Color3.fromRGB(196, 180, 144),
				},
				{
					Id = "T2_Lighthouse_Old",
					Old = true,
					Size = Vector3.new(370, 12, 318),
					Color = Color3.fromRGB(226, 206, 160),
				},
			},
		},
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
			ClearedScale = 1.35, -- kubah terdorong keluar sampai sebesar ini setelah Beacon menyala (lamanya: BeaconConfig.Wave)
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
		-- Kamera di bawah permukaan air: dasar laut memudar di kejauhan.
		Underwater = { Color = Color3.fromRGB(12, 92, 128), Start = 10, End = 260, CurtainDistance = 700 },
		AirBlendSeconds = 2.5, -- transisi dari bening ke penuh
	},
}
