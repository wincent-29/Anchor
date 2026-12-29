--!strict
-- AI combat berkelompok (vault Design/Entities_and_AI 3.1, Architecture/Dynamic_Algorithms 4.23): dipakai musuh darat,
-- Crew AI, dan guard Fortress. Tiap AI menghitung skor semua state, lalu menjalankan yang tertinggi.
-- Ingin musuh lebih agresif: naikkan Score.Attack. Lebih sering mundur: naikkan Score.Recover.
-- Angka *(AI)*, kecuali Attackers per mode (keputusan user).

export type Side = { Attackers: number, StrikeGap: number, MinSwings: number, MaxSwings: number }

return {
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

	-- Per mode: musuh yang boleh menyerang satu sasaran bersamaan, jeda antar pukulan yang mendarat padanya (dtk), dan
	-- banyaknya ayunan dalam satu giliran.
	Modes = {
		Easy = { Attackers = 1, StrikeGap = 1, MinSwings = 2, MaxSwings = 3 },
		Medium = { Attackers = 2, StrikeGap = 0.8, MinSwings = 2, MaxSwings = 3 },
		Hard = { Attackers = 3, StrikeGap = 0.6, MinSwings = 2, MaxSwings = 3 },
		Extreme = { Attackers = 4, StrikeGap = 0.45, MinSwings = 2, MaxSwings = 3 },
	} :: { [string]: Side },
	-- Tim kita per musuh. Pemain yang baru memukul musuh itu ikut dihitung.
	-- Pukulannya cepat (Cutlass), jadi satu giliran berisi lebih banyak ayunan.
	Team = { Attackers = 2, StrikeGap = 0.3, MinSwings = 3, MaxSwings = 5, PlayerHitSeconds = 3 },

	-- Giliran menyerang.
	Turn = {
		HoldSeconds = 7, -- paling lama satu giliran
		ReachSeconds = 2.5, -- tidak bisa menjangkau sasaran selama ini = giliran lepas
		RestSeconds = 1.5, -- jeda sebelum boleh mengambil giliran lagi
		WaitFullSeconds = 5, -- menunggu selama ini = nilai menunggu penuh
	},

	-- Pukulan dari belakang sasaran: ancang-ancang lebih lama dan lebih jarang, supaya adil.
	Behind = { Dot = -0.3, WindupScale = 1.3, Gap = 2 },

	-- Memilih sasaran: skor tertinggi menang. Jarak dihitung -1 per stud.
	Target = {
		Mate = -12, -- tiap teman yang sudah mengincarnya
		Unattended = 40, -- belum diincar siapa pun
		HitMe = 10, -- memukul AI ini dalam HitMeSeconds terakhir
		HitMeSeconds = 3,
		Alone = 6, -- tidak ada temannya dalam AloneRadius
		AloneRadius = 20,
		Keep = 8, -- sasaran lama
	},

	Circle = {
		MinRadius = 11, -- studs dari sasaran
		MaxRadius = 15,
		SoloRadius = 8, -- tinggal sendirian: hanya mundur selangkah
		TightRatio = 0.7, -- tempat sempit: coba sedekat ini dari jarak itu
		Spacing = 6, -- jarak antar tempat berdiri (studs)
		Slack = 4, -- sasaran bergeser sejauh ini dari jarak itu = pindah tempat
		Sidestep = 0.35, -- rad; pergeseran tiap ganti tempat
		StayMin = 1.6, -- dtk di satu tempat
		StayMax = 3.6,
		SpeedRatio = 0.7,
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

	Cover = {
		ChaseRange = 10, -- sasaran sedekat ini dari teman yang mundur = perlu ditutup
		StandOff = 4, -- berdiri sejauh ini dari pengejar
	},

	-- Yang ditutup tim kita selain sesama AI yang mundur: yang sedang menolong, dan pemain ber-HP rendah.
	Ward = { Radius = 12, PlayerHealthRatio = 0.35 },

	NearRange = 20, -- lebih jauh dari ini dari sasaran: mendekat dulu lewat jalur biasa

	-- Pemeriksaan tempat berdiri: lantai yang sama dan tidak terhalang dinding.
	Footing = {
		LevelHeight = 3.5,
		MinNormalY = 0.6,
		SightHeight = 1, -- tinggi garis pandang dari pusat badan
		Turns = { 0, 30, -30, 60, -60, 95, -95 }, -- derajat; putaran yang dicoba bila tempatnya tidak bisa dipijak
	},

	FacingResponsiveness = 18, -- kecepatan badan berputar menghadap sasaran

	SpeechCooldown = 3, -- dtk antar ucapan taktik satu kelompok; jawabannya tidak dibatasi
	ReplySeconds = 2,
}
