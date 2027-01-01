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
			Draft = 6,
			LowerDeck = -5.5,
			SectionHealth = PlayerShip.Tradewind.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-10.09, 0, -20),
					Hole = Vector3.new(-9.976, -2.3, -13.57),
					Normal = Vector3.new(0.819, 0.539, 0.196),
					Run = 3.2,
				},
				{
					Center = Vector3.new(-12.48, 0, -8),
					Hole = Vector3.new(-10.719, -2.3, -4.47),
					Normal = Vector3.new(0.836, 0.548, -0.004),
					Run = 3.42,
				},
				{
					Center = Vector3.new(-12.18, 0, 4),
					Hole = Vector3.new(-10.399, -2.3, 4.62),
					Normal = Vector3.new(0.841, 0.538, -0.054),
					Run = 3.32,
				},
				{
					Center = Vector3.new(-10.94, 0, 17),
					Hole = Vector3.new(-9.369, -2.3, 13.73),
					Normal = Vector3.new(0.794, 0.576, -0.194),
					Run = 3.47,
				},
				{
					Center = Vector3.new(10.09, 0, -20),
					Hole = Vector3.new(9.976, -2.3, -13.57),
					Normal = Vector3.new(-0.819, 0.539, 0.196),
					Run = 3.2,
				},
				{
					Center = Vector3.new(12.48, 0, -8),
					Hole = Vector3.new(10.608, -2.3, -9.02),
					Normal = Vector3.new(-0.832, 0.551, 0.062),
					Run = 3.39,
				},
				{
					Center = Vector3.new(12.18, 0, 4),
					Hole = Vector3.new(10.623, -2.3, 0.07),
					Normal = Vector3.new(-0.839, 0.544, -0.029),
					Run = 3.38,
				},
				{
					Center = Vector3.new(10.94, 0, 17),
					Hole = Vector3.new(10.045, -2.3, 9.18),
					Normal = Vector3.new(-0.844, 0.531, -0.077),
					Run = 3.21,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-7.02, 4.2, -20) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(7.02, 4.2, -20) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-9.1, 4.2, -10) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(9.1, 4.2, -10) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-9.12, 4.2, 0) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(9.12, 4.2, 0) * CFrame.Angles(0, math.rad(-90), 0),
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
			Draft = 6.5,
			LowerDeck = -6,
			SectionHealth = PlayerShip.Sovereign.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-11.8, 0, -26),
					Hole = Vector3.new(-11.472, -2.8, -19.36),
					Normal = Vector3.new(0.747, 0.616, 0.25),
					Run = 3.64,
				},
				{
					Center = Vector3.new(-15.24, 0, -13),
					Hole = Vector3.new(-13.139, -2.8, -9.98),
					Normal = Vector3.new(0.779, 0.626, 0.041),
					Run = 3.82,
				},
				{
					Center = Vector3.new(-15.38, 0, -1),
					Hole = Vector3.new(-13.121, -2.8, -0.61),
					Normal = Vector3.new(0.784, 0.621, -0.025),
					Run = 3.81,
				},
				{
					Center = Vector3.new(-14.64, 0, 11),
					Hole = Vector3.new(-12.543, -2.8, 8.77),
					Normal = Vector3.new(0.79, 0.609, -0.072),
					Run = 3.65,
				},
				{
					Center = Vector3.new(-12.94, 0, 23),
					Hole = Vector3.new(-12.062, -2.8, 13.46),
					Normal = Vector3.new(0.795, 0.599, -0.09),
					Run = 3.52,
				},
				{
					Center = Vector3.new(11.8, 0, -26),
					Hole = Vector3.new(11.472, -2.8, -19.36),
					Normal = Vector3.new(-0.747, 0.616, 0.25),
					Run = 3.64,
				},
				{
					Center = Vector3.new(15.24, 0, -13),
					Hole = Vector3.new(12.653, -2.8, -14.68),
					Normal = Vector3.new(-0.781, 0.613, 0.121),
					Run = 3.66,
				},
				{
					Center = Vector3.new(15.38, 0, -1),
					Hole = Vector3.new(13.216, -2.8, -5.3),
					Normal = Vector3.new(-0.781, 0.624, -0.004),
					Run = 3.84,
				},
				{
					Center = Vector3.new(14.64, 0, 11),
					Hole = Vector3.new(12.906, -2.8, 4.08),
					Normal = Vector3.new(-0.787, 0.615, -0.05),
					Run = 3.75,
				},
				{
					Center = Vector3.new(12.94, 0, 23),
					Hole = Vector3.new(12.062, -2.8, 13.46),
					Normal = Vector3.new(-0.795, 0.599, -0.09),
					Run = 3.52,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-9.64, 5, -24) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(9.64, 5, -24) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-11.87, 5, -12.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(11.87, 5, -12.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-11.92, 5, -1) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(11.92, 5, -1) * CFrame.Angles(0, math.rad(-90), 0),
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
			Draft = 7,
			LowerDeck = -6.2,
			SectionHealth = PlayerShip.Ship5.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-13.36, 0, -30),
					Hole = Vector3.new(-12.965, -3, -22.57),
					Normal = Vector3.new(0.723, 0.648, 0.24),
					Run = 3.89,
				},
				{
					Center = Vector3.new(-16.74, 0, -18.5),
					Hole = Vector3.new(-14.836, -3, -12.66),
					Normal = Vector3.new(0.752, 0.656, 0.055),
					Run = 4.05,
				},
				{
					Center = Vector3.new(-17.49, 0, -7),
					Hole = Vector3.new(-14.996, -3, -7.7),
					Normal = Vector3.new(0.754, 0.657, 0.004),
					Run = 4.09,
				},
				{
					Center = Vector3.new(-17.13, 0, 4),
					Hole = Vector3.new(-14.774, -3, 2.2),
					Normal = Vector3.new(0.759, 0.65, -0.036),
					Run = 4.03,
				},
				{
					Center = Vector3.new(-16.21, 0, 15.5),
					Hole = Vector3.new(-14.018, -3, 12.11),
					Normal = Vector3.new(0.767, 0.637, -0.077),
					Run = 3.84,
				},
				{
					Center = Vector3.new(-14.36, 0, 27),
					Hole = Vector3.new(-13.349, -3, 17.07),
					Normal = Vector3.new(0.745, 0.64, -0.186),
					Run = 3.81,
				},
				{
					Center = Vector3.new(13.36, 0, -30),
					Hole = Vector3.new(12.965, -3, -22.57),
					Normal = Vector3.new(-0.723, 0.648, 0.24),
					Run = 3.89,
				},
				{
					Center = Vector3.new(16.74, 0, -18.5),
					Hole = Vector3.new(14.252, -3, -17.61),
					Normal = Vector3.new(-0.756, 0.643, 0.125),
					Run = 3.88,
				},
				{
					Center = Vector3.new(17.49, 0, -7),
					Hole = Vector3.new(14.996, -3, -7.7),
					Normal = Vector3.new(-0.754, 0.657, 0.004),
					Run = 4.09,
				},
				{
					Center = Vector3.new(17.13, 0, 4),
					Hole = Vector3.new(14.774, -3, 2.2),
					Normal = Vector3.new(-0.759, 0.65, -0.036),
					Run = 4.03,
				},
				{
					Center = Vector3.new(16.21, 0, 15.5),
					Hole = Vector3.new(14.459, -3, 7.16),
					Normal = Vector3.new(-0.762, 0.645, -0.059),
					Run = 3.95,
				},
				{
					Center = Vector3.new(14.36, 0, 27),
					Hole = Vector3.new(13.349, -3, 17.07),
					Normal = Vector3.new(-0.745, 0.64, -0.186),
					Run = 3.81,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-12.5, 5.2, -23.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(12.5, 5.2, -23.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-13.88, 5.2, -13) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(13.88, 5.2, -13) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-13.82, 5.2, -2.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(13.82, 5.2, -2.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-13.38, 5.2, 7.6) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(13.38, 5.2, 7.6) * CFrame.Angles(0, math.rad(-90), 0),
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
			Draft = 7.5,
			LowerDeck = -6.6,
			SectionHealth = PlayerShip.Ship6.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-14.36, 0, -34),
					Hole = Vector3.new(-14.161, -3.7, -24.88),
					Normal = Vector3.new(0.665, 0.704, 0.248),
					Run = 3.97,
				},
				{
					Center = Vector3.new(-18.44, 0, -23),
					Hole = Vector3.new(-16.391, -3.7, -15.38),
					Normal = Vector3.new(0.696, 0.715, 0.076),
					Run = 4.13,
				},
				{
					Center = Vector3.new(-19.95, 0, -12.5),
					Hole = Vector3.new(-16.713, -3.7, -10.62),
					Normal = Vector3.new(0.692, 0.722, 0.018),
					Run = 4.22,
				},
				{
					Center = Vector3.new(-19.86, 0, -2),
					Hole = Vector3.new(-16.632, -3.7, -1.12),
					Normal = Vector3.new(0.694, 0.719, -0.023),
					Run = 4.19,
				},
				{
					Center = Vector3.new(-19.26, 0, 8.5),
					Hole = Vector3.new(-16.417, -3.7, 3.62),
					Normal = Vector3.new(0.698, 0.714, -0.043),
					Run = 4.14,
				},
				{
					Center = Vector3.new(-18.13, 0, 19),
					Hole = Vector3.new(-16.061, -3.7, 8.38),
					Normal = Vector3.new(0.704, 0.707, -0.061),
					Run = 4.05,
				},
				{
					Center = Vector3.new(-16.04, 0, 29.5),
					Hole = Vector3.new(-14.84, -3.7, 17.88),
					Normal = Vector3.new(0.687, 0.697, -0.204),
					Run = 3.9,
				},
				{
					Center = Vector3.new(14.36, 0, -34),
					Hole = Vector3.new(14.161, -3.7, -24.88),
					Normal = Vector3.new(-0.665, 0.704, 0.248),
					Run = 3.97,
				},
				{
					Center = Vector3.new(18.44, 0, -23),
					Hole = Vector3.new(16.391, -3.7, -15.38),
					Normal = Vector3.new(-0.696, 0.715, 0.076),
					Run = 4.13,
				},
				{
					Center = Vector3.new(19.95, 0, -12.5),
					Hole = Vector3.new(16.713, -3.7, -10.62),
					Normal = Vector3.new(-0.692, 0.722, 0.018),
					Run = 4.22,
				},
				{
					Center = Vector3.new(19.86, 0, -2),
					Hole = Vector3.new(16.743, -3.7, -5.88),
					Normal = Vector3.new(-0.692, 0.722, -0.006),
					Run = 4.22,
				},
				{
					Center = Vector3.new(19.26, 0, 8.5),
					Hole = Vector3.new(16.417, -3.7, 3.62),
					Normal = Vector3.new(-0.698, 0.714, -0.043),
					Run = 4.14,
				},
				{
					Center = Vector3.new(18.13, 0, 19),
					Hole = Vector3.new(16.061, -3.7, 8.38),
					Normal = Vector3.new(-0.704, 0.707, -0.061),
					Run = 4.05,
				},
				{
					Center = Vector3.new(16.04, 0, 29.5),
					Hole = Vector3.new(14.84, -3.7, 17.88),
					Normal = Vector3.new(-0.687, 0.697, -0.204),
					Run = 3.9,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-14.38, 5.5, -26.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(14.38, 5.5, -26.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-15.81, 5.5, -18) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(15.81, 5.5, -18) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-16.31, 5.5, -9.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(16.31, 5.5, -9.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-16.05, 5.5, -1) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(16.05, 5.5, -1) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-15.63, 5.5, 7.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(15.63, 5.5, 7.5) * CFrame.Angles(0, math.rad(-90), 0),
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
			Draft = 8.2,
			LowerDeck = -7.2,
			SectionHealth = PlayerShip.Ship7.SectionHealth,
			Sections = {
				{
					Center = Vector3.new(-16.59, 0, -36),
					Hole = Vector3.new(-12.78, -4.9, -31.69),
					Normal = Vector3.new(0.538, 0.786, 0.304),
					Run = 3.67,
				},
				{
					Center = Vector3.new(-21.08, 0, -26),
					Hole = Vector3.new(-18.049, -4.9, -17.85),
					Normal = Vector3.new(0.602, 0.794, 0.091),
					Run = 3.87,
				},
				{
					Center = Vector3.new(-23.2, 0, -16),
					Hole = Vector3.new(-18.555, -4.9, -13.23),
					Normal = Vector3.new(0.598, 0.801, 0.041),
					Run = 4.01,
				},
				{
					Center = Vector3.new(-23.45, 0, -6),
					Hole = Vector3.new(-18.699, -4.9, -8.62),
					Normal = Vector3.new(0.598, 0.802, 0.005),
					Run = 4.04,
				},
				{
					Center = Vector3.new(-23.03, 0, 4),
					Hole = Vector3.new(-18.664, -4.9, -4),
					Normal = Vector3.new(0.599, 0.8, -0.014),
					Run = 4.03,
				},
				{
					Center = Vector3.new(-22.15, 0, 14),
					Hole = Vector3.new(-18.514, -4.9, 0.62),
					Normal = Vector3.new(0.602, 0.798, -0.025),
					Run = 3.99,
				},
				{
					Center = Vector3.new(-20.72, 0, 24),
					Hole = Vector3.new(-17.402, -4.9, 14.46),
					Normal = Vector3.new(0.618, 0.783, -0.071),
					Run = 3.75,
				},
				{
					Center = Vector3.new(-18.47, 0, 33),
					Hole = Vector3.new(-16.576, -4.9, 19.08),
					Normal = Vector3.new(0.593, 0.776, -0.216),
					Run = 3.62,
				},
				{
					Center = Vector3.new(16.59, 0, -36),
					Hole = Vector3.new(12.78, -4.9, -31.69),
					Normal = Vector3.new(-0.538, 0.786, 0.304),
					Run = 3.67,
				},
				{
					Center = Vector3.new(21.08, 0, -26),
					Hole = Vector3.new(18.049, -4.9, -17.85),
					Normal = Vector3.new(-0.602, 0.794, 0.091),
					Run = 3.87,
				},
				{
					Center = Vector3.new(23.2, 0, -16),
					Hole = Vector3.new(18.555, -4.9, -13.23),
					Normal = Vector3.new(-0.598, 0.801, 0.041),
					Run = 4.01,
				},
				{
					Center = Vector3.new(23.45, 0, -6),
					Hole = Vector3.new(18.699, -4.9, -8.62),
					Normal = Vector3.new(-0.598, 0.802, 0.005),
					Run = 4.04,
				},
				{
					Center = Vector3.new(23.03, 0, 4),
					Hole = Vector3.new(18.664, -4.9, -4),
					Normal = Vector3.new(-0.599, 0.8, -0.014),
					Run = 4.03,
				},
				{
					Center = Vector3.new(22.15, 0, 14),
					Hole = Vector3.new(18.514, -4.9, 0.62),
					Normal = Vector3.new(-0.602, 0.798, -0.025),
					Run = 3.99,
				},
				{
					Center = Vector3.new(20.72, 0, 24),
					Hole = Vector3.new(17.402, -4.9, 14.46),
					Normal = Vector3.new(-0.618, 0.783, -0.071),
					Run = 3.75,
				},
				{
					Center = Vector3.new(18.47, 0, 33),
					Hole = Vector3.new(16.576, -4.9, 19.08),
					Normal = Vector3.new(-0.593, 0.776, -0.216),
					Run = 3.62,
				},
			},
			CannonId = "StarterCannon",
			Cannons = {
				CFrame.new(-17.73, 6, -26.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(17.73, 6, -26.5) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-19.06, 6, -18.7) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(19.06, 6, -18.7) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-19.6, 6, -10.9) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(19.6, 6, -10.9) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-19.37, 6, -3.1) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(19.37, 6, -3.1) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-18.99, 6, 4.7) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(18.99, 6, 4.7) * CFrame.Angles(0, math.rad(-90), 0),
				CFrame.new(-18.47, 6, 12.5) * CFrame.Angles(0, math.rad(90), 0),
				CFrame.new(18.47, 6, 12.5) * CFrame.Angles(0, math.rad(-90), 0),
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
		BlendDepth = 4.4, -- kepala sedalam ini di bawah geladak = kamera sepenuhnya kamera dek bawah (studs)
		BlendAside = 2.5, -- atau sejauh ini ke samping dari mulut tangga (studs)
		BlendSpeed = 6,
		EnterSpeed = 9, -- kamera mendekat saat geladak mulai menghalangi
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
