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

	SparkEmission = 0.35, -- nyala percikan logam (0 = ikut cahaya sekitar, 1 = menyala penuh)
	Glow = {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		Scale = 0.5,
		Transparency = 0.8,
		LightEmission = 0.3,
	},
}
