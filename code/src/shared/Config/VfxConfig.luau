--!strict
-- Lampu & anggaran efek (vault Architecture/Combat_Feel_Rules bagian 3). Dipakai Client/Vfx/*. Angka awal *(AI)*.

export type LightLevel = { Range: number, Brightness: number, Life: number, MaxDistance: number }

return {
	-- L1 percikan & pukulan kena, L2 jurus & tembakan genggam, L3 meriam & ledakan, L4 bos & jurus pamungkas.
	Levels = {
		[1] = { Range = 6, Brightness = 0.35, Life = 0.1, MaxDistance = 60 },
		[2] = { Range = 13, Brightness = 0.8, Life = 0.25, MaxDistance = 120 },
		[3] = { Range = 22, Brightness = 1.2, Life = 0.45, MaxDistance = 300 },
		[4] = { Range = 45, Brightness = 2.5, Life = 1, MaxDistance = 600 },
	} :: { [number]: LightLevel },

	MaxLights = { Desktop = 8, Touch = 4 },
	TouchParticleScale = 0.5, -- jumlah partikel di layar sentuh
	DayBrightness = 1.2, -- pengali terang lampu saat siang
	Day = { From = 6.5, To = 17.5 }, -- ClockTime yang dihitung siang
	Merge = { Distance = 9, Time = 0.12 }, -- kilat dalam jarak (studs) & waktu (dtk) ini digabung jadi satu lampu
	Attack = 0.03, -- dtk sampai puncak terang
	Pale = 0.4, -- warna lampu lebih pucat dari efeknya (0..1)

	-- Efek pemain lain dibuat lebih tenang supaya musuh tetap terlihat.
	Others = { Transparency = 0.3, LevelDrop = 1 },

	-- Gelombang kejut di tanah (Client/Vfx/Shockwave). Radius datang dari jurusnya; Size & Speed di sini per stud radius.
	-- Tiap lapisan mulai & habis di waktu berbeda (dtk). Partikel mendatar tergambar +-1,6x lebih besar dari Size-nya.
	Shockwave = {
		Color = Color3.fromRGB(255, 240, 216),
		Edge = Color3.fromRGB(255, 188, 120),
		Light = { Level = 2, Height = 1.6, Life = 0.4 },
		Glow = { Size = 0.9, Life = 0.35 },
		-- Dinding cahaya melingkar yang berlari sampai tepi radius lalu merendah.
		Wall = {
			Image = "rbxassetid://139601251161385",
			Segments = 4,
			Bends = 14,
			Time = 0.4,
			From = 0.2,
			Height = 0.38, -- bagian radius
			EndHeight = 0.4,
			Lean = 28, -- derajat condong keluar
			Transparency = 0,
			Emission = 0.35,
		},
		Ring = { Image = "rbxassetid://115981018691361", Size = 1.3, Life = 0.46, Transparency = 0.05 },
		-- Pecahan tanah yang mencuat miring keluar, tidak rata. Inner..Outer = bagian radius.
		Rocks = {
			PerStud = 1.8, -- jumlah per stud radius
			TouchScale = 0.6,
			Skip = 0.15, -- peluang celah
			Inner = 0.55,
			Outer = 0.9,
			Width = { 0.7, 1.5 },
			Height = { 1.4, 3.2 },
			Lean = { 20, 48 }, -- derajat
			Delay = 0.05,
			Travel = 0.12, -- yang di tepi menyusul selama ini
			Rise = 0.09,
			Hold = { 0.5, 0.9 },
			Sink = 0.35,
			FullRadius = 9, -- ukuran di atas berlaku penuh pada radius ini
			Earth = Color3.fromRGB(176, 150, 118),
			EarthBlend = 0.75,
			Darken = 0.2,
		},
		Dust = {
			Image = "rbxassetid://72265815723751",
			PerStud = 1.7,
			Size = 0.36,
			Life = { 0.5, 0.95 },
			Slowest = 0.7, -- bagian kecepatan; 1 = semua sampai di tepi
			Transparency = 0.25,
			Tint = Color3.fromRGB(186, 166, 134),
			Blend = 0.75,
		},
		Pebbles = { Count = 12, Speed = 26, Size = 0.4 },
		Crack = {
			Image = "rbxassetid://132361721487933",
			Color = Color3.fromRGB(150, 150, 160),
			Size = 0.7,
			Life = 2.6,
		},
	},

	SparkEmission = 0.35, -- nyala percikan logam (0 = ikut cahaya sekitar, 1 = menyala penuh)
	Glow = {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Scale = 0.5,
		Transparency = 0.8,
		LightEmission = 0.3,
	},

	-- Kerucut goresan angin di mata senjata tusuk (Client/Vfx/ThrustWind); assets/vfx/source/thrust_wind.py.
	ThrustWind = { Image = "rbxassetid://131852275551581" },

	-- Sabit & goresan tebasan (Client/Vfx/BladeArc); assets/vfx/source/blade_textures.py.
	BladeArc = { Arc = "rbxassetid://87092413500335", Cut = "rbxassetid://120648205748814" },
}
