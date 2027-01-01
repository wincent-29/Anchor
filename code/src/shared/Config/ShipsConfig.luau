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
	FloatOffset: number?, -- titik pusat Hull di atas permukaan laut; kosong = Physics.FloatOffset. Makin besar = geladak makin tinggi
	HelmCameraDistance: number?, -- jarak kamera juru mudi (studs); kosong = Camera.Distance & Height. Kapal besar perlu lebih jauh
	Draft: number, -- kedalaman lambung di bawah permukaan; dasar lebih dangkal = kandas
	SectionHealth: number, -- HP tiap bagian hull
	LowerDeck: number?, -- tinggi lantai dek bawah; ada = semua lubang di dinding dek bawah & airnya menyucur ke dalam
	Sections: { HullSection },
	CannonId: string, -- model di ServerStorage.Assets.ShipComponents
	Cannons: { CFrame }, -- letak meriam (lantai) relatif Part "Hull"; LookVector = arah laras
}

-- Letak relatif Part "Hull". Haluan = -Z, kiri (port) = -X.
export type HullSection = {
	Center: Vector3, -- pusat bagian di sisi lambung; tembakan merusak bagian yang pusatnya paling dekat
	Hole: Vector3, -- tempat lubang terlihat & ditambal: di dek, atau di dinding dek bawah (LowerDeck)
	Normal: Vector3?, -- arah dinding dek bawah ke dalam ruangan di titik Hole (hanya kapal ber-LowerDeck)
	Run: number?, -- jarak mendatar dari Hole ke tepi lantai dek bawah, karena dindingnya miring (studs)
}

-- Angka kapal + stat layarnya.
local function withSail(ship: any, sailId: string, sideSail: boolean): (number, number)
	local sail = (PlayerShip.Sails :: any)[sailId]
	local factor = if sideSail then 1 + PlayerShip.SideSailBonus else 1
	return ship.MaxSpeed + sail.MaxSpeed * factor, ship.Acceleration + sail.Acceleration * factor
end

local starterSpeed, starterAcceleration = withSail(PlayerShip.StarterShip, "StarterSail", false)
local wavebreakerSpeed, wavebreakerAcceleration = withSail(PlayerShip.Wavebreaker, "StarterSail", true)
local tradewindSpeed, tradewindAcceleration = withSail(PlayerShip.Tradewind, "StarterSail", true)
local sovereignSpeed, sovereignAcceleration = withSail(PlayerShip.Sovereign, "StarterSail", true)
local ship5Speed, ship5Acceleration = withSail(PlayerShip.Ship5, "StarterSail", true)
local ship6Speed, ship6Acceleration = withSail(PlayerShip.Ship6, "StarterSail", true)
local ship7Speed, ship7Acceleration = withSail(PlayerShip.Ship7, "StarterSail", true)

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
			HelmCameraDistance = 100,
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
		-- Kapal ketiga: dek bawah, geladak buritan naik tanpa kabin (assets/generators/LowerDeckShips.luau).
		Tradewind = {
			MaxSpeed = tradewindSpeed,
			Acceleration = tradewindAcceleration,
			Deceleration = PlayerShip.Tradewind.Deceleration,
			TurnSpeed = PlayerShip.Tradewind.TurnSpeed,
			MinTurnMultiplier = PlayerShip.Tradewind.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.Tradewind.TurnAcceleration,
			MaxHealth = PlayerShip.Tradewind.MaxHealth,
			StorageSlots = PlayerShip.Tradewind.StorageSlots,
			SideSail = true,
			DockShift = Vector3.new(8, 0, -12),
			FloatOffset = 3.3, -- = -SEA di source/lowerdeck_ship_shape.py
			HelmCameraDistance = 125,
			Draft = 6,
			LowerDeck = -6.2,
			SectionHealth = PlayerShip.Tradewind.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-10.15, 0, -20),
					Hole = Vector3.new(-10.167, -4, -13.57),
					Normal = Vector3.new(0.978, 0.07, 0.198),
					Run = 0.16,
				},
				{
					Center = Vector3.new(-12.35, 0, -8),
					Hole = Vector3.new(-10.783, -4, -4.47),
					Normal = Vector3.new(0.999, 0.05, -0.01),
					Run = 0.11,
				},
				{
					Center = Vector3.new(-12.05, 0, 4),
					Hole = Vector3.new(-10.469, -4, 4.62),
					Normal = Vector3.new(0.997, 0.05, -0.059),
					Run = 0.11,
				},
				{
					Center = Vector3.new(-10.9, 0, 17),
					Hole = Vector3.new(-9.557, -4, 13.73),
					Normal = Vector3.new(0.975, 0.08, -0.206),
					Run = 0.18,
				},
				{
					Center = Vector3.new(10.15, 0, -20),
					Hole = Vector3.new(10.167, -4, -13.57),
					Normal = Vector3.new(-0.978, 0.07, 0.198),
					Run = 0.16,
				},
				{
					Center = Vector3.new(12.35, 0, -8),
					Hole = Vector3.new(10.716, -4, -9.02),
					Normal = Vector3.new(-0.997, 0.057, 0.06),
					Run = 0.13,
				},
				{
					Center = Vector3.new(12.05, 0, 4),
					Hole = Vector3.new(10.681, -4, 0.07),
					Normal = Vector3.new(-0.998, 0.049, -0.034),
					Run = 0.11,
				},
				{
					Center = Vector3.new(10.9, 0, 17),
					Hole = Vector3.new(10.147, -4, 9.18),
					Normal = Vector3.new(-0.995, 0.054, -0.082),
					Run = 0.12,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-6.95, 4.2, -20) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(6.95, 4.2, -20) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-8.99, 4.2, -10) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(8.99, 4.2, -10) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-9.04, 4.2, 0) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(9.04, 4.2, 0) * CFrame.Angles(0, math.rad(-90), 0),
			},
		},
		-- Kapal keempat: dek bawah, kabin, & back sail (assets/generators/LowerDeckShips.luau).
		Sovereign = {
			MaxSpeed = sovereignSpeed,
			Acceleration = sovereignAcceleration,
			Deceleration = PlayerShip.Sovereign.Deceleration,
			TurnSpeed = PlayerShip.Sovereign.TurnSpeed,
			MinTurnMultiplier = PlayerShip.Sovereign.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.Sovereign.TurnAcceleration,
			MaxHealth = PlayerShip.Sovereign.MaxHealth,
			StorageSlots = PlayerShip.Sovereign.StorageSlots,
			SideSail = true,
			DockShift = Vector3.new(11, 0, -25),
			FloatOffset = 3.8, -- = -SEA di source/lowerdeck_ship_shape.py
			HelmCameraDistance = 150,
			Draft = 6.5,
			LowerDeck = -6.7,
			SectionHealth = PlayerShip.Sovereign.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-12.05, 0, -26),
					Hole = Vector3.new(-12.118, -4.5, -19.36),
					Normal = Vector3.new(0.952, 0.132, 0.277),
					Run = 0.29,
				},
				{
					Center = Vector3.new(-15.14, 0, -13),
					Hole = Vector3.new(-13.545, -4.5, -9.98),
					Normal = Vector3.new(0.996, 0.082, 0.04),
					Run = 0.18,
				},
				{
					Center = Vector3.new(-15.24, 0, -1),
					Hole = Vector3.new(-13.471, -4.5, -0.61),
					Normal = Vector3.new(0.997, 0.074, -0.032),
					Run = 0.16,
				},
				{
					Center = Vector3.new(-14.55, 0, 11),
					Hole = Vector3.new(-12.955, -4.5, 8.77),
					Normal = Vector3.new(0.994, 0.082, -0.077),
					Run = 0.18,
				},
				{
					Center = Vector3.new(-13.23, 0, 23),
					Hole = Vector3.new(-12.541, -4.5, 13.46),
					Normal = Vector3.new(0.991, 0.091, -0.099),
					Run = 0.2,
				},
				{
					Center = Vector3.new(12.05, 0, -26),
					Hole = Vector3.new(12.118, -4.5, -19.36),
					Normal = Vector3.new(-0.952, 0.132, 0.277),
					Run = 0.29,
				},
				{
					Center = Vector3.new(15.14, 0, -13),
					Hole = Vector3.new(13.129, -4.5, -14.68),
					Normal = Vector3.new(-0.986, 0.091, 0.138),
					Run = 0.2,
				},
				{
					Center = Vector3.new(15.24, 0, -1),
					Hole = Vector3.new(13.575, -4.5, -5.3),
					Normal = Vector3.new(-0.997, 0.076, -0.011),
					Run = 0.17,
				},
				{
					Center = Vector3.new(14.55, 0, 11),
					Hole = Vector3.new(13.267, -4.5, 4.08),
					Normal = Vector3.new(-0.996, 0.076, -0.055),
					Run = 0.17,
				},
				{
					Center = Vector3.new(13.23, 0, 23),
					Hole = Vector3.new(12.541, -4.5, 13.46),
					Normal = Vector3.new(-0.991, 0.091, -0.099),
					Run = 0.2,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-9.55, 5, -24) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(9.55, 5, -24) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-11.76, 5, -12.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(11.76, 5, -12.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-11.84, 5, -1) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(11.84, 5, -1) * CFrame.Angles(0, math.rad(-90), 0),
			},
		},
		-- Kapal kelima (nama menyusul): tiga tiang, geladak depan naik, 8 meriam (assets/generators/LowerDeckShips.luau).
		Ship5 = {
			MaxSpeed = ship5Speed,
			Acceleration = ship5Acceleration,
			Deceleration = PlayerShip.Ship5.Deceleration,
			TurnSpeed = PlayerShip.Ship5.TurnSpeed,
			MinTurnMultiplier = PlayerShip.Ship5.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.Ship5.TurnAcceleration,
			MaxHealth = PlayerShip.Ship5.MaxHealth,
			StorageSlots = PlayerShip.Ship5.StorageSlots,
			SideSail = true,
			DockShift = Vector3.new(13, 0, -34),
			FloatOffset = 4.6, -- = -SEA di source/lowerdeck_ship_shape.py
			HelmCameraDistance = 175,
			Draft = 6.8,
			LowerDeck = -7.5,
			SectionHealth = PlayerShip.Ship5.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-13.1, 0, -36),
					Hole = Vector3.new(-13.803, -5.3, -25.79),
					Normal = Vector3.new(0.958, 0.161, 0.237),
					Run = 0.36,
				},
				{
					Center = Vector3.new(-16.36, 0, -23.5),
					Hole = Vector3.new(-15.337, -5.3, -15.2),
					Normal = Vector3.new(0.992, 0.114, 0.059),
					Run = 0.25,
				},
				{
					Center = Vector3.new(-17.33, 0, -11),
					Hole = Vector3.new(-15.474, -5.3, -9.91),
					Normal = Vector3.new(0.994, 0.106, -0.001),
					Run = 0.24,
				},
				{
					Center = Vector3.new(-17, 0, 2),
					Hole = Vector3.new(-15.247, -5.3, 0.68),
					Normal = Vector3.new(0.994, 0.101, -0.041),
					Run = 0.22,
				},
				{
					Center = Vector3.new(-16.14, 0, 14.5),
					Hole = Vector3.new(-14.58, -5.3, 11.27),
					Normal = Vector3.new(0.99, 0.11, -0.083),
					Run = 0.24,
				},
				{
					Center = Vector3.new(-14.72, 0, 27),
					Hole = Vector3.new(-14.045, -5.3, 16.56),
					Normal = Vector3.new(0.978, 0.122, -0.168),
					Run = 0.27,
				},
				{
					Center = Vector3.new(13.1, 0, -36),
					Hole = Vector3.new(13.803, -5.3, -25.79),
					Normal = Vector3.new(-0.958, 0.161, 0.237),
					Run = 0.36,
				},
				{
					Center = Vector3.new(16.36, 0, -23.5),
					Hole = Vector3.new(14.831, -5.3, -20.5),
					Normal = Vector3.new(-0.984, 0.122, 0.132),
					Run = 0.27,
				},
				{
					Center = Vector3.new(17.33, 0, -11),
					Hole = Vector3.new(15.474, -5.3, -9.91),
					Normal = Vector3.new(-0.994, 0.106, -0.001),
					Run = 0.24,
				},
				{
					Center = Vector3.new(17, 0, 2),
					Hole = Vector3.new(15.247, -5.3, 0.68),
					Normal = Vector3.new(-0.994, 0.101, -0.041),
					Run = 0.22,
				},
				{
					Center = Vector3.new(16.14, 0, 14.5),
					Hole = Vector3.new(14.97, -5.3, 5.97),
					Normal = Vector3.new(-0.993, 0.104, -0.063),
					Run = 0.23,
				},
				{
					Center = Vector3.new(14.72, 0, 27),
					Hole = Vector3.new(14.045, -5.3, 16.56),
					Normal = Vector3.new(-0.978, 0.122, -0.168),
					Run = 0.27,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-12.58, 5.2, -26.02) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(12.58, 5.2, -26.02) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-13.83, 5.2, -13.56) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(13.83, 5.2, -13.56) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-13.68, 5.2, -2.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(13.68, 5.2, -2.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-13.2, 5.2, 7.6) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(13.2, 5.2, 7.6) * CFrame.Angles(0, math.rad(-90), 0),
			},
		},
		-- Kapal keenam (nama menyusul): tiga tiang, buritan dua undakan, 10 meriam.
		Ship6 = {
			MaxSpeed = ship6Speed,
			Acceleration = ship6Acceleration,
			Deceleration = PlayerShip.Ship6.Deceleration,
			TurnSpeed = PlayerShip.Ship6.TurnSpeed,
			MinTurnMultiplier = PlayerShip.Ship6.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.Ship6.TurnAcceleration,
			MaxHealth = PlayerShip.Ship6.MaxHealth,
			StorageSlots = PlayerShip.Ship6.StorageSlots,
			SideSail = true,
			DockShift = Vector3.new(15.5, 0, -37),
			FloatOffset = 5.7, -- = -SEA di source/lowerdeck_ship_shape.py
			HelmCameraDistance = 190,
			Draft = 6.7,
			LowerDeck = -8.2,
			SectionHealth = PlayerShip.Ship6.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-14.58, 0, -40),
					Hole = Vector3.new(-15.622, -6.4, -28.67),
					Normal = Vector3.new(0.943, 0.202, 0.264),
					Run = 0.37,
				},
				{
					Center = Vector3.new(-18.27, 0, -28),
					Hole = Vector3.new(-17.467, -6.4, -18.45),
					Normal = Vector3.new(0.984, 0.153, 0.089),
					Run = 0.28,
				},
				{
					Center = Vector3.new(-19.7, 0, -16),
					Hole = Vector3.new(-17.761, -6.4, -13.34),
					Normal = Vector3.new(0.989, 0.147, 0.024),
					Run = 0.27,
				},
				{
					Center = Vector3.new(-19.66, 0, -4),
					Hole = Vector3.new(-17.664, -6.4, -3.11),
					Normal = Vector3.new(0.99, 0.139, -0.032),
					Run = 0.25,
				},
				{
					Center = Vector3.new(-19.07, 0, 7.5),
					Hole = Vector3.new(-17.452, -6.4, 2),
					Normal = Vector3.new(0.989, 0.137, -0.051),
					Run = 0.25,
				},
				{
					Center = Vector3.new(-18.05, 0, 18.5),
					Hole = Vector3.new(-17.126, -6.4, 7.11),
					Normal = Vector3.new(0.987, 0.139, -0.074),
					Run = 0.25,
				},
				{
					Center = Vector3.new(-16.57, 0, 29.5),
					Hole = Vector3.new(-16.096, -6.4, 17.33),
					Normal = Vector3.new(0.968, 0.154, -0.196),
					Run = 0.28,
				},
				{
					Center = Vector3.new(14.58, 0, -40),
					Hole = Vector3.new(15.622, -6.4, -28.67),
					Normal = Vector3.new(-0.943, 0.202, 0.264),
					Run = 0.37,
				},
				{
					Center = Vector3.new(18.27, 0, -28),
					Hole = Vector3.new(17.467, -6.4, -18.45),
					Normal = Vector3.new(-0.984, 0.153, 0.089),
					Run = 0.28,
				},
				{
					Center = Vector3.new(19.7, 0, -16),
					Hole = Vector3.new(17.761, -6.4, -13.34),
					Normal = Vector3.new(-0.989, 0.147, 0.024),
					Run = 0.27,
				},
				{
					Center = Vector3.new(19.66, 0, -4),
					Hole = Vector3.new(17.774, -6.4, -8.23),
					Normal = Vector3.new(-0.99, 0.141, -0.01),
					Run = 0.26,
				},
				{
					Center = Vector3.new(19.07, 0, 7.5),
					Hole = Vector3.new(17.452, -6.4, 2),
					Normal = Vector3.new(-0.989, 0.137, -0.051),
					Run = 0.25,
				},
				{
					Center = Vector3.new(18.05, 0, 18.5),
					Hole = Vector3.new(17.126, -6.4, 7.11),
					Normal = Vector3.new(-0.987, 0.139, -0.074),
					Run = 0.25,
				},
				{
					Center = Vector3.new(16.57, 0, 29.5),
					Hole = Vector3.new(16.096, -6.4, 17.33),
					Normal = Vector3.new(-0.968, 0.154, -0.196),
					Run = 0.28,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-14.47, 5.5, -29.78) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(14.47, 5.5, -29.78) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-15.8, 5.5, -19.64) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(15.8, 5.5, -19.64) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-16.16, 5.5, -9.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(16.16, 5.5, -9.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-15.88, 5.5, -1) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(15.88, 5.5, -1) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-15.42, 5.5, 7.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(15.42, 5.5, 7.5) * CFrame.Angles(0, math.rad(-90), 0),
			},
		},
		-- Kapal ketujuh (nama menyusul): empat tiang, kabin depan, kamar kapten berbalkon, 12 meriam.
		Ship7 = {
			MaxSpeed = ship7Speed,
			Acceleration = ship7Acceleration,
			Deceleration = PlayerShip.Ship7.Deceleration,
			TurnSpeed = PlayerShip.Ship7.TurnSpeed,
			MinTurnMultiplier = PlayerShip.Ship7.MinTurnMultiplier,
			TurnAcceleration = PlayerShip.Ship7.TurnAcceleration,
			MaxHealth = PlayerShip.Ship7.MaxHealth,
			StorageSlots = PlayerShip.Ship7.StorageSlots,
			SideSail = true,
			DockShift = Vector3.new(19, 0, -44),
			FloatOffset = 6.8, -- = -SEA di source/lowerdeck_ship_shape.py
			HelmCameraDistance = 205,
			Draft = 6.5,
			LowerDeck = -8.8,
			SectionHealth = PlayerShip.Ship7.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-17, 0, -42),
					Hole = Vector3.new(-16.238, -7.5, -35.38),
					Normal = Vector3.new(0.885, 0.265, 0.384),
					Run = 0.36,
				},
				{
					Center = Vector3.new(-20.88, 0, -31),
					Hole = Vector3.new(-20.368, -7.5, -20.65),
					Normal = Vector3.new(0.979, 0.165, 0.122),
					Run = 0.22,
				},
				{
					Center = Vector3.new(-22.89, 0, -20),
					Hole = Vector3.new(-20.809, -7.5, -15.74),
					Normal = Vector3.new(0.986, 0.158, 0.054),
					Run = 0.21,
				},
				{
					Center = Vector3.new(-23.24, 0, -9),
					Hole = Vector3.new(-20.922, -7.5, -10.83),
					Normal = Vector3.new(0.989, 0.151, 0),
					Run = 0.2,
				},
				{
					Center = Vector3.new(-22.84, 0, 2),
					Hole = Vector3.new(-20.866, -7.5, -5.92),
					Normal = Vector3.new(0.989, 0.147, -0.023),
					Run = 0.19,
				},
				{
					Center = Vector3.new(-22, 0, 13),
					Hole = Vector3.new(-20.703, -7.5, -1.01),
					Normal = Vector3.new(0.988, 0.145, -0.042),
					Run = 0.19,
				},
				{
					Center = Vector3.new(-20.76, 0, 23.5),
					Hole = Vector3.new(-19.596, -7.5, 13.72),
					Normal = Vector3.new(0.983, 0.152, -0.105),
					Run = 0.2,
				},
				{
					Center = Vector3.new(-19.26, 0, 33),
					Hole = Vector3.new(-18.954, -7.5, 18.63),
					Normal = Vector3.new(0.963, 0.161, -0.218),
					Run = 0.21,
				},
				{
					Center = Vector3.new(17, 0, -42),
					Hole = Vector3.new(16.238, -7.5, -35.38),
					Normal = Vector3.new(-0.885, 0.265, 0.384),
					Run = 0.36,
				},
				{
					Center = Vector3.new(20.88, 0, -31),
					Hole = Vector3.new(20.368, -7.5, -20.65),
					Normal = Vector3.new(-0.979, 0.165, 0.122),
					Run = 0.22,
				},
				{
					Center = Vector3.new(22.89, 0, -20),
					Hole = Vector3.new(20.809, -7.5, -15.74),
					Normal = Vector3.new(-0.986, 0.158, 0.054),
					Run = 0.21,
				},
				{
					Center = Vector3.new(23.24, 0, -9),
					Hole = Vector3.new(20.922, -7.5, -10.83),
					Normal = Vector3.new(-0.989, 0.151, 0),
					Run = 0.2,
				},
				{
					Center = Vector3.new(22.84, 0, 2),
					Hole = Vector3.new(20.866, -7.5, -5.92),
					Normal = Vector3.new(-0.989, 0.147, -0.023),
					Run = 0.19,
				},
				{
					Center = Vector3.new(22, 0, 13),
					Hole = Vector3.new(20.703, -7.5, -1.01),
					Normal = Vector3.new(-0.988, 0.145, -0.042),
					Run = 0.19,
				},
				{
					Center = Vector3.new(20.76, 0, 23.5),
					Hole = Vector3.new(19.596, -7.5, 13.72),
					Normal = Vector3.new(-0.983, 0.152, -0.105),
					Run = 0.2,
				},
				{
					Center = Vector3.new(19.26, 0, 33),
					Hole = Vector3.new(18.954, -7.5, 18.63),
					Normal = Vector3.new(-0.963, 0.161, -0.218),
					Run = 0.21,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-17.94, 6, -28.74) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(17.94, 6, -28.74) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-19.13, 6, -19.28) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(19.13, 6, -19.28) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-19.43, 6, -10.9) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(19.43, 6, -10.9) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-19.19, 6, -3.1) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(19.19, 6, -3.1) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-18.78, 6, 4.7) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(18.78, 6, 4.7) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-18.22, 6, 12.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(18.22, 6, 12.5) * CFrame.Angles(0, math.rad(-90), 0),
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

	-- Suasana di dek bawah (HoldController): layar digelapkan & warnanya diredam selama kamera di dalamnya.
	LowerDeckMood = {
		Brightness = -0.04,
		Contrast = 0.12,
		Saturation = -0.32,
		Tint = Color3.fromRGB(205, 198, 202),
		-- Cahaya sekitar selama kamera di dalam palka (Lighting.Ambient & OutdoorAmbient); makin terang = lentera makin tak berasa.
		Ambient = Color3.fromRGB(34, 30, 34),
		FadeSpeed = 5, -- kecepatan gelap & terangnya menyusul kedalaman di tangga
	},
	-- Peralihan kamera di tangga dek bawah (HoldController). Kecepatan: makin besar = makin cepat sampai.
	LowerDeckCamera = {
		HatchDistance = 280, -- mulut tangga lebih jauh dari ini terlalu kecil untuk terlihat isinya; di atas HelmCameraDistance terjauh (studs)
		BlendDepth = 4.4, -- kepala sedalam ini di bawah geladak = kamera sepenuhnya kamera dek bawah (studs)
		BlendAside = 2.5, -- atau sejauh ini ke samping dari mulut tangga (studs)
		BlendSpeed = 6,
		EnterSpeed = 9, -- kamera mendekat saat geladak mulai menghalangi
		WallSpeed = 30, -- kamera mendekat saat terpotong dinding di dalam palka; tidak meloncat dalam satu bingkai
		ReturnSpeed = 6, -- kamera mundur lagi sesudah terjepit
	},
	-- Lentera dek bawah (HoldController). Terang = kolam cahaya di bawah tiap lentera; makin kecil Range = makin banyak sudut gelap.
	LowerDeckLamp = {
		Brightness = 0.9,
		Range = 12.5, -- studs
		Color = Color3.fromRGB(255, 214, 165),
		Flicker = { Amount = 0.1, Speed = 2.2 }, -- kelip api: simpangan terang (fraksi) & kecepatannya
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
		FloatOffset = 1.8, -- titik pusat Hull di atas permukaan ombak rata-rata (kapal tinggi: Stats.<kapal>.FloatOffset)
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
		LookAhead = 25, -- untuk jarak bawaan; kapal ber-HelmCameraDistance dikalikan sebanding
		SailTransparency = 0.75, -- layar kapal sendiri selama mengemudi, supaya tidak menutupi pandangan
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
