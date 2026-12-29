--!strict
-- AI combat berkelompok (vault Design/Entities_and_AI 3.1, Architecture/Dynamic_Algorithms 4.23): dipakai musuh darat,
-- Crew AI, dan guard Fortress. Tiap AI menghitung skor semua state, lalu menjalankan yang tertinggi.
-- Ingin musuh lebih agresif: naikkan Score.Attack. Lebih sering mundur: naikkan Score.Recover.
-- Angka *(AI)*. Keputusan user (2026-12-29): langsung mengepung dari 3 arah di semua mode;
-- semua penyerang memukul paralel menurut cooldown masing-masing (tanpa giliran); yang menunggu berkeliaran acak.

-- Shooters = musuh ranged yang aktif menembaki satu sasaran (terpisah dari Attackers). Lead = seberapa jauh tembakannya
-- mendahului gerak sasaran (0 = ke tempatnya sekarang, 1 = tepat mencegat).
export type Side = { Attackers: number, Cooldown: number, Shooters: number, Lead: number }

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

	-- Per mode: musuh yang boleh menyerang satu sasaran bersamaan, dan pengali cooldown pukulan masing-masing.
	-- Penyerang tidak menunggu satu sama lain.
	Modes = {
		Easy = { Attackers = 3, Cooldown = 1.35, Shooters = 2, Lead = 0 },
		Medium = { Attackers = 3, Cooldown = 1.15, Shooters = 3, Lead = 0.3 },
		Hard = { Attackers = 4, Cooldown = 1, Shooters = 3, Lead = 0.55 },
		Extreme = { Attackers = 4, Cooldown = 0.85, Shooters = 4, Lead = 0.75 },
	} :: { [string]: Side },
	-- Tim kita per musuh. Pemain yang baru memukul musuh itu ikut dihitung.
	Team = { Attackers = 2, Cooldown = 1, Shooters = 0, Lead = 0, PlayerHitSeconds = 3 },
	CooldownJitter = 0.3, -- tiap cooldown acak sebesar ini (0.3 = 70%..130%), supaya tidak pernah seirama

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

	-- Mengepung: tiap penyerang mengambil sisi sendiri, berjalan melingkar ke sana dulu, baru masuk.
	Flank = {
		Radius = 8, -- jarak saat memutar ke sisinya (studs)
		Arc = 0.6, -- rad per langkah memutar
		Settled = 0.7, -- rad; sudah sedekat ini dari sisinya = masuk
		ReachRatio = 0.75, -- memukul dari bagian ini dari jangkauannya
		-- Sesudah memukul: geser acak selama cooldown (sudut & jarak, x jangkauan), lalu masuk lagi.
		Shift = math.rad(25),
		MinDepth = 0.65,
		MaxDepth = 1.4,
		ApproachSeconds = 0.5, -- masuk lagi sekian detik sebelum cooldown habis
		StrafeRatio = 0.5, -- kecepatan bergeser
	},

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

	-- Yang menunggu: tiap AI punya jarak, kecepatan, dan arah sendiri yang diacak ulang terus. Koordinasinya hanya dua:
	-- cenderung mengisi sisi yang kosong, dan tidak berjalan ke tempat temannya.
	Circle = {
		MinRadius = 8.5, -- studs dari sasaran
		MaxRadius = 16.5,
		SoloRadius = 8, -- tinggal sendirian: hanya mundur selangkah
		MinPace = 0.26, -- bagian dari WalkSpeed
		MaxPace = 0.68,
		RoamMin = 1.1, -- dtk sebelum diacak ulang
		RoamMax = 3.4,
		FillGap = 0.65, -- peluang memilih arah ke sisi yang lebih kosong
		Drift = 3.5, -- studs maju / mundur paling jauh per langkah
		Leads = { 0.5, 0.25 }, -- rad ke depan yang dituju; yang kedua untuk tempat sempit
		TightRatio = 0.7, -- tempat sempit: coba sedekat ini dari jaraknya
		Spacing = 6, -- jarak antar tempat mundur (studs)
		Crowd = 4.5, -- tidak melangkah ke tempat yang sedekat ini dari temannya
		TurnSeconds = 0.8, -- paling cepat berbalik arah lagi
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
		Keep = 8, -- studs; yang sedang menutup didahulukan sejauh ini, supaya tidak bertukar tugas tiap saat
		StandOff = 4, -- berdiri sejauh ini dari pengejar
	},

	-- Yang ditutup tim kita selain sesama AI yang mundur: yang sedang menolong, dan pemain ber-HP rendah.
	Ward = { Radius = 12, PlayerHealthRatio = 0.35 },

	-- Musuh ranged (jarak & senjatanya: EnemyShotsConfig). State-nya dipilih dengan skor seperti yang lain; tempat berdirinya
	-- titik dengan nilai tertinggi di antara beberapa titik di sekeliling sasaran.
	Shooter = {
		Score = {
			Shoot = 55,
			ShootWait = 25, -- x lama menunggu: yang paling lama mendapat jatah lebih dulu
			Circle = 35, -- berpindah tempat & mengawasi
			Recover = 110, -- x sedekat apa sasarannya (1 = menempel, 0 = di jarak Near)
			RecoverPressure = 45, -- x tekanan
			Sticky = 8,
		},
		Angles = { 0, 25, -25, 55, -55, 95, -95 }, -- derajat dari tempatnya sekarang yang dicoba
		Depths = { 0.5, 0.05, 0.95 }, -- letak di antara Min..Max
		Spot = {
			Sight = 60, -- sasaran terlihat
			Mates = -30, -- teman menghalangi garis tembak
			Spread = 22, -- x sudut dari penembak lain
			SpreadAngle = math.rad(70), -- sejauh ini = nilai penuh
			Travel = -0.9, -- per stud berjalan
			TooNear = -5, -- per stud lebih dekat dari Min
			TooFar = -2, -- per stud lebih jauh dari Max
			Stay = 14, -- tetap di tempat selama siap menembak
			Random = 10,
		},
		MinStep = 6, -- habis menembak atau menunggu jatah: wajib pindah sejauh ini (studs)
		RethinkMin = 1.4, -- dtk sebelum mencari tempat lagi
		RethinkMax = 3,
		RetreatRethink = 0.45, -- saat mundur
		WaitMin = 0.8, -- yang menunggu jatah: lebih sering berpindah
		WaitMax = 2.4,
		Crowd = 5, -- jarak antar penembak (studs)
		ShiftRatio = 0.55, -- kecepatan berpindah tempat (x WalkSpeed)
		RetreatRatio = 0.85, -- kecepatan mundur; di bawah 1 supaya bisa dikejar
		CoverRadius = 12, -- sasaran sedekat ini dari penembak = teman melee menutupinya
	},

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
