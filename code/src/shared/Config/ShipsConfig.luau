--!strict
-- Statistik & kontrol kapal (vault Design/Ship_and_Fortress bagian 3, Content_Lists/Ship_Components_and_Tools).
-- Satuan: jarak studs, kecepatan studs/detik, sudut radian. Angka sementara *(AI)* sampai balancing.

export type ShipStats = {
	MaxSpeed: number, -- kecepatan layar penuh
	Acceleration: number, -- studs/dtk² saat menambah layar
	Deceleration: number, -- studs/dtk² saat mengurangi layar
	TurnSpeed: number, -- rad/dtk saat diam/lambat
	MinTurnMultiplier: number, -- pengali belok saat kecepatan penuh (Dynamic Turning)
	TurnAcceleration: number, -- rad/dtk² (kemudi tidak langsung patah)
	MaxHealth: number,
	Draft: number, -- kedalaman lambung di bawah permukaan; dasar lebih dangkal = kandas
}

return {
	DefaultShipId = "StarterShip",

	-- Tingkat layar (tanpa mundur): 1 = Stop, 2 = Half, 3 = Full. Nilai = fraksi MaxSpeed.
	SailLevels = { 0, 0.5, 1 },
	SailNames = { "Anchored", "Half Sail", "Full Sail" },

	Stats = {
		StarterShip = {
			MaxSpeed = 30,
			Acceleration = 4,
			Deceleration = 6,
			TurnSpeed = 0.45,
			MinTurnMultiplier = 0.45,
			TurnAcceleration = 0.6,
			MaxHealth = 900, -- Starter Hull 6 x 150
			Draft = 4,
		},
	} :: { [string]: ShipStats },

	-- Grounding (gaya Sea of Thieves): masuk air dangkal -> melambat cepat lalu kandas.
	Grounding = {
		ProbeAheadTime = 0.3, -- jarak cek di depan haluan = kecepatan x waktu ini (minimal MinProbeDistance)
		MinProbeDistance = 6,
		Deceleration = 25, -- studs/dtk² saat menabrak dangkal
		DamagePerSecond = 15, -- damage hull saat layar tetap dibuka padahal kandas
	},

	-- "Push Ship": dorongan terukur menjauhi daratan (mundur dari arah datang), bukan fisika badan karakter.
	Push = {
		Speed = 8,
		Duration = 1.6,
		Cooldown = 2,
	},

	-- Fisika penahan: kapal mengapung di SeaLevel dan selalu tegak; gerak datar lewat LinearVelocity.
	Physics = {
		FloatOffset = 1.5, -- titik pusat Hull di atas permukaan laut
		FloatResponsiveness = 12,
		UprightResponsiveness = 25,
		MaxForce = 1e8,
	},

	-- Kamera Drone View juru mudi.
	Camera = {
		Height = 55,
		Distance = 70,
		LookAhead = 25,
		Smoothness = 6, -- makin besar makin cepat mengikuti
	},
}
