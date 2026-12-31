--!strict
-- Statistik & kontrol kapal (vault Design/Ship_and_Fortress bagian 3, Content_Lists/Ship_Components_and_Tools).
-- Satuan: jarak studs, kecepatan studs/detik, sudut radian. Angka sementara *(AI)* sampai balancing.

local PlayerShip = require(script.Parent.Balancing.PlayerShip)

export type ShipStats = {
	MaxSpeed: number, -- kecepatan layar penuh
	Acceleration: number, -- studs/dtk² saat menambah layar
	Deceleration: number, -- studs/dtk² saat mengurangi layar
	TurnSpeed: number, -- rad/dtk saat diam/lambat
	MinTurnMultiplier: number, -- pengali belok saat kecepatan penuh (Dynamic Turning)
	TurnAcceleration: number, -- rad/dtk² (kemudi tidak langsung patah)
	MaxHealth: number,
	StorageSlots: number, -- jumlah slot stok kru (mengikuti Hull); isi per slot di ResourcesConfig BarrelStack
	SideSail: boolean, -- tiangnya punya side sail (ditentukan Hull)
	DockShift: Vector3, -- geseran dari titik sandar dermaga supaya kapal yang lebih lebar tidak menembusnya
	Draft: number, -- kedalaman lambung di bawah permukaan; dasar lebih dangkal = kandas
	SectionHealth: number, -- HP tiap bagian hull
	Sections: { HullSection },
	CannonId: string, -- model di ServerStorage.Assets.ShipComponents
	Cannons: { CFrame }, -- letak meriam (lantai) relatif Part "Hull"; LookVector = arah laras
}

-- Letak relatif Part "Hull". Haluan = -Z, kiri (port) = -X.
export type HullSection = {
	Center: Vector3, -- pusat bagian di sisi lambung; tembakan merusak bagian yang pusatnya paling dekat
	Hole: Vector3, -- tempat lubang terlihat & ditambal di atas dek
}

-- Angka kapal + stat layarnya.
local function withSail(ship: any, sailId: string, sideSail: boolean): (number, number)
	local sail = (PlayerShip.Sails :: any)[sailId]
	local factor = if sideSail then 1 + PlayerShip.SideSailBonus else 1
	return ship.MaxSpeed + sail.MaxSpeed * factor, ship.Acceleration + sail.Acceleration * factor
end

local starterSpeed, starterAcceleration = withSail(PlayerShip.StarterShip, "StarterSail", false)
local wavebreakerSpeed, wavebreakerAcceleration = withSail(PlayerShip.Wavebreaker, "StarterSail", true)

return {
	DefaultShipId = "StarterShip",

	-- Hanya 2 mode gerak: Anchored (TargetSpeed == 0) dan Sailing (TargetSpeed > 0).
	ModeNames = {
		Anchored = "Anchored",
		Sailing = "Sailing",
	},

	HelmPromptDistance = 5, -- studs
	JumpRestoreDelay = 0.15, -- dtk; lompat aktif lagi setelah lepas kemudi, supaya Space-nya tidak ikut melompat

	-- Kontrol kecepatan via W / S: tekan = ±Step dan tetap bertahan saat dilepas; tahan = auto-repeat.
	Throttle = {
		Step = 2, -- perubahan kecepatan per tekan W/S (kn)
		RepeatDelay = 0.22, -- jeda sebelum auto-repeat saat tombol ditahan (dtk)
		RepeatInterval = 0.08, -- selang tiap ±Step saat tombol terus ditahan (dtk)
	},

	Stats = {
		StarterShip = {
			MaxSpeed = starterSpeed,
			Acceleration = starterAcceleration,
			Deceleration = PlayerShip.StarterShip.Deceleration,
			TurnSpeed = PlayerShip.StarterShip.TurnSpeed,
			MinTurnMultiplier = PlayerShip.StarterShip.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.StarterShip.TurnAcceleration,
			MaxHealth = PlayerShip.StarterShip.MaxHealth,
			StorageSlots = PlayerShip.StarterShip.StorageSlots,
			SideSail = false,
			DockShift = Vector3.zero,
			Draft = 4,
			SectionHealth = PlayerShip.StarterShip.SectionHealth,
			Sections = {
				{ Center = Vector3.new(-5.3, 0, -11), Hole = Vector3.new(-2.6, 3.5, -14) },
				{ Center = Vector3.new(-5.95, 0, 0), Hole = Vector3.new(-4, 3.5, 0) },
				{ Center = Vector3.new(-5.3, 0, 11), Hole = Vector3.new(-3.4, 3.5, 11) },
				{ Center = Vector3.new(5.3, 0, -11), Hole = Vector3.new(2.6, 3.5, -14) },
				{ Center = Vector3.new(5.95, 0, 0), Hole = Vector3.new(4, 3.5, 0) },
				{ Center = Vector3.new(5.3, 0, 11), Hole = Vector3.new(3.4, 3.5, 11) },
			},
			CannonId = "StarterCannon",
			-- Satu per sisi, sejajar, tepat di bukaan pagar (assets/generators/ShipCannon.luau).
			Cannons = {
				CFrame.new(-3.5, 3.5, 5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(3.5, 3.5, 5) * CFrame.Angles(0, math.rad(-90), 0),
			},
		},
		-- Kapal kedua: kabin di buritan, kemudi di atapnya (assets/generators/Wavebreaker.luau).
		Wavebreaker = {
			MaxSpeed = wavebreakerSpeed,
			Acceleration = wavebreakerAcceleration,
			Deceleration = PlayerShip.Wavebreaker.Deceleration,
			TurnSpeed = PlayerShip.Wavebreaker.TurnSpeed,
			MinTurnMultiplier = PlayerShip.Wavebreaker.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.Wavebreaker.TurnAcceleration,
			MaxHealth = PlayerShip.Wavebreaker.MaxHealth,
			StorageSlots = PlayerShip.Wavebreaker.StorageSlots,
			SideSail = true,
			DockShift = Vector3.new(6, 0, -6),
			Draft = 5,
			SectionHealth = PlayerShip.Wavebreaker.SectionHealth,
			-- Dua bagian belakang ditambal dari dalam kabin.
			Sections = {
				{ Center = Vector3.new(-8.1, 0, -17), Hole = Vector3.new(-3, 3.6, -19) },
				{ Center = Vector3.new(-10.4, 0, -7), Hole = Vector3.new(-3.4, 3.6, -8.3) },
				{ Center = Vector3.new(-10.3, 0, 4), Hole = Vector3.new(-3.2, 3.6, 3.5) },
				{ Center = Vector3.new(-9.5, 0, 14), Hole = Vector3.new(-5.5, 3.6, 12.5) },
				{ Center = Vector3.new(8.1, 0, -17), Hole = Vector3.new(3, 3.6, -19) },
				{ Center = Vector3.new(10.4, 0, -7), Hole = Vector3.new(3.4, 3.6, -8.3) },
				{ Center = Vector3.new(10.3, 0, 4), Hole = Vector3.new(6, 3.6, 3.5) },
				{ Center = Vector3.new(9.5, 0, 14), Hole = Vector3.new(4.2, 3.6, 12.5) },
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-6.56, 3.6, -12.6) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(6.56, 3.6, -12.6) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-7.93, 3.6, -4) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(7.93, 3.6, -4) * CFrame.Angles(0, math.rad(-90), 0),
			},
		},
	} :: { [string]: ShipStats },

	-- Grounding: kapal HANYA kandas saat ujung haluan benar-benar menyentuh daratan (Part "Ground").
	-- Mendekat ke pulau, berhenti (Anchored) di tepi pantai, lalu turun ke pulau tetap aman.
	Grounding = {
		ContactDistance = 2, -- jarak cek di depan ujung haluan (studs); kecil = kapal bisa merapat ke pantai
		ProbeAheadTime = 0.06, -- + kecepatan x waktu ini agar kapal cepat tidak menembus daratan dalam 1 frame
		BeachDepth = 1.5, -- dasar laut di depan haluan lebih dangkal dari ini = kapal menyentuh pantai (studs)
		ShoalGrounds = false, -- true = beting dangkal (Part "Shoal") ikut membuat kandas
		Deceleration = 80, -- studs/dtk² saat haluan menabrak daratan (berhenti cepat, terasa "nabrak")
		GroundedTurnMultiplier = 0.6, -- kemudi tetap bisa dibelokkan saat kandas agar bisa lepas sendiri
		DamagePerSecond = PlayerShip.GroundedDamagePerSecond,
		DamageInterval = 0.5, -- dtk; damage kandas dikumpulkan dulu supaya HP tidak dikirim ke klien tiap frame
	},

	-- "Push Ship": dorongan terukur menjauhi daratan (mundur dari arah datang), bukan fisika badan karakter.
	Push = {
		Speed = 8,
		Duration = 1.6,
		HoldDuration = 1, -- lama menahan tombol (dtk)
		ActivationDistance = 8, -- lebih jauh dari yang lain: ditekan dari pasir di samping lambung (studs)
		Cooldown = 2,
	},

	-- Tangga tali: satu tombol, langsung berdiri di dek (World/ShipLadders).
	Boarding = {
		PromptDistance = 8, -- studs dari tangga setinggi permukaan laut; dek > 8 stud, jadi tombolnya tidak muncul di sana
		DeckInset = 3.4, -- jarak mendarat ke dalam dari tangga (studs)
		ProbeHeight = 10, -- tinggi (lokal Hull) mulai mencari lantai dek; harus di bawah layar & atap kabin
		DropHeight = 0.1, -- jeda kecil di atas dek supaya kaki tidak terjepit
	},

	-- Tabrakan fisik antar semua jenis kapal (pemain, sekutu, musuh): poligon lambung 6-sisi di bidang XZ.
	-- Keparahan damage & lubang tergantung kecepatan relatif saat benturan (closingSpeed).
	Collision = {
		HitboxScaleX = 0.92, -- fraksi lebar Hull agar kontak tepat di dinding papan kayu
		HitboxScaleZ = 0.94, -- fraksi panjang Hull (haluan lancip di ujung depan)
		BowTaperZ = 0.52, -- awal penyempitan haluan (fraksi HalfZ ke depan)
		SternTaperX = 0.78, -- lebar buritan (fraksi HalfX)
		SternTaperZ = 0.82, -- awal penyempitan buritan (fraksi HalfZ ke belakang)
		SeparationGain = 5.5, -- dorongan pemisah per stud tembus agar kapal tidak pernah saling menembus
		MaxSeparationSpeed = 36, -- batas kecepatan pemisah (studs/dtk) supaya kapal tidak terpental
		Restitution = 0.35, -- koefisien pantul (0 = berhenti menempel, 1 = memantul penuh)
		MinBounceSpeed = 6, -- pantulan minimal saat dua kapal baru bersentuhan (studs/dtk)
		MaxBounceSpeed = 34, -- batas kecepatan pantul hasil tabrakan (studs/dtk)
		BumpDecay = 4.2, -- laju peluruhan kecepatan pantulan (1/dtk)
		SpeedLossFactor = 0.65, -- fraksi kecepatan maju yang hilang saat menghantam lurus
		TorqueFactor = 0.012, -- putaran yaw akibat tabrakan tidak di tengah lambung (rad/dtk per kecepatan)
		MaxYawKick = 0.45, -- batas sentakan putaran yaw (rad/dtk)
		-- Damage & lubang berbasis kecepatan relatif benturan (studs/dtk).
		MinImpactSpeed = PlayerShip.Collision.MinImpactSpeed,
		MaxImpactSpeed = PlayerShip.Collision.MaxImpactSpeed,
		DamagePerSpeed = PlayerShip.Collision.DamagePerSpeed,
		SpeedExponent = PlayerShip.Collision.SpeedExponent,
		BroadsideMultiplier = PlayerShip.Collision.BroadsideMultiplier,
		BowMultiplier = PlayerShip.Collision.BowMultiplier,
		MassDamageRatioMin = PlayerShip.Collision.MassDamageRatioMin,
		MassDamageRatioMax = PlayerShip.Collision.MassDamageRatioMax,
		PairCooldown = PlayerShip.Collision.PairCooldown,
		-- Umpan balik klien (CombatFeedbackController).
		EffectDistance = 260, -- jarak terlihat serpihan & getar kamera (studs)
		CameraShakeMax = 1.4, -- getar kamera maksimal di kapal yang bertabrakan (studs)
		CameraShakeDuration = 0.35, -- dtk
	},

	-- Fisika penahan: kapal mengapung di SeaLevel dan selalu tegak; gerak datar lewat LinearVelocity.
	Physics = {
		FloatOffset = 1.8, -- titik pusat Hull di atas permukaan ombak rata-rata
		FloatResponsiveness = 12,
		UprightResponsiveness = 25,
		MaxForce = 1e8,
	},

	-- Batas "sedang di atas kapal" di luar ukuran modelnya (studs).
	-- MinHeight = tinggi lokal Hull; di bawahnya berarti berenang di samping kapal.
	Aboard = { SideMargin = 2, MinHeight = 2, Above = 6 },

	-- Menjaga momentum pemain saat melompat di atas kapal yang sedang bergerak/berbelok.
	DeckCarry = {
		AirControlAcceleration = 120, -- studs/dtk² (kendali udara di atas dek, setara Humanoid bawaan)
		MaxForce = 12000, -- cukup mengalahkan hambatan udara Humanoid tanpa menggoyangkan kapal
		EdgeMargin = 3.5, -- margin luar footprint kapal sebelum momentum dilepas saat lompat ke laut/pulau
		MinLocalY = 1.5, -- di bawah tinggi lokal ini dianggap sudah jatuh ke air
		MaxLocalY = 36, -- batas atas di atas dek
		-- Berdiri diam di kapal yang melaju: posisi di dek dipertahankan (tanpa ini pemain selip pelan sampai tercebur).
		HoldGain = 6, -- kecepatan koreksi per stud selip
		HoldMaxError = 2.5, -- selip lebih jauh dari ini = terdorong sesuatu; pijakan baru dicatat
		HoldMaxSpeed = 5, -- bergerak lebih cepat dari ini terhadap dek (terpental, serangan) = tidak ditahan
		MaxRelativeSpeed = 24, -- batas kecepatan relatif awal saat lepas landas (cegah lonjakan fisika)
	},

	-- Kamera Drone View juru mudi (bisa diputar keliling kapal sambil menjaga jarak zoom) & transisi keluar.
	Camera = {
		Height = 55,
		Distance = 70,
		LookAhead = 25,
		Smoothness = 12, -- kecepatan mengikuti posisi kapal
		EnterDuration = 0.4, -- durasi transisi mulus naik ke Drone View saat mengambil kemudi
		ExitDuration = 0.4, -- durasi transisi mulus kembali ke kamera pemain saat lepas kemudi
		ExitDistance = 12, -- jarak kamera ketiga saat selesai keluar kemudi
		ExitHeight = 4, -- tinggi relatif kamera di atas karakter saat keluar kemudi
		MinPitchDegrees = 18, -- sudut terendah agar tidak menembus air
		MaxPitchDegrees = 72, -- sudut tertinggi (top-down)
		OrbitSensitivity = 0.005, -- rad/piksel saat seret klik kanan mouse
		TouchOrbitSensitivity = 0.006, -- rad/piksel saat seret layar sentuh
		GamepadOrbitSpeed = 2.2, -- rad/dtk untuk stik kanan gamepad
		GamepadDeadzone = 0.15,
	},
}
