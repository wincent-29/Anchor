--!strict
-- Konfigurasi ombak Gerstner & tampilan lautan (Place 1 & 2).
-- Dipakai bersama oleh Shared/Ocean/WaveMath (Server Authority) dan Shared/Ocean/OceanRenderer (klien).
-- Semua angka awal *(AI)* agar mudah di-tune (termasuk untuk Random Event Badai lewat Attribute WaveIntensity).

export type WaveComponent = {
	Direction: Vector2,
	Wavelength: number, -- jarak antar puncak ombak (studs)
	Amplitude: number, -- setengah tinggi ombak (studs)
	Steepness: number, -- ketajaman puncak Gerstner (0..1)
	Speed: number, -- kecepatan rambat ombak (studs/detik)
}

return {
	DefaultIntensity = 1.0, -- pengali tinggi ombak (Workspace Attribute "WaveIntensity" bisa mengubah ini saat Badai)
	LobbyIntensity = 0.15, -- ombak tenang di Lobby (puncak +-0.45 stud) agar dermaga & quay tidak terendam
	MaxIntensity = 3.0,

	-- 3 gelombang Gerstner berlapis (alunan besar + gelombang silang + detail riak sedang).
	Waves = {
		{
			Direction = Vector2.new(0.85, 0.52),
			Wavelength = 170,
			Amplitude = 1.65,
			Steepness = 0.34,
			Speed = 16,
		},
		{
			Direction = Vector2.new(-0.35, 0.94),
			Wavelength = 115,
			Amplitude = 0.95,
			Steepness = 0.28,
			Speed = 12,
		},
		{
			Direction = Vector2.new(0.42, -0.91),
			Wavelength = 68,
			Amplitude = 0.45,
			Steepness = 0.22,
			Speed = 9,
		},
	} :: { WaveComponent },

	-- Tampilan laut di klien (kontrak template: ReplicatedStorage.Assets.OceanPatch, kedua place).
	Ocean = {
		-- Warna & kejernihan (ubah di sini untuk ganti suasana laut).
		SurfaceColor = Color3.fromRGB(24, 122, 146), -- pengali warna tekstur air (Main Game)
		LobbySurfaceColor = Color3.fromRGB(12, 84, 108), -- lebih tua karena cahaya Lobby lebih terang
		SurfaceTransparency = 0, -- Main Game wajib solid: air tembus pandang merusak urutan gambar dinding kabut
		LobbySurfaceTransparency = 0.12, -- Lobby jernih (0 = solid, paling ringan di HP; 0.1-0.3 = jernih)
		BehindGlassTransparency = 0.02, -- selama mulut tangga dek bawah terlihat (OceanRenderer.setBehindGlass); jangan 0
		SurfaceReflectance = 0.1, -- pantulan langit
		DeepColor = Color3.fromRGB(5, 52, 86), -- warna laut dalam (hanya dipakai bila permukaan tembus pandang)
		DeepOffset = -24, -- kedalaman bidang laut dalam relatif SeaLevel (di bawah kaki pulau & lambung kapal)
		UnderwaterTint = Color3.fromRGB(155, 224, 240),
		CurrentVelocity = Vector2.new(1.6, 1.1), -- arah & laju aliran riak (studs/detik)

		-- Geometri: harus cocok dengan OceanPatch.glb (code/assets/models/source/ocean_patch.py).
		PatchSize = 288, -- ukuran 1 ubin OceanPatch (studs)
		TextureRepeat = 72, -- tekstur berulang tiap 72 stud = 3 sel; ubin hanya boleh bergeser kelipatan angka ini
		AverageTint = Color3.fromRGB(221, 238, 245), -- warna rata-rata Water_Color.png untuk horizon tanpa pola
		TilesPerSide = 2, -- 2x2 ubin = 576x576 stud ombak 3D aktif di sekitar pemain
		StaticRings = 1, -- cincin ubin datar bertekstur di luar ubin ombak
		HorizonSize = 4096, -- lebar laut sampai horizon (maks 4096: batas Part Roblox 2048 stud x 2)
		FadeStartRatio = 0.62, -- mulai meredam ombak ke 0 mendekati tepi ubin ombak
	},

	-- Renang di permukaan ombak (GameShared/SwimSimulation): karakter dipaksa state Swimming & ditahan
	-- AlignPosition Y ke tinggi ombak Gerstner. Game tidak memakai Terrain Water.
	DryBelow = -100, -- di bawah Y ini bukan laut lagi (tempat showcase pulau): tidak berenang & tanpa kabut air
	Swim = {
		FloatDepth = 1.1, -- pusat HumanoidRootPart di bawah permukaan ombak (kepala & bahu di atas air)
		EnterDepth = 0.4, -- masuk mode renang saat root lebih rendah dari permukaan - angka ini
		StandDepth = 3.4, -- berdiri di dasar yang lebih dangkal dari ini: tidak mulai berenang
		WadeDepth = 2, -- berenang ke tempat lebih dangkal dari ini: berdiri lagi
		StandReach = 5, -- jarak cek pijakan di bawah pusat badan (studs)
		ExitHeight = 2.5, -- keluar mode renang bila root terangkat > angka ini di atas permukaan
		CaptureDepth = 6, -- lebih dalam dari ini = sedang menyelam, tidak ditarik ke permukaan
		DiveSpeed = 16, -- kecepatan naik-turun saat menyelam (studs/detik)
		RiseSpeed = 22, -- batas kecepatan ditarik ke permukaan (studs/detik)
		WaterDrag = 3.5, -- hambatan air saat tidak bergerak; makin besar makin cepat berhenti
		SteerRate = 8, -- secepat apa berbelok & mengejar kecepatan renang; makin besar makin langsung
		DiveThreshold = 0.45, -- MoveDirection.Y < -angka ini = pemain sengaja menyelam
		JumpOutDepth = 1.5, -- lompat keluar air hanya bila dekat permukaan
		JumpOutSpeed = 42, -- kecepatan naik saat lompat keluar air (cukup untuk naik ke tepi pulau)
		ExitGrace = 0.5, -- detik tanpa masuk renang lagi setelah lompat keluar
		FloatResponsiveness = 18,
		FloatMaxForce = 40000,
	},

	-- Air buatan di darat (GameShared/WaterPools, danau Floodgate Valley): datar, pekat, hanya direnangi di permukaan.
	Pool = {
		Depth = 45, -- lebih jauh dari ini di bawah permukaannya = bukan di air itu, melainkan di bawah pulau (studs)
		WadeDepth = 3.2, -- pengganti Swim.WadeDepth: tangga danau curam, jadi berdiri lagi lebih awal (harus < StandDepth)
		WadeAhead = 3, -- pijakan sejauh ini di depan arah jalan ikut diperiksa, supaya kaki tangga terbaca (studs)
		CameraLift = 0.8, -- kamera ditahan setinggi ini di atas permukaan (studs)
		CameraReach = 6, -- berlaku selama yang dilihat kamera tidak lebih dalam dari ini (studs)
	},

	-- Apung 4-titik kapal (Haluan, Buritan, Kiri, Kanan) agar kapal mengangguk halus tanpa bikin pusing di dek.
	Buoyancy = {
		MaxPitchDegrees = 6.5,
		MaxRollDegrees = 5.5,
		PitchScale = 0.85,
		RollScale = 0.85,
		SampleLengthRatio = 0.36, -- jarak sampel haluan/buritan dari pusat Hull (fraksi Hull.Size.Z)
		SampleWidthRatio = 0.36, -- jarak sampel kiri/kanan dari pusat Hull (fraksi Hull.Size.X)
		GroundedDamping = 0.2, -- redaman goyangan saat kapal kandas
	},
}
