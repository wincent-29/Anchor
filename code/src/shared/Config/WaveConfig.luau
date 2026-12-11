--!strict
-- Konfigurasi ombak Gerstner & tampilan lautan semi-stylized (Place 2).
-- Dipakai bersama oleh GameShared/WaveMath (Server Authority) dan GameClient/OceanController.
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

	-- Pengaturan Skinned Mesh lautan di klien (kontrak template: ReplicatedStorage.Assets.OceanPatch).
	Ocean = {
		PatchSize = 280, -- ukuran 1 ubin OceanPatch (studs)
		CellSize = 20, -- jarak antar bone (grid 15x15 = 14 sel x 20 stud)
		TilesPerSide = 2, -- 2x2 ubin = 560x560 stud ombak 3D aktif di sekitar kamera/kapal
		FadeStartRatio = 0.68, -- mulai meredam ombak ke 0 mendekati tepi luar agar menyatu mulus dengan horizon
		HorizonSize = 4200, -- bidang laut luar sampai horizon
		HorizonColor = Color3.fromRGB(9, 98, 144),
		HorizonTextureId = "rbxassetid://88191008461045", -- ColorMap dari OceanPatch (SurfaceAppearance.ColorMap tak bisa dibaca runtime)
		HorizonTextureTile = 160, -- skala lebih besar & lembut di horizon agar tidak tampak kotak-kotak dari Drone View
		HorizonTextureTransparency = 0.55,
		SwimWaterOffset = -3.8, -- di bawah palung ombak terdalam agar Terrain Water tidak menembus visual ombak
		UnderwaterTint = Color3.fromRGB(155, 224, 240),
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
