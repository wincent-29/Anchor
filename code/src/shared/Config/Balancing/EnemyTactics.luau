--!strict
-- TAKTIK MUSUH DARAT: berapa yang menyerang sekaligus, seberapa agresif, kapan mundur. HP & damage-nya: Balancing/Enemies.
-- Ingin musuh lebih agresif: naikkan Score.Attack. Lebih sering mundur: naikkan Score.Recover.
-- Dipakai SquadConfig; Crew AI & guard memakai otak yang sama, jadi Score, Pressure, dan seterusnya berlaku untuk mereka juga.

return {
	-- Per mode: musuh yang boleh menyerang satu sasaran bersamaan, dan pengali cooldown pukulan masing-masing.
	-- Penyerang tidak menunggu satu sama lain.
	Modes = {
		Easy = { Attackers = 3, Cooldown = 1.15, Shooters = 2, Lead = 0 },
		Medium = { Attackers = 3, Cooldown = 1.0, Shooters = 3, Lead = 0.3 },
		Hard = { Attackers = 4, Cooldown = 0.9, Shooters = 3, Lead = 0.55 },
		Extreme = { Attackers = 4, Cooldown = 0.8, Shooters = 4, Lead = 0.75 },
	},

	CooldownJitter = 0.3, -- tiap cooldown acak sebesar ini (0.3 = 70%..130%), supaya tidak pernah seirama

	-- Skor tiap state. Tekanan, lama menunggu, dan sudut bernilai 0..1.
	Score = {
		Attack = 55,
		AttackWait = 25, -- x lama menunggu giliran
		AttackFlank = 20, -- x sudut dari penyerang lain (1 = sisi berlawanan): membuat jepitan
		AttackPressure = -50, -- x tekanan
		Circle = 35,
		Recover = 90, -- x tekanan kuadrat
		Cover = 80, -- hanya untuk yang ditugasi menutup teman
		Sticky = 8, -- tambahan untuk state yang sedang berjalan, supaya tidak bolak-balik
	},

	Pressure = {
		PerHit = 0.1, -- tiap kena pukul, ditambah damage / HP maks
		CalmDelay = 1.5, -- dtk tidak kena sebelum mulai turun
		CalmPerSecond = 0.2,
	},

	-- Tempat di garis depan. Penyerang bertahan di sana sampai mundur, mati, atau lama sekali.
	Turn = {
		HoldMin = 14, -- dtk sebelum bertukar dengan yang menunggu
		HoldMax = 26,
		ReachSeconds = 5, -- tidak bisa menjangkau sasaran selama ini = tempatnya lepas
		RestSeconds = 1.5, -- jeda sebelum boleh maju lagi
		WaitFullSeconds = 5, -- menunggu selama ini = nilai menunggu penuh
	},

	-- Pukulan dari belakang sasaran: ancang-ancangnya lebih lama, supaya adil.
	Behind = { Dot = -0.3, WindupScale = 1.15 },

	-- Serangan blindspot: sasaran sedang memukuli satu AI -> penyerang di belakangnya langsung masuk, dan yang dipukuli
	-- mendapat kesempatan mundur.
	Ambush = {
		FocusSeconds = 0.8, -- baru dipukul selama ini = sedang jadi fokus
		Dot = 0.1, -- di luar pandangan sasaran (kosinus terhadap arah hadapnya)
		Range = 16,
		Seconds = 1.6, -- lama kesempatan menyergap
		Cooldown = 2.5, -- antar sergapan ke satu sasaran
		SpeedScale = 1.3,
		CooldownSkip = 0.7, -- dtk cooldown pukulan yang boleh dilewati
		RetreatBonus = 25, -- tambahan skor Recover untuk yang dipukuli
		RetreatSeconds = 1.8,
	},

	Recover = {
		Radius = 20, -- studs dari sasaran
		KeepAway = 14, -- sasaran sedekat ini dari tempat mundurnya = cari tempat lain
		MaxSeconds = 5,
		CooldownSeconds = 8, -- dihitung sejak mulai mundur
		MaxRatio = 0.5, -- bagian kelompok yang boleh mundur bersamaan
		TurnToMate = math.rad(40), -- belokan paling jauh ke belakang temannya
		SpeedRatio = 0.9,
	},

	-- Musuh ranged.
	Shooter = {
		Score = {
			Shoot = 55,
			ShootWait = 25, -- x lama menunggu: yang paling lama mendapat jatah lebih dulu
			Circle = 35, -- berpindah tempat & mengawasi
			Recover = 110, -- x sedekat apa sasarannya (1 = menempel, 0 = di jarak Near)
			RecoverPressure = 45, -- x tekanan
			Sticky = 8,
		},
		WaitMin = 0.8, -- yang menunggu jatah: lebih sering berpindah
		WaitMax = 2.4,
		ShiftRatio = 0.55, -- kecepatan berpindah tempat (x WalkSpeed)
		RetreatRatio = 0.85, -- kecepatan mundur; di bawah 1 supaya bisa dikejar
	},
}
