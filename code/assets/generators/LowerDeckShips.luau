-- Perakit kapal ketiga, keempat, & kelima (Tradewind, Sovereign, Ship5; berdek bawah). Dijalankan di mode Edit di Main Game sesudah aset
-- "TradewindKit", "SovereignKit", & "Ship5Kit" dimasukkan ke Workspace; yang ada saja yang dirakit. Bukan skrip game.
-- Hasil: ServerStorage.Assets.Ships.<ShipId>. Mesh hanya tampilan; kolisi memakai Part "Collider_*" tak terlihat.
-- Dek bawah: Part "Hold" (Tag ShipHold) + "HoldGloom" (vault System_Notes "Palka / bilge").
-- Lentera dek bawah: Part Neon "HoldGlow" (kaca yang menyala) + PointLight ber-Tag "HoldLamp"; terang & kelipnya diatur
-- HoldController dari ShipsConfig.LowerDeckLamp.

local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

-- <DATA> (ditulis source/lowerdeck_ship_luau.py, jangan diubah tangan)
local SHIPS = {
	Tradewind = {
		Centers = {
			Barrel_Metal = Vector3.new(0, 0.012, 0),
			Barrel_Wood = Vector3.new(0, 0, 0),
			HelmBase_Wood = Vector3.new(0, 1.75, 0.1),
			HelmWheel_Wood = Vector3.new(0, 3.1, 0.475),
			HoldRoom_Metal = Vector3.new(0, 1.906, -3.5),
			HoldRoom_ShipTrim = Vector3.new(0, 2.143, -3.5),
			HoldRoom_Wood = Vector3.new(0, 0.557, -3.5),
			Hull_Metal = Vector3.new(0.008, 22.816, -9.056),
			Hull_ShipTrim = Vector3.new(0, 13.665, -8.747),
			Hull_Wood = Vector3.new(0, 19.975, -9.519),
			Sail_Metal = Vector3.new(0, 21.414, -6.24),
			Sail_ShipTrim = Vector3.new(0, 22.261, -7.32),
			Sail_Wood = Vector3.new(0, 31.65, 9.1),
		},
		HullSize = Vector3.new(25, 5, 59.5),
		Deck = 4.2,
		BowProbe = Vector3.new(0, 0, -35.404),
		Push = Vector3.new(13, 3, 0),
		Helm = Vector3.new(0, 7.4, 17),
		Sail = Vector3.new(0, 4.2, -13.5),
		Figurehead = Vector3.new(0, 5.8, -38.34),
		Nameplate = Vector3.new(0, 3.649, 29.737),
		Hold = {
			Low = Vector3.new(-11.663, -5.5, -20),
			High = Vector3.new(11.663, 3.4, 13),
			Front = 9.605,
			Middle = 11.644,
			Back = 10.619,
		},
		-- { setengah lebar, z awal, z akhir }: pelat gelap di garis air, mengikuti lambung
		Gloom = {
			{ 9.486, -20, -18.02 },
			{ 10.24, -18.02, -15.71 },
			{ 10.915, -15.71, -13.07 },
			{ 11.432, -13.07, -10.1 },
			{ 11.733, -10.1, -6.14 },
			{ 11.797, -6.14, -1.52 },
			{ 11.673, -1.52, 3.1 },
			{ 11.444, 3.1, 7.06 },
			{ 11.162, 7.06, 10.36 },
			{ 10.859, 10.36, 13 },
		},
		Spawns = {
			Vector3.new(4.8, 7.2, -4),
			Vector3.new(-4.8, 7.2, -4),
			Vector3.new(4.8, 7.2, -12),
			Vector3.new(-4.8, 7.2, -12),
		},
		Barrels = {
			Vector3.new(4.6, 6, 10.2),
			Vector3.new(-4.6, 6, 10.2),
			Vector3.new(4.03, -3.7, -17.2),
			Vector3.new(-4.03, -3.7, -17.2),
		},
		Cannons = {
			Vector3.new(-7.02, 4.2, -20),
			Vector3.new(7.02, 4.2, -20),
			Vector3.new(-9.1, 4.2, -10),
			Vector3.new(9.1, 4.2, -10),
			Vector3.new(-9.12, 4.2, 0),
			Vector3.new(9.12, 4.2, 0),
		},
		Lights = {
			{ Name = "HoldLight1", Position = Vector3.new(-9.014, 1.4, -13.07), Range = 13 },
			{ Name = "HoldLight2", Position = Vector3.new(9.014, 1.4, -13.07), Range = 13 },
			{ Name = "HoldLight3", Position = Vector3.new(-8.99, 1.4, 6.07), Range = 13 },
			{ Name = "HoldLight4", Position = Vector3.new(8.99, 1.4, 6.07), Range = 13 },
			{ Name = "SternLight", Position = Vector3.new(0, 11.75, 30.673), Range = 18 },
		},
		-- { nama, pusat, ukuran, yaw, pitch (derajat), kelas / bentuk, roll }
		Colliders = {
			{ "Collider_Hull", Vector3.new(0, 1.6, -35.619), Vector3.new(3.721, 5.2, 1.342), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -1.378, -33.599), Vector3.new(0, 0.756, 1.105), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-1.668, 7.327, -37.609), Vector3.new(0.7, 7.254, 2.558), -45.739, 0, "" },
			{ "Collider_Rail", Vector3.new(1.668, 7.327, -37.609), Vector3.new(0.7, 7.254, 2.558), 45.739, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, -34.084), Vector3.new(6.663, 5.2, 1.727), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -1.629, -32.331), Vector3.new(0, 1.259, 1.432), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-3.172, 7.19, -35.795), Vector3.new(0.7, 6.98, 2.779), -34.119, 0, "" },
			{ "Collider_Rail", Vector3.new(3.172, 7.19, -35.795), Vector3.new(0.7, 6.98, 2.779), 34.119, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, -32.173), Vector3.new(9.595, 5.2, 2.096), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -1.934, -30.738), Vector3.new(1.068, 1.869, 1.753), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-4.524, 7.023, -33.503), Vector3.new(0.7, 6.646, 3.15), -27.433, 0, "" },
			{ "Collider_Rail", Vector3.new(4.524, 7.023, -33.503), Vector3.new(0.7, 6.646, 3.15), 27.433, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, -29.84), Vector3.new(12.513, 5.2, 2.569), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.277, -28.774), Vector3.new(3.708, 2.555, 2.175), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-5.834, 6.825, -30.739), Vector3.new(0.7, 6.251, 3.571), -23.532, 0, "" },
			{ "Collider_Rail", Vector3.new(5.834, 6.825, -30.739), Vector3.new(0.7, 6.251, 3.571), 23.532, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, -27.058), Vector3.new(15.216, 5.2, 2.994), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.656, -26.395), Vector3.new(6.729, 3.312, 2.583), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-7.109, 6.599, -27.556), Vector3.new(0.7, 5.798, 3.889), -20.304, 0, "" },
			{ "Collider_Rail", Vector3.new(7.109, 6.599, -27.556), Vector3.new(0.7, 5.798, 3.889), 20.304, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, -23.7), Vector3.new(17.885, 5.2, 3.723), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.039, -23.44), Vector3.new(10.083, 4.078, 3.326), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-8.354, 6.337, -23.873), Vector3.new(0.7, 5.275, 4.49), -17.27, 0, "" },
			{ "Collider_Rail", Vector3.new(8.354, 6.337, -23.873), Vector3.new(0.7, 5.275, 4.49), 17.27, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, -20.919), Vector3.new(19.797, 5.2, 1.838), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.428, -20.889), Vector3.new(13.949, 4.856, 1.777), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-9.242, 6.55, -20.936), Vector3.new(0.7, 5.7, 2.247), -15.882, 0, "" },
			{ "Collider_Rail", Vector3.new(9.242, 6.55, -20.936), Vector3.new(0.7, 5.7, 2.247), 15.882, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.208, 3.8, -19.125), Vector3.new(10.416, 0.8, 1.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.683, -4.85, -19.125), Vector3.new(0.75, 2.629, 1.75), 0, 0, "", 56.075 },
			{ "Collider_Hull", Vector3.new(-7.487, -3.35, -19.125), Vector3.new(0.75, 2.687, 1.75), 0, 0, "", 44.577 },
			{ "Collider_Hull", Vector3.new(-8.987, -1.4, -19.125), Vector3.new(0.75, 2.868, 1.75), 0, 0, "", 31.061 },
			{ "Collider_Hull", Vector3.new(-9.898, 1.55, -19.125), Vector3.new(0.75, 4.033, 1.75), 0, 0, "", 7.66 },
			{ "Collider_Hull", Vector3.new(5.208, 3.8, -19.125), Vector3.new(10.416, 0.8, 1.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(5.683, -4.85, -19.125), Vector3.new(0.75, 2.629, 1.75), 0, 0, "", -56.075 },
			{ "Collider_Hull", Vector3.new(7.487, -3.35, -19.125), Vector3.new(0.75, 2.687, 1.75), 0, 0, "", -44.577 },
			{ "Collider_Hull", Vector3.new(8.987, -1.4, -19.125), Vector3.new(0.75, 2.868, 1.75), 0, 0, "", -31.061 },
			{ "Collider_Hull", Vector3.new(9.898, 1.55, -19.125), Vector3.new(0.75, 4.033, 1.75), 0, 0, "", -7.66 },
			{ "Collider_Bilge", Vector3.new(-5.341, -1.05, -19.125), Vector3.new(0.6, 8.9, 1.75), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(5.341, -1.05, -19.125), Vector3.new(0.6, 8.9, 1.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, -19.125), Vector3.new(9.483, 0.8, 1.75), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-9.725, 6.55, -19.125), Vector3.new(0.7, 5.7, 2.103), -13.88, 0, "" },
			{ "Collider_Rail", Vector3.new(9.725, 6.55, -19.125), Vector3.new(0.7, 5.7, 2.103), 13.88, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.503, 3.8, -16.125), Vector3.new(11.005, 0.8, 4.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-6.978, -4.85, -16.125), Vector3.new(0.75, 2.507, 4.25), 0, 0, "", 53.91 },
			{ "Collider_Hull", Vector3.new(-8.645, -3.35, -16.125), Vector3.new(0.75, 2.601, 4.25), 0, 0, "", 42.382 },
			{ "Collider_Hull", Vector3.new(-10.01, -1.4, -16.125), Vector3.new(0.75, 2.796, 4.25), 0, 0, "", 28.18 },
			{ "Collider_Hull", Vector3.new(-10.692, 1.55, -16.125), Vector3.new(0.75, 4.005, 4.25), 0, 0, "", 2.858 },
			{ "Collider_Hull", Vector3.new(5.503, 3.8, -16.125), Vector3.new(11.005, 0.8, 4.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(6.978, -4.85, -16.125), Vector3.new(0.75, 2.507, 4.25), 0, 0, "", -53.91 },
			{ "Collider_Hull", Vector3.new(8.645, -3.35, -16.125), Vector3.new(0.75, 2.601, 4.25), 0, 0, "", -42.382 },
			{ "Collider_Hull", Vector3.new(10.01, -1.4, -16.125), Vector3.new(0.75, 2.796, 4.25), 0, 0, "", -28.18 },
			{ "Collider_Hull", Vector3.new(10.692, 1.55, -16.125), Vector3.new(0.75, 4.005, 4.25), 0, 0, "", -2.858 },
			{ "Collider_Bilge", Vector3.new(-6.711, -1.05, -16.125), Vector3.new(0.6, 8.9, 4.25), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(6.711, -1.05, -16.125), Vector3.new(0.6, 8.9, 4.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, -16.125), Vector3.new(12.222, 0.8, 4.25), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.277, 5.786, -16.125), Vector3.new(0.7, 4.172, 4.603), -8.974, 0, "" },
			{ "Collider_Rail", Vector3.new(10.277, 5.786, -16.125), Vector3.new(0.7, 4.172, 4.603), 8.974, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.746, 3.8, -12.875), Vector3.new(11.493, 0.8, 2.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.022, -4.85, -12.875), Vector3.new(0.75, 2.443, 2.25), 0, 0, "", 52.644 },
			{ "Collider_Hull", Vector3.new(-9.609, -3.35, -12.875), Vector3.new(0.75, 2.547, 2.25), 0, 0, "", 40.839 },
			{ "Collider_Hull", Vector3.new(-10.875, -1.4, -12.875), Vector3.new(0.75, 2.744, 2.25), 0, 0, "", 25.796 },
			{ "Collider_Hull", Vector3.new(-11.36, 1.55, -12.875), Vector3.new(0.75, 4.001, 2.25), 0, 0, "", -1.447 },
			{ "Collider_Hull", Vector3.new(5.746, 3.8, -12.875), Vector3.new(11.493, 0.8, 2.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.022, -4.85, -12.875), Vector3.new(0.75, 2.443, 2.25), 0, 0, "", -52.644 },
			{ "Collider_Hull", Vector3.new(9.609, -3.35, -12.875), Vector3.new(0.75, 2.547, 2.25), 0, 0, "", -40.839 },
			{ "Collider_Hull", Vector3.new(10.875, -1.4, -12.875), Vector3.new(0.75, 2.744, 2.25), 0, 0, "", -25.796 },
			{ "Collider_Hull", Vector3.new(11.36, 1.55, -12.875), Vector3.new(0.75, 4.001, 2.25), 0, 0, "", 1.447 },
			{ "Collider_Bilge", Vector3.new(-7.796, -1.05, -12.875), Vector3.new(0.6, 8.9, 2.25), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(7.796, -1.05, -12.875), Vector3.new(0.6, 8.9, 2.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, -12.875), Vector3.new(14.392, 0.8, 2.25), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.755, 5.593, -12.875), Vector3.new(0.7, 3.785, 2.568), -7.223, 0, "" },
			{ "Collider_Rail", Vector3.new(10.755, 5.593, -12.875), Vector3.new(0.7, 3.785, 2.568), 7.223, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.865, 3.8, -10), Vector3.new(11.729, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.369, -4.85, -10), Vector3.new(0.75, 2.469, 3.5), 0, 0, "", 53.181 },
			{ "Collider_Hull", Vector3.new(-9.982, -3.35, -10), Vector3.new(0.75, 2.56, 3.5), 0, 0, "", 41.214 },
			{ "Collider_Hull", Vector3.new(-11.248, -1.4, -10), Vector3.new(0.75, 2.736, 3.5), 0, 0, "", 25.404 },
			{ "Collider_Hull", Vector3.new(-11.669, 1.55, -10), Vector3.new(0.75, 4.006, 3.5), 0, 0, "", -3.16 },
			{ "Collider_Hull", Vector3.new(5.865, 3.8, -10), Vector3.new(11.729, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.369, -4.85, -10), Vector3.new(0.75, 2.469, 3.5), 0, 0, "", -53.181 },
			{ "Collider_Hull", Vector3.new(9.982, -3.35, -10), Vector3.new(0.75, 2.56, 3.5), 0, 0, "", -41.214 },
			{ "Collider_Hull", Vector3.new(11.248, -1.4, -10), Vector3.new(0.75, 2.736, 3.5), 0, 0, "", -25.404 },
			{ "Collider_Hull", Vector3.new(11.669, 1.55, -10), Vector3.new(0.75, 4.006, 3.5), 0, 0, "", 3.16 },
			{ "Collider_Bilge", Vector3.new(-8.126, -1.05, -10), Vector3.new(0.6, 8.9, 3.5), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.126, -1.05, -10), Vector3.new(0.6, 8.9, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, -10), Vector3.new(15.051, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.034, 6.55, -10), Vector3.new(0.7, 5.7, 3.811), -4.48, 0, "" },
			{ "Collider_Rail", Vector3.new(11.034, 6.55, -10), Vector3.new(0.7, 5.7, 3.811), 4.48, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.919, 3.8, -7.375), Vector3.new(11.838, 0.8, 1.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.531, -4.85, -7.375), Vector3.new(0.75, 2.493, 1.75), 0, 0, "", 53.652 },
			{ "Collider_Hull", Vector3.new(-10.169, -3.35, -7.375), Vector3.new(0.75, 2.573, 1.75), 0, 0, "", 41.593 },
			{ "Collider_Hull", Vector3.new(-11.44, -1.4, -7.375), Vector3.new(0.75, 2.731, 1.75), 0, 0, "", 25.185 },
			{ "Collider_Hull", Vector3.new(-11.822, 1.55, -7.375), Vector3.new(0.75, 4.01, 1.75), 0, 0, "", -4.208 },
			{ "Collider_Hull", Vector3.new(5.919, 3.8, -7.375), Vector3.new(11.838, 0.8, 1.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.531, -4.85, -7.375), Vector3.new(0.75, 2.493, 1.75), 0, 0, "", -53.652 },
			{ "Collider_Hull", Vector3.new(10.169, -3.35, -7.375), Vector3.new(0.75, 2.573, 1.75), 0, 0, "", -41.593 },
			{ "Collider_Hull", Vector3.new(11.44, -1.4, -7.375), Vector3.new(0.75, 2.731, 1.75), 0, 0, "", -25.185 },
			{ "Collider_Hull", Vector3.new(11.822, 1.55, -7.375), Vector3.new(0.75, 4.01, 1.75), 0, 0, "", 4.208 },
			{ "Collider_Bilge", Vector3.new(-8.273, -1.05, -7.375), Vector3.new(0.6, 8.9, 1.75), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.273, -1.05, -7.375), Vector3.new(0.6, 8.9, 1.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, -7.375), Vector3.new(15.345, 0.8, 1.75), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.186, 5.374, -7.375), Vector3.new(0.7, 3.347, 2.05), -0.929, 0, "" },
			{ "Collider_Rail", Vector3.new(11.186, 5.374, -7.375), Vector3.new(0.7, 3.347, 2.05), 0.929, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.147, 3.8, -4.125), Vector3.new(9.294, 0.8, 4.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.543, -4.85, -4.125), Vector3.new(0.75, 2.494, 4.75), 0, 0, "", 53.658 },
			{ "Collider_Hull", Vector3.new(-10.18, -3.35, -4.125), Vector3.new(0.75, 2.572, 4.75), 0, 0, "", 41.554 },
			{ "Collider_Hull", Vector3.new(-11.442, -1.4, -4.125), Vector3.new(0.75, 2.724, 4.75), 0, 0, "", 24.847 },
			{ "Collider_Hull", Vector3.new(-11.799, 1.55, -4.125), Vector3.new(0.75, 4.013, 4.75), 0, 0, "", -4.721 },
			{ "Collider_Hull", Vector3.new(7.147, 3.8, -4.125), Vector3.new(9.294, 0.8, 4.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.543, -4.85, -4.125), Vector3.new(0.75, 2.494, 4.75), 0, 0, "", -53.658 },
			{ "Collider_Hull", Vector3.new(10.18, -3.35, -4.125), Vector3.new(0.75, 2.572, 4.75), 0, 0, "", -41.554 },
			{ "Collider_Hull", Vector3.new(11.442, -1.4, -4.125), Vector3.new(0.75, 2.724, 4.75), 0, 0, "", -24.847 },
			{ "Collider_Hull", Vector3.new(11.799, 1.55, -4.125), Vector3.new(0.75, 4.013, 4.75), 0, 0, "", 4.721 },
			{ "Collider_Bilge", Vector3.new(-8.284, -1.05, -4.125), Vector3.new(0.6, 8.9, 4.75), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.284, -1.05, -4.125), Vector3.new(0.6, 8.9, 4.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, -4.125), Vector3.new(15.368, 0.8, 4.75), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.169, 5.325, -4.125), Vector3.new(0.7, 3.25, 5.05), 0.739, 0, "" },
			{ "Collider_Rail", Vector3.new(11.169, 5.325, -4.125), Vector3.new(0.7, 3.25, 5.05), -0.739, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.094, 3.8, 0), Vector3.new(9.189, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.485, -4.85, 0), Vector3.new(0.75, 2.484, 3.5), 0, 0, "", 53.467 },
			{ "Collider_Hull", Vector3.new(-10.11, -3.35, 0), Vector3.new(0.75, 2.564, 3.5), 0, 0, "", 41.329 },
			{ "Collider_Hull", Vector3.new(-11.359, -1.4, 0), Vector3.new(0.75, 2.718, 3.5), 0, 0, "", 24.522 },
			{ "Collider_Hull", Vector3.new(-11.701, 1.55, 0), Vector3.new(0.75, 4.014, 3.5), 0, 0, "", -4.934 },
			{ "Collider_Hull", Vector3.new(7.094, 3.8, 0), Vector3.new(9.189, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.485, -4.85, 0), Vector3.new(0.75, 2.484, 3.5), 0, 0, "", -53.467 },
			{ "Collider_Hull", Vector3.new(10.11, -3.35, 0), Vector3.new(0.75, 2.564, 3.5), 0, 0, "", -41.329 },
			{ "Collider_Hull", Vector3.new(11.359, -1.4, 0), Vector3.new(0.75, 2.718, 3.5), 0, 0, "", -24.522 },
			{ "Collider_Hull", Vector3.new(11.701, 1.55, 0), Vector3.new(0.75, 4.014, 3.5), 0, 0, "", 4.934 },
			{ "Collider_Bilge", Vector3.new(-8.233, -1.05, 0), Vector3.new(0.6, 8.9, 3.5), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.233, -1.05, 0), Vector3.new(0.6, 8.9, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, 0), Vector3.new(15.265, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.08, 6.55, 0), Vector3.new(0.7, 5.7, 3.802), 1.922, 0, "" },
			{ "Collider_Rail", Vector3.new(11.08, 6.55, 0), Vector3.new(0.7, 5.7, 3.802), -1.922, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.037, 3.8, 2.975), Vector3.new(9.075, 0.8, 2.45), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.386, -4.85, 2.975), Vector3.new(0.75, 2.469, 2.45), 0, 0, "", 53.168 },
			{ "Collider_Hull", Vector3.new(-9.994, -3.35, 2.975), Vector3.new(0.75, 2.554, 2.45), 0, 0, "", 41.035 },
			{ "Collider_Hull", Vector3.new(-11.232, -1.4, 2.975), Vector3.new(0.75, 2.715, 2.45), 0, 0, "", 24.385 },
			{ "Collider_Hull", Vector3.new(-11.578, 1.55, 2.975), Vector3.new(0.75, 4.013, 2.45), 0, 0, "", -4.743 },
			{ "Collider_Hull", Vector3.new(7.037, 3.8, 2.975), Vector3.new(9.075, 0.8, 2.45), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.386, -4.85, 2.975), Vector3.new(0.75, 2.469, 2.45), 0, 0, "", -53.168 },
			{ "Collider_Hull", Vector3.new(9.994, -3.35, 2.975), Vector3.new(0.75, 2.554, 2.45), 0, 0, "", -41.035 },
			{ "Collider_Hull", Vector3.new(11.232, -1.4, 2.975), Vector3.new(0.75, 2.715, 2.45), 0, 0, "", -24.385 },
			{ "Collider_Hull", Vector3.new(11.578, 1.55, 2.975), Vector3.new(0.75, 4.013, 2.45), 0, 0, "", 4.743 },
			{ "Collider_Bilge", Vector3.new(-8.144, -1.05, 2.975), Vector3.new(0.6, 8.9, 2.45), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.144, -1.05, 2.975), Vector3.new(0.6, 8.9, 2.45), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, 2.975), Vector3.new(15.087, 0.8, 2.45), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.962, 5.314, 2.975), Vector3.new(0.7, 3.229, 2.753), 2.774, 0, "" },
			{ "Collider_Rail", Vector3.new(10.962, 5.314, 2.975), Vector3.new(0.7, 3.229, 2.753), -2.774, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.751, 3.8, 4.6), Vector3.new(11.501, 0.8, 0.8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.313, -4.85, 4.6), Vector3.new(0.75, 2.458, 0.8), 0, 0, "", 52.948 },
			{ "Collider_Hull", Vector3.new(-9.909, -3.35, 4.6), Vector3.new(0.75, 2.547, 0.8), 0, 0, "", 40.83 },
			{ "Collider_Hull", Vector3.new(-11.141, -1.4, 4.6), Vector3.new(0.75, 2.715, 0.8), 0, 0, "", 24.349 },
			{ "Collider_Hull", Vector3.new(-11.493, 1.55, 4.6), Vector3.new(0.75, 4.012, 0.8), 0, 0, "", -4.514 },
			{ "Collider_Hull", Vector3.new(5.751, 3.8, 4.6), Vector3.new(11.501, 0.8, 0.8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.313, -4.85, 4.6), Vector3.new(0.75, 2.458, 0.8), 0, 0, "", -52.948 },
			{ "Collider_Hull", Vector3.new(9.909, -3.35, 4.6), Vector3.new(0.75, 2.547, 0.8), 0, 0, "", -40.83 },
			{ "Collider_Hull", Vector3.new(11.141, -1.4, 4.6), Vector3.new(0.75, 2.715, 0.8), 0, 0, "", -24.349 },
			{ "Collider_Hull", Vector3.new(11.493, 1.55, 4.6), Vector3.new(0.75, 4.012, 0.8), 0, 0, "", 4.514 },
			{ "Collider_Bilge", Vector3.new(-8.077, -1.05, 4.6), Vector3.new(0.6, 8.9, 0.8), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.077, -1.05, 4.6), Vector3.new(0.6, 8.9, 0.8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, 4.6), Vector3.new(14.955, 0.8, 0.8), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.88, 5.334, 4.6), Vector3.new(0.7, 3.267, 1.101), 3.239, 0, "" },
			{ "Collider_Rail", Vector3.new(10.88, 5.334, 4.6), Vector3.new(0.7, 3.267, 1.101), -3.239, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.623, 3.8, 8.5), Vector3.new(11.245, 0.8, 7), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.04, -4.85, 8.5), Vector3.new(0.75, 2.421, 7), 0, 0, "", 52.191 },
			{ "Collider_Hull", Vector3.new(-9.596, -3.35, 8.5), Vector3.new(0.75, 2.524, 7), 0, 0, "", 40.162 },
			{ "Collider_Hull", Vector3.new(-10.81, -1.4, 8.5), Vector3.new(0.75, 2.714, 7), 0, 0, "", 24.324 },
			{ "Collider_Hull", Vector3.new(-11.193, 1.55, 8.5), Vector3.new(0.75, 4.007, 7), 0, 0, "", -3.54 },
			{ "Collider_Hull", Vector3.new(5.623, 3.8, 8.5), Vector3.new(11.245, 0.8, 7), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.04, -4.85, 8.5), Vector3.new(0.75, 2.421, 7), 0, 0, "", -52.191 },
			{ "Collider_Hull", Vector3.new(9.596, -3.35, 8.5), Vector3.new(0.75, 2.524, 7), 0, 0, "", -40.162 },
			{ "Collider_Hull", Vector3.new(10.81, -1.4, 8.5), Vector3.new(0.75, 2.714, 7), 0, 0, "", -24.324 },
			{ "Collider_Hull", Vector3.new(11.193, 1.55, 8.5), Vector3.new(0.75, 4.007, 7), 0, 0, "", 3.54 },
			{ "Collider_Bilge", Vector3.new(-7.828, -1.05, 8.5), Vector3.new(0.6, 8.9, 7), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(7.828, -1.05, 8.5), Vector3.new(0.6, 8.9, 7), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, 8.5), Vector3.new(14.456, 0.8, 7), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.591, 5.418, 8.5), Vector3.new(0.7, 3.436, 7.32), 4.353, 0, "" },
			{ "Collider_Rail", Vector3.new(10.591, 5.418, 8.5), Vector3.new(0.7, 3.436, 7.32), -4.353, 0, "" },
			{ "Collider_Hull", Vector3.new(-5.483, 3.8, 12.5), Vector3.new(10.966, 0.8, 1), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.61, -4.85, 12.5), Vector3.new(0.75, 2.421, 1), 0, 0, "", 52.199 },
			{ "Collider_Hull", Vector3.new(-9.174, -3.35, 12.5), Vector3.new(0.75, 2.536, 1), 0, 0, "", 40.497 },
			{ "Collider_Hull", Vector3.new(-10.418, -1.4, 12.5), Vector3.new(0.75, 2.732, 1), 0, 0, "", 25.241 },
			{ "Collider_Hull", Vector3.new(-10.862, 1.55, 12.5), Vector3.new(0.75, 4.003, 1), 0, 0, "", -2.328 },
			{ "Collider_Hull", Vector3.new(5.483, 3.8, 12.5), Vector3.new(10.966, 0.8, 1), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(7.61, -4.85, 12.5), Vector3.new(0.75, 2.421, 1), 0, 0, "", -52.199 },
			{ "Collider_Hull", Vector3.new(9.174, -3.35, 12.5), Vector3.new(0.75, 2.536, 1), 0, 0, "", -40.497 },
			{ "Collider_Hull", Vector3.new(10.418, -1.4, 12.5), Vector3.new(0.75, 2.732, 1), 0, 0, "", -25.241 },
			{ "Collider_Hull", Vector3.new(10.862, 1.55, 12.5), Vector3.new(0.75, 4.003, 1), 0, 0, "", 2.328 },
			{ "Collider_Bilge", Vector3.new(-7.397, -1.05, 12.5), Vector3.new(0.6, 8.9, 1), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(7.397, -1.05, 12.5), Vector3.new(0.6, 8.9, 1), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -5.9, 12.5), Vector3.new(13.594, 0.8, 1), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.268, 8.5, 12.5), Vector3.new(0.7, 3.2, 1.304), 5.41, 0, "" },
			{ "Collider_Rail", Vector3.new(10.268, 8.5, 12.5), Vector3.new(0.7, 3.2, 1.304), -5.41, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 5.8, 12.25), Vector3.new(20.835, 3.2, 1.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, 14.312), Vector3.new(21.603, 5.2, 2.625), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.752, 14.312), Vector3.new(17.986, 5.504, 2.625), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.084, 8.5, 14.312), Vector3.new(0.7, 3.2, 2.939), 5.918, 0, "" },
			{ "Collider_Rail", Vector3.new(10.084, 8.5, 14.312), Vector3.new(0.7, 3.2, 2.939), -5.918, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 5.8, 14.312), Vector3.new(20.469, 3.2, 2.625), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, 17.739), Vector3.new(20.979, 5.2, 4.228), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.319, 17.546), Vector3.new(14.676, 4.638, 3.842), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-9.732, 8.5, 17.853), Vector3.new(0.7, 3.2, 4.778), 5.531, 0, "" },
			{ "Collider_Rail", Vector3.new(9.732, 8.5, 17.853), Vector3.new(0.7, 3.2, 4.778), -5.531, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 5.8, 17.853), Vector3.new(19.765, 3.2, 4.457), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, 22.206), Vector3.new(20.18, 5.2, 4.706), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.602, 21.475), Vector3.new(8.927, 3.204, 4.015), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-9.268, 8.5, 22.64), Vector3.new(0.7, 3.2, 5.44), 5.543, 0, "" },
			{ "Collider_Rail", Vector3.new(9.268, 8.5, 22.64), Vector3.new(0.7, 3.2, 5.44), -5.543, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 5.8, 22.64), Vector3.new(18.837, 3.2, 5.116), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 1.6, 27.042), Vector3.new(17.184, 5.2, 4.967), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -1.6, 25.536), Vector3.new(0, 1.2, 4.109), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-7.777, 8.5, 27.936), Vector3.new(0.7, 3.2, 6.314), 24.427, 0, "" },
			{ "Collider_Rail", Vector3.new(7.777, 8.5, 27.936), Vector3.new(0.7, 3.2, 6.314), -24.427, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 5.8, 27.936), Vector3.new(15.853, 3.2, 5.476), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(0, 8.5, 30.423), Vector3.new(13.366, 3.2, 0.5), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(0, 8.5, 11.65), Vector3.new(12.6, 3.2, 0.5), 0, 0, "" },
			{ "Collider_Stairs", Vector3.new(-8, 5.8, 9.55), Vector3.new(3.4, 3.2, 3.9), 0, 0, "WedgePart" },
			{ "Collider_Rail", Vector3.new(-6.3, 8.4, 10.037), Vector3.new(0.4, 1, 3.784), 0, -39.369, "" },
			{ "Collider_Rail", Vector3.new(-9.7, 8, 9.55), Vector3.new(0.4, 1, 5.045), 0, -39.369, "" },
			{ "Collider_Stairs", Vector3.new(8, 5.8, 9.55), Vector3.new(3.4, 3.2, 3.9), 0, 0, "WedgePart" },
			{ "Collider_Rail", Vector3.new(6.3, 8.4, 10.037), Vector3.new(0.4, 1, 3.784), 0, -39.369, "" },
			{ "Collider_Rail", Vector3.new(9.7, 8, 9.55), Vector3.new(0.4, 1, 5.045), 0, -39.369, "" },
			{ "Collider_Stairs", Vector3.new(0, -0.872, -0.949), Vector3.new(4.6, 0.6, 14.442), 0, -42.194, "" },
			{ "Collider_Rail", Vector3.new(-2.85, 5.525, -1.5), Vector3.new(0.5, 2.65, 11.4), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(2.85, 5.525, -1.5), Vector3.new(0.5, 2.65, 11.4), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(0, 5.45, -6.95), Vector3.new(5.2, 2.5, 0.5), 0, 0, "" },
			{ "Collider_Mast", Vector3.new(0, 19.2, -13.5), Vector3.new(30, 2.26, 2.26), 0, 0, "Cylinder" },
			{ "Collider_Mast", Vector3.new(0, 19.2, 7.5), Vector3.new(30, 2.26, 2.26), 0, 0, "Cylinder" },
			{ "Collider_Helm", Vector3.new(0, 9.15, 17.1), Vector3.new(1.4, 3.5, 1), 0, 0, "" },
			{ "Ladder", Vector3.new(-8.373, 1.2, -25.1), Vector3.new(2, 10, 2), 0, 0, "TrussPart" },
		},
	},
	Sovereign = {
		Centers = {
			Barrel_Metal = Vector3.new(0, 0.012, 0),
			Barrel_Wood = Vector3.new(0, 0, 0),
			HelmBase_Wood = Vector3.new(0, 1.75, 0.1),
			HelmWheel_Wood = Vector3.new(0, 3.1, 0.475),
			HoldRoom_Metal = Vector3.new(0, 2.706, -3.5),
			HoldRoom_ShipTrim = Vector3.new(0, 2.943, -3.5),
			HoldRoom_Wood = Vector3.new(0, 0.705, -3.5),
			Hull_Metal = Vector3.new(0, 28.133, -10.954),
			Hull_ShipTrim = Vector3.new(0, 17.915, -10.497),
			Hull_Wood = Vector3.new(0, 25.575, -11.311),
			Sail_Metal = Vector3.new(0, 26.248, 8.599),
			Sail_ShipTrim = Vector3.new(0, 28.911, 7.5),
			Sail_Wood = Vector3.new(0, 30.428, 26.492),
		},
		HullSize = Vector3.new(31, 5, 72.5),
		Deck = 5,
		BowProbe = Vector3.new(0, 0, -43.242),
		Push = Vector3.new(16, 3, 0),
		Helm = Vector3.new(0, 13.4, 20),
		Sail = Vector3.new(0, 5, -19),
		Figurehead = Vector3.new(0, 6.6, -46.74),
		Nameplate = Vector3.new(0, 5.7, 36.469),
		Hold = {
			Low = Vector3.new(-14.664, -6, -25),
			High = Vector3.new(14.664, 4.2, 18),
			Front = 11.811,
			Middle = 14.601,
			Back = 13.165,
		},
		-- { setengah lebar, z awal, z akhir }: pelat gelap di garis air, mengikuti lambung
		Gloom = {
			{ 11.647, -25, -22.42 },
			{ 12.67, -22.42, -19.41 },
			{ 13.583, -19.41, -15.97 },
			{ 14.27, -15.97, -12.1 },
			{ 14.648, -12.1, -6.94 },
			{ 14.704, -6.94, -0.92 },
			{ 14.502, -0.92, 5.1 },
			{ 14.136, 5.1, 10.26 },
			{ 13.683, 10.26, 14.56 },
			{ 13.142, 14.56, 18 },
		},
		Spawns = {
			Vector3.new(6, 8, -5),
			Vector3.new(-6, 8, -5),
			Vector3.new(6, 8, -14),
			Vector3.new(-6, 8, -14),
		},
		Barrels = {
			Vector3.new(6, 6.8, 13.6),
			Vector3.new(-6, 6.8, 13.6),
			Vector3.new(5.48, -4.2, -21.6),
			Vector3.new(-5.48, -4.2, -21.6),
			Vector3.new(6.95, -4.2, -18.2),
			Vector3.new(-6.95, -4.2, -18.2),
		},
		Cannons = {
			Vector3.new(-9.64, 5, -24),
			Vector3.new(9.64, 5, -24),
			Vector3.new(-11.87, 5, -12.5),
			Vector3.new(11.87, 5, -12.5),
			Vector3.new(-11.92, 5, -1),
			Vector3.new(11.92, 5, -1),
		},
		Lights = {
			{ Name = "HoldLight1", Position = Vector3.new(-11.589, 2.2, -17.467), Range = 16 },
			{ Name = "HoldLight2", Position = Vector3.new(11.589, 2.2, -17.467), Range = 16 },
			{ Name = "HoldLight3", Position = Vector3.new(-11.556, 2.2, 10.467), Range = 16 },
			{ Name = "HoldLight4", Position = Vector3.new(11.556, 2.2, 10.467), Range = 16 },
			{ Name = "CabinLight", Position = Vector3.new(0, 11.3, 24.9), Range = 20 },
			{ Name = "SternLight", Position = Vector3.new(0, 17.75, 37.886), Range = 18 },
		},
		-- { nama, pusat, ukuran, yaw, pitch (derajat), kelas / bentuk, roll }
		Colliders = {
			{ "Collider_Hull", Vector3.new(0, 2, -43.937), Vector3.new(4.094, 6, 1.354), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -1.764, -41.372), Vector3.new(0, 1.528, 1.111), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-1.865, 8.636, -46.391), Vector3.new(0.7, 8.271, 2.685), -48.307, 0, "" },
			{ "Collider_Rail", Vector3.new(1.865, 8.636, -46.391), Vector3.new(0.7, 8.271, 2.685), 48.307, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, -42.388), Vector3.new(7.32, 6, 1.745), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -1.971, -40.097), Vector3.new(0.787, 1.942, 1.44), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-3.525, 8.495, -44.579), Vector3.new(0.7, 7.991, 2.854), -37.075, 0, "" },
			{ "Collider_Rail", Vector3.new(3.525, 8.495, -44.579), Vector3.new(0.7, 7.991, 2.854), 37.075, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, -40.453), Vector3.new(10.563, 6, 2.124), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.226, -38.495), Vector3.new(2.438, 2.451, 1.764), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-5.028, 8.324, -42.326), Vector3.new(0.7, 7.648, 3.171), -30.725, 0, "" },
			{ "Collider_Rail", Vector3.new(5.028, 8.324, -42.326), Vector3.new(0.7, 7.648, 3.171), 30.725, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, -38.084), Vector3.new(13.83, 6, 2.614), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.517, -36.516), Vector3.new(4.635, 3.034, 2.193), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-6.502, 8.119, -39.531), Vector3.new(0.7, 7.238, 3.754), -25.381, 0, "" },
			{ "Collider_Rail", Vector3.new(6.502, 8.119, -39.531), Vector3.new(0.7, 7.238, 3.754), 25.381, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, -35.242), Vector3.new(16.908, 6, 3.07), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.848, -34.115), Vector3.new(7.467, 3.696, 2.61), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-7.966, 7.881, -36.189), Vector3.new(0.7, 6.761, 4.146), -22.108, 0, "" },
			{ "Collider_Rail", Vector3.new(7.966, 7.881, -36.189), Vector3.new(0.7, 6.761, 4.146), 22.108, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, -29.738), Vector3.new(21.444, 6, 7.939), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.197, -29.283), Vector3.new(10.788, 4.393, 7.054), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-10.088, 7.445, -30.091), Vector3.new(0.7, 5.891, 9.374), -17.947, 0, "" },
			{ "Collider_Rail", Vector3.new(10.088, 7.445, -30.091), Vector3.new(0.7, 5.891, 9.374), 17.947, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, -25.384), Vector3.new(24.692, 6, 0.768), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.899, -25.378), Vector3.new(18.822, 5.797, 0.756), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.6, 7.35, -25.388), Vector3.new(0.7, 5.7, 1.108), -16.36, 0, "" },
			{ "Collider_Rail", Vector3.new(11.6, 7.35, -25.388), Vector3.new(0.7, 5.7, 1.108), 16.36, 0, "" },
			{ "Collider_Hull", Vector3.new(-6.422, 4.6, -23.625), Vector3.new(12.843, 0.8, 2.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.099, -5.35, -23.625), Vector3.new(0.75, 2.746, 2.75), 0, 0, "", 57.896 },
			{ "Collider_Hull", Vector3.new(-9.083, -3.85, -23.625), Vector3.new(0.75, 2.846, 2.75), 0, 0, "", 48.11 },
			{ "Collider_Hull", Vector3.new(-10.841, -1.9, -23.625), Vector3.new(0.75, 3.032, 2.75), 0, 0, "", 36.375 },
			{ "Collider_Hull", Vector3.new(-12.117, 1.7, -23.625), Vector3.new(0.75, 5.386, 2.75), 0, 0, "", 10.558 },
			{ "Collider_Hull", Vector3.new(6.422, 4.6, -23.625), Vector3.new(12.843, 0.8, 2.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(7.099, -5.35, -23.625), Vector3.new(0.75, 2.746, 2.75), 0, 0, "", -57.896 },
			{ "Collider_Hull", Vector3.new(9.083, -3.85, -23.625), Vector3.new(0.75, 2.846, 2.75), 0, 0, "", -48.11 },
			{ "Collider_Hull", Vector3.new(10.841, -1.9, -23.625), Vector3.new(0.75, 3.032, 2.75), 0, 0, "", -36.375 },
			{ "Collider_Hull", Vector3.new(12.117, 1.7, -23.625), Vector3.new(0.75, 5.386, 2.75), 0, 0, "", -10.558 },
			{ "Collider_Bilge", Vector3.new(-6.688, -0.9, -23.625), Vector3.new(0.6, 10.2, 2.75), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(6.688, -0.9, -23.625), Vector3.new(0.6, 10.2, 2.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -23.625), Vector3.new(12.176, 0.8, 2.75), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-12.066, 7.35, -23.625), Vector3.new(0.7, 5.7, 3.139), -14.369, 0, "" },
			{ "Collider_Rail", Vector3.new(12.066, 7.35, -23.625), Vector3.new(0.7, 5.7, 3.139), 14.369, 0, "" },
			{ "Collider_Hull", Vector3.new(-6.905, 4.6, -18.25), Vector3.new(13.809, 0.8, 8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-9.058, -5.35, -18.25), Vector3.new(0.75, 2.634, 8), 0, 0, "", 56.156 },
			{ "Collider_Hull", Vector3.new(-10.91, -3.85, -18.25), Vector3.new(0.75, 2.752, 8), 0, 0, "", 46.1 },
			{ "Collider_Hull", Vector3.new(-12.519, -1.9, -18.25), Vector3.new(0.75, 2.935, 8), 0, 0, "", 33.398 },
			{ "Collider_Hull", Vector3.new(-13.43, 1.7, -18.25), Vector3.new(0.75, 5.314, 8), 0, 0, "", 4.245 },
			{ "Collider_Hull", Vector3.new(6.905, 4.6, -18.25), Vector3.new(13.809, 0.8, 8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(9.058, -5.35, -18.25), Vector3.new(0.75, 2.634, 8), 0, 0, "", -56.156 },
			{ "Collider_Hull", Vector3.new(10.91, -3.85, -18.25), Vector3.new(0.75, 2.752, 8), 0, 0, "", -46.1 },
			{ "Collider_Hull", Vector3.new(12.519, -1.9, -18.25), Vector3.new(0.75, 2.935, 8), 0, 0, "", -33.398 },
			{ "Collider_Hull", Vector3.new(13.43, 1.7, -18.25), Vector3.new(0.75, 5.314, 8), 0, 0, "", -4.245 },
			{ "Collider_Bilge", Vector3.new(-8.713, -0.9, -18.25), Vector3.new(0.6, 10.2, 8), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.713, -0.9, -18.25), Vector3.new(0.6, 10.2, 8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -18.25), Vector3.new(16.227, 0.8, 8), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.009, 6.625, -18.25), Vector3.new(0.7, 4.25, 8.387), -8.408, 0, "" },
			{ "Collider_Rail", Vector3.new(13.009, 6.625, -18.25), Vector3.new(0.7, 4.25, 8.387), 8.408, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.206, 4.6, -14.125), Vector3.new(14.412, 0.8, 0.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.331, -5.35, -14.125), Vector3.new(0.75, 2.581, 0.25), 0, 0, "", 55.252 },
			{ "Collider_Hull", Vector3.new(-12.111, -3.85, -14.125), Vector3.new(0.75, 2.695, 0.25), 0, 0, "", 44.789 },
			{ "Collider_Hull", Vector3.new(-13.624, -1.9, -14.125), Vector3.new(0.75, 2.875, 0.25), 0, 0, "", 31.317 },
			{ "Collider_Hull", Vector3.new(-14.279, 1.7, -14.125), Vector3.new(0.75, 5.3, 0.25), 0, 0, "", -0.34 },
			{ "Collider_Hull", Vector3.new(7.206, 4.6, -14.125), Vector3.new(14.412, 0.8, 0.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.331, -5.35, -14.125), Vector3.new(0.75, 2.581, 0.25), 0, 0, "", -55.252 },
			{ "Collider_Hull", Vector3.new(12.111, -3.85, -14.125), Vector3.new(0.75, 2.695, 0.25), 0, 0, "", -44.789 },
			{ "Collider_Hull", Vector3.new(13.624, -1.9, -14.125), Vector3.new(0.75, 2.875, 0.25), 0, 0, "", -31.317 },
			{ "Collider_Hull", Vector3.new(14.279, 1.7, -14.125), Vector3.new(0.75, 5.3, 0.25), 0, 0, "", 0.34 },
			{ "Collider_Bilge", Vector3.new(-10.019, -0.9, -14.125), Vector3.new(0.6, 10.2, 0.25), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.019, -0.9, -14.125), Vector3.new(0.6, 10.2, 0.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -14.125), Vector3.new(18.837, 0.8, 0.25), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.615, 7.35, -14.125), Vector3.new(0.7, 5.7, 0.552), -6.651, 0, "" },
			{ "Collider_Rail", Vector3.new(13.615, 7.35, -14.125), Vector3.new(0.7, 5.7, 0.552), 6.651, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.262, 4.6, -12.375), Vector3.new(14.524, 0.8, 3.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.482, -5.35, -12.375), Vector3.new(0.75, 2.602, 3.25), 0, 0, "", 55.623 },
			{ "Collider_Hull", Vector3.new(-12.285, -3.85, -12.375), Vector3.new(0.75, 2.709, 3.25), 0, 0, "", 45.118 },
			{ "Collider_Hull", Vector3.new(-13.809, -1.9, -12.375), Vector3.new(0.75, 2.876, 3.25), 0, 0, "", 31.36 },
			{ "Collider_Hull", Vector3.new(-14.432, 1.7, -12.375), Vector3.new(0.75, 5.301, 3.25), 0, 0, "", -1.082 },
			{ "Collider_Hull", Vector3.new(7.262, 4.6, -12.375), Vector3.new(14.524, 0.8, 3.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.482, -5.35, -12.375), Vector3.new(0.75, 2.602, 3.25), 0, 0, "", -55.623 },
			{ "Collider_Hull", Vector3.new(12.285, -3.85, -12.375), Vector3.new(0.75, 2.709, 3.25), 0, 0, "", -45.118 },
			{ "Collider_Hull", Vector3.new(13.809, -1.9, -12.375), Vector3.new(0.75, 2.876, 3.25), 0, 0, "", -31.36 },
			{ "Collider_Hull", Vector3.new(14.432, 1.7, -12.375), Vector3.new(0.75, 5.301, 3.25), 0, 0, "", 1.082 },
			{ "Collider_Bilge", Vector3.new(-10.157, -0.9, -12.375), Vector3.new(0.6, 10.2, 3.25), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.157, -0.9, -12.375), Vector3.new(0.6, 10.2, 3.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -12.375), Vector3.new(19.113, 0.8, 3.25), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.763, 7.35, -12.375), Vector3.new(0.7, 5.7, 3.561), -4.691, 0, "" },
			{ "Collider_Rail", Vector3.new(13.763, 7.35, -12.375), Vector3.new(0.7, 5.7, 3.561), 4.691, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.314, 4.6, -10.625), Vector3.new(14.628, 0.8, 0.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.625, -5.35, -10.625), Vector3.new(0.75, 2.623, 0.25), 0, 0, "", 55.972 },
			{ "Collider_Hull", Vector3.new(-12.451, -3.85, -10.625), Vector3.new(0.75, 2.722, 0.25), 0, 0, "", 45.423 },
			{ "Collider_Hull", Vector3.new(-13.985, -1.9, -10.625), Vector3.new(0.75, 2.877, 0.25), 0, 0, "", 31.39 },
			{ "Collider_Hull", Vector3.new(-14.577, 1.7, -10.625), Vector3.new(0.75, 5.302, 0.25), 0, 0, "", -1.808 },
			{ "Collider_Hull", Vector3.new(7.314, 4.6, -10.625), Vector3.new(14.628, 0.8, 0.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.625, -5.35, -10.625), Vector3.new(0.75, 2.623, 0.25), 0, 0, "", -55.972 },
			{ "Collider_Hull", Vector3.new(12.451, -3.85, -10.625), Vector3.new(0.75, 2.722, 0.25), 0, 0, "", -45.423 },
			{ "Collider_Hull", Vector3.new(13.985, -1.9, -10.625), Vector3.new(0.75, 2.877, 0.25), 0, 0, "", -31.39 },
			{ "Collider_Hull", Vector3.new(14.577, 1.7, -10.625), Vector3.new(0.75, 5.302, 0.25), 0, 0, "", 1.808 },
			{ "Collider_Bilge", Vector3.new(-10.288, -0.9, -10.625), Vector3.new(0.6, 10.2, 0.25), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.288, -0.9, -10.625), Vector3.new(0.6, 10.2, 0.25), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -10.625), Vector3.new(19.376, 0.8, 0.25), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.902, 6.239, -10.625), Vector3.new(0.7, 3.477, 0.55), -2.726, 0, "" },
			{ "Collider_Rail", Vector3.new(13.902, 6.239, -10.625), Vector3.new(0.7, 3.477, 0.55), 2.726, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.692, 4.6, -6.625), Vector3.new(11.785, 0.8, 7.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.665, -5.35, -6.625), Vector3.new(0.75, 2.629, 7.75), 0, 0, "", 56.065 },
			{ "Collider_Hull", Vector3.new(-12.493, -3.85, -6.625), Vector3.new(0.75, 2.722, 7.75), 0, 0, "", 45.424 },
			{ "Collider_Hull", Vector3.new(-14.021, -1.9, -6.625), Vector3.new(0.75, 2.871, 7.75), 0, 0, "", 31.147 },
			{ "Collider_Hull", Vector3.new(-14.574, 1.7, -6.625), Vector3.new(0.75, 5.305, 7.75), 0, 0, "", -2.557 },
			{ "Collider_Hull", Vector3.new(8.692, 4.6, -6.625), Vector3.new(11.785, 0.8, 7.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.665, -5.35, -6.625), Vector3.new(0.75, 2.629, 7.75), 0, 0, "", -56.065 },
			{ "Collider_Hull", Vector3.new(12.493, -3.85, -6.625), Vector3.new(0.75, 2.722, 7.75), 0, 0, "", -45.424 },
			{ "Collider_Hull", Vector3.new(14.021, -1.9, -6.625), Vector3.new(0.75, 2.871, 7.75), 0, 0, "", -31.147 },
			{ "Collider_Hull", Vector3.new(14.574, 1.7, -6.625), Vector3.new(0.75, 5.305, 7.75), 0, 0, "", 2.557 },
			{ "Collider_Bilge", Vector3.new(-10.324, -0.9, -6.625), Vector3.new(0.6, 10.2, 7.75), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.324, -0.9, -6.625), Vector3.new(0.6, 10.2, 7.75), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -6.625), Vector3.new(19.447, 0.8, 7.75), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.903, 6.167, -6.625), Vector3.new(0.7, 3.334, 8.05), 0.081, 0, "" },
			{ "Collider_Rail", Vector3.new(13.903, 6.167, -6.625), Vector3.new(0.7, 3.334, 8.05), -0.081, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.642, 4.6, -1), Vector3.new(11.683, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.655, -5.35, -1), Vector3.new(0.75, 2.627, 3.5), 0, 0, "", 56.042 },
			{ "Collider_Hull", Vector3.new(-12.48, -3.85, -1), Vector3.new(0.75, 2.717, 3.5), 0, 0, "", 45.305 },
			{ "Collider_Hull", Vector3.new(-13.995, -1.9, -1), Vector3.new(0.75, 2.861, 3.5), 0, 0, "", 30.81 },
			{ "Collider_Hull", Vector3.new(-14.509, 1.7, -1), Vector3.new(0.75, 5.308, 3.5), 0, 0, "", -3.248 },
			{ "Collider_Hull", Vector3.new(8.642, 4.6, -1), Vector3.new(11.683, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.655, -5.35, -1), Vector3.new(0.75, 2.627, 3.5), 0, 0, "", -56.042 },
			{ "Collider_Hull", Vector3.new(12.48, -3.85, -1), Vector3.new(0.75, 2.717, 3.5), 0, 0, "", -45.305 },
			{ "Collider_Hull", Vector3.new(13.995, -1.9, -1), Vector3.new(0.75, 2.861, 3.5), 0, 0, "", -30.81 },
			{ "Collider_Hull", Vector3.new(14.509, 1.7, -1), Vector3.new(0.75, 5.308, 3.5), 0, 0, "", 3.248 },
			{ "Collider_Bilge", Vector3.new(-10.315, -0.9, -1), Vector3.new(0.6, 10.2, 3.5), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.315, -0.9, -1), Vector3.new(0.6, 10.2, 3.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, -1), Vector3.new(19.43, 0.8, 3.5), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.844, 7.35, -1), Vector3.new(0.7, 5.7, 3.802), 1.747, 0, "" },
			{ "Collider_Rail", Vector3.new(13.844, 7.35, -1), Vector3.new(0.7, 5.7, 3.802), -1.747, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.6, 4.6, 1.475), Vector3.new(11.6, 0.8, 1.45), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.589, -5.35, 1.475), Vector3.new(0.75, 2.618, 1.45), 0, 0, "", 55.883 },
			{ "Collider_Hull", Vector3.new(-12.403, -3.85, 1.475), Vector3.new(0.75, 2.71, 1.45), 0, 0, "", 45.136 },
			{ "Collider_Hull", Vector3.new(-13.909, -1.9, 1.475), Vector3.new(0.75, 2.858, 1.45), 0, 0, "", 30.67 },
			{ "Collider_Hull", Vector3.new(-14.422, 1.7, 1.475), Vector3.new(0.75, 5.308, 1.45), 0, 0, "", -3.207 },
			{ "Collider_Hull", Vector3.new(8.6, 4.6, 1.475), Vector3.new(11.6, 0.8, 1.45), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.589, -5.35, 1.475), Vector3.new(0.75, 2.618, 1.45), 0, 0, "", -55.883 },
			{ "Collider_Hull", Vector3.new(12.403, -3.85, 1.475), Vector3.new(0.75, 2.71, 1.45), 0, 0, "", -45.136 },
			{ "Collider_Hull", Vector3.new(13.909, -1.9, 1.475), Vector3.new(0.75, 2.858, 1.45), 0, 0, "", -30.67 },
			{ "Collider_Hull", Vector3.new(14.422, 1.7, 1.475), Vector3.new(0.75, 5.308, 1.45), 0, 0, "", 3.207 },
			{ "Collider_Bilge", Vector3.new(-10.255, -0.9, 1.475), Vector3.new(0.6, 10.2, 1.45), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.255, -0.9, 1.475), Vector3.new(0.6, 10.2, 1.45), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, 1.475), Vector3.new(19.31, 0.8, 1.45), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.761, 6.102, 1.475), Vector3.new(0.7, 3.204, 1.751), 2.347, 0, "" },
			{ "Collider_Rail", Vector3.new(13.761, 6.102, 1.475), Vector3.new(0.7, 3.204, 1.751), -2.347, 0, "" },
			{ "Collider_Hull", Vector3.new(-7.157, 4.6, 3.6), Vector3.new(14.315, 0.8, 2.8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-10.497, -5.35, 3.6), Vector3.new(0.75, 2.604, 2.8), 0, 0, "", 55.657 },
			{ "Collider_Hull", Vector3.new(-12.296, -3.85, 3.6), Vector3.new(0.75, 2.701, 2.8), 0, 0, "", 44.933 },
			{ "Collider_Hull", Vector3.new(-13.794, -1.9, 3.6), Vector3.new(0.75, 2.856, 2.8), 0, 0, "", 30.594 },
			{ "Collider_Hull", Vector3.new(-14.318, 1.7, 3.6), Vector3.new(0.75, 5.306, 2.8), 0, 0, "", -2.895 },
			{ "Collider_Hull", Vector3.new(7.157, 4.6, 3.6), Vector3.new(14.315, 0.8, 2.8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(10.497, -5.35, 3.6), Vector3.new(0.75, 2.604, 2.8), 0, 0, "", -55.657 },
			{ "Collider_Hull", Vector3.new(12.296, -3.85, 3.6), Vector3.new(0.75, 2.701, 2.8), 0, 0, "", -44.933 },
			{ "Collider_Hull", Vector3.new(13.794, -1.9, 3.6), Vector3.new(0.75, 2.856, 2.8), 0, 0, "", -30.594 },
			{ "Collider_Hull", Vector3.new(14.318, 1.7, 3.6), Vector3.new(0.75, 5.306, 2.8), 0, 0, "", 2.895 },
			{ "Collider_Bilge", Vector3.new(-10.17, -0.9, 3.6), Vector3.new(0.6, 10.2, 2.8), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(10.17, -0.9, 3.6), Vector3.new(0.6, 10.2, 2.8), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, 3.6), Vector3.new(19.141, 0.8, 2.8), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.661, 6.13, 3.6), Vector3.new(0.7, 3.26, 3.103), 2.861, 0, "" },
			{ "Collider_Rail", Vector3.new(13.661, 6.13, 3.6), Vector3.new(0.7, 3.26, 3.103), -2.861, 0, "" },
			{ "Collider_Hull", Vector3.new(-6.971, 4.6, 10.25), Vector3.new(13.942, 0.8, 10.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-9.859, -5.35, 10.25), Vector3.new(0.75, 2.576, 10.5), 0, 0, "", 55.171 },
			{ "Collider_Hull", Vector3.new(-11.638, -3.85, 10.25), Vector3.new(0.75, 2.697, 10.5), 0, 0, "", 44.825 },
			{ "Collider_Hull", Vector3.new(-13.153, -1.9, 10.25), Vector3.new(0.75, 2.876, 10.5), 0, 0, "", 31.354 },
			{ "Collider_Hull", Vector3.new(-13.808, 1.7, 10.25), Vector3.new(0.75, 5.3, 10.5), 0, 0, "", -0.343 },
			{ "Collider_Hull", Vector3.new(6.971, 4.6, 10.25), Vector3.new(13.942, 0.8, 10.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(9.859, -5.35, 10.25), Vector3.new(0.75, 2.576, 10.5), 0, 0, "", -55.171 },
			{ "Collider_Hull", Vector3.new(11.638, -3.85, 10.25), Vector3.new(0.75, 2.697, 10.5), 0, 0, "", -44.825 },
			{ "Collider_Hull", Vector3.new(13.153, -1.9, 10.25), Vector3.new(0.75, 2.876, 10.5), 0, 0, "", -31.354 },
			{ "Collider_Hull", Vector3.new(13.808, 1.7, 10.25), Vector3.new(0.75, 5.3, 10.5), 0, 0, "", 0.343 },
			{ "Collider_Bilge", Vector3.new(-9.55, -0.9, 10.25), Vector3.new(0.6, 10.2, 10.5), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(9.55, -0.9, 10.25), Vector3.new(0.6, 10.2, 10.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, 10.25), Vector3.new(17.9, 0.8, 10.5), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(-13.181, 6.36, 10.25), Vector3.new(0.7, 3.72, 10.832), 4.468, 0, "" },
			{ "Collider_Rail", Vector3.new(13.181, 6.36, 10.25), Vector3.new(0.7, 3.72, 10.832), -4.468, 0, "" },
			{ "Collider_Hull", Vector3.new(-6.76, 4.6, 16.75), Vector3.new(13.519, 0.8, 2.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(-8.744, -5.35, 16.75), Vector3.new(0.75, 2.648, 2.5), 0, 0, "", 56.388 },
			{ "Collider_Hull", Vector3.new(-10.63, -3.85, 16.75), Vector3.new(0.75, 2.787, 2.5), 0, 0, "", 46.887 },
			{ "Collider_Hull", Vector3.new(-12.293, -1.9, 16.75), Vector3.new(0.75, 2.969, 2.5), 0, 0, "", 34.47 },
			{ "Collider_Hull", Vector3.new(-13.196, 1.7, 16.75), Vector3.new(0.75, 5.309, 2.5), 0, 0, "", 3.393 },
			{ "Collider_Hull", Vector3.new(6.76, 4.6, 16.75), Vector3.new(13.519, 0.8, 2.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(8.744, -5.35, 16.75), Vector3.new(0.75, 2.648, 2.5), 0, 0, "", -56.388 },
			{ "Collider_Hull", Vector3.new(10.63, -3.85, 16.75), Vector3.new(0.75, 2.787, 2.5), 0, 0, "", -46.887 },
			{ "Collider_Hull", Vector3.new(12.293, -1.9, 16.75), Vector3.new(0.75, 2.969, 2.5), 0, 0, "", -34.47 },
			{ "Collider_Hull", Vector3.new(13.196, 1.7, 16.75), Vector3.new(0.75, 5.309, 2.5), 0, 0, "", -3.393 },
			{ "Collider_Bilge", Vector3.new(-8.391, -0.9, 16.75), Vector3.new(0.6, 10.2, 2.5), 0, 0, "" },
			{ "Collider_Bilge", Vector3.new(8.391, -0.9, 16.75), Vector3.new(0.6, 10.2, 2.5), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -6.4, 16.75), Vector3.new(15.582, 0.8, 2.5), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(-12.5, 8.6, 16.75), Vector3.new(0.7, 8.2, 2.812), 5.675, 0, "" },
			{ "Collider_Rail", Vector3.new(-12.336, 14.5, 16.75), Vector3.new(0.7, 3.2, 2.813), 5.823, 0, "" },
			{ "Collider_Cabin", Vector3.new(12.5, 8.6, 16.75), Vector3.new(0.7, 8.2, 2.812), -5.675, 0, "" },
			{ "Collider_Rail", Vector3.new(12.336, 14.5, 16.75), Vector3.new(0.7, 3.2, 2.813), -5.823, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 13.05, 16.5), Vector3.new(24.971, 0.7, 3), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, 18.829), Vector3.new(26.676, 6, 1.657), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -4.097, 18.818), Vector3.new(21.941, 6.195, 1.637), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(-12.288, 8.6, 18.835), Vector3.new(0.7, 8.2, 1.98), 5.967, 0, "" },
			{ "Collider_Rail", Vector3.new(-12.118, 14.5, 18.838), Vector3.new(0.7, 3.2, 1.985), 6.114, 0, "" },
			{ "Collider_Cabin", Vector3.new(12.288, 8.6, 18.835), Vector3.new(0.7, 8.2, 1.98), -5.967, 0, "" },
			{ "Collider_Rail", Vector3.new(12.118, 14.5, 18.838), Vector3.new(0.7, 3.2, 1.985), -6.114, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 13.05, 18.838), Vector3.new(24.537, 0.7, 1.675), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, 22.15), Vector3.new(26.111, 6, 4.986), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -3.651, 21.857), Vector3.new(18.055, 5.302, 4.44), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(-11.956, 8.6, 22.343), Vector3.new(0.7, 8.2, 5.668), 5.233, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.777, 14.5, 22.404), Vector3.new(0.7, 3.2, 5.782), 5.275, 0, "" },
			{ "Collider_Cabin", Vector3.new(11.956, 8.6, 22.343), Vector3.new(0.7, 8.2, 5.668), -5.233, 0, "" },
			{ "Collider_Rail", Vector3.new(11.777, 14.5, 22.404), Vector3.new(0.7, 3.2, 5.782), -5.275, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 13.05, 22.404), Vector3.new(23.853, 0.7, 5.458), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, 27.361), Vector3.new(25.205, 6, 5.436), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2.952, 26.379), Vector3.new(12.029, 3.904, 4.605), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(-11.434, 8.6, 28.008), Vector3.new(0.7, 8.2, 6.309), 5.3, 0, "" },
			{ "Collider_Rail", Vector3.new(-11.238, 14.5, 28.211), Vector3.new(0.7, 3.2, 6.483), 5.322, 0, "" },
			{ "Collider_Cabin", Vector3.new(11.434, 8.6, 28.008), Vector3.new(0.7, 8.2, 6.309), -5.3, 0, "" },
			{ "Collider_Rail", Vector3.new(11.238, 14.5, 28.211), Vector3.new(0.7, 3.2, 6.483), -5.322, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 13.05, 28.211), Vector3.new(22.776, 0.7, 6.156), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, 2, 32.94), Vector3.new(21.484, 6, 5.721), 0, 0, "" },
			{ "Collider_Hull", Vector3.new(0, -2, 31.036), Vector3.new(1.809, 2, 4.709), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(-9.635, 8.6, 34.193), Vector3.new(0.7, 8.2, 7.375), 25.475, 0, "" },
			{ "Collider_Rail", Vector3.new(-9.46, 14.5, 34.588), Vector3.new(0.7, 3.2, 7.54), 24.328, 0, "" },
			{ "Collider_Cabin", Vector3.new(9.635, 8.6, 34.193), Vector3.new(0.7, 8.2, 7.375), -25.475, 0, "" },
			{ "Collider_Rail", Vector3.new(9.46, 14.5, 34.588), Vector3.new(0.7, 3.2, 7.54), -24.328, 0, "" },
			{ "Collider_Roof", Vector3.new(0, 13.05, 34.588), Vector3.new(19.22, 0.7, 6.597), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(0, 14.5, 37.636), Vector3.new(16.238, 3.2, 0.5), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(0, 14.5, 15.15), Vector3.new(17.4, 3.2, 0.5), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(0, 8.6, 37.037), Vector3.new(16.827, 8.2, 0.7), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(-7.962, 8.6, 15.75), Vector3.new(9.924, 8.2, 0.5), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(7.962, 8.6, 15.75), Vector3.new(9.924, 8.2, 0.5), 0, 0, "" },
			{ "Collider_Cabin", Vector3.new(0, 12.05, 15.75), Vector3.new(6, 1.3, 0.5), 0, 0, "" },
			{ "Collider_Furniture", Vector3.new(-6.2, 6.365, 24.7), Vector3.new(4.2, 2.73, 6.2), 0, 0, "" },
			{ "Collider_Furniture", Vector3.new(9.2, 5.935, 24.7), Vector3.new(3.6, 1.87, 7.4), 0, 0, "" },
			{ "Collider_Stairs", Vector3.new(-10.45, 9.2, 10.5), Vector3.new(3.5, 8.4, 9), 0, 0, "WedgePart" },
			{ "Collider_Rail", Vector3.new(-8.7, 12.45, 11.625), Vector3.new(0.4, 1, 9.233), 0, -43.025, "" },
			{ "Collider_Rail", Vector3.new(-12.2, 11.4, 10.5), Vector3.new(0.4, 1, 12.311), 0, -43.025, "" },
			{ "Collider_Stairs", Vector3.new(10.45, 9.2, 10.5), Vector3.new(3.5, 8.4, 9), 0, 0, "WedgePart" },
			{ "Collider_Rail", Vector3.new(8.7, 12.45, 11.625), Vector3.new(0.4, 1, 9.233), 0, -43.025, "" },
			{ "Collider_Rail", Vector3.new(12.2, 11.4, 10.5), Vector3.new(0.4, 1, 12.311), 0, -43.025, "" },
			{ "Collider_Stairs", Vector3.new(0, -0.727, -3.954), Vector3.new(5.2, 0.6, 16.801), 0, -40.897, "" },
			{ "Collider_Rail", Vector3.new(-3.15, 6.325, -4.5), Vector3.new(0.5, 2.65, 13.4), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(3.15, 6.325, -4.5), Vector3.new(0.5, 2.65, 13.4), 0, 0, "" },
			{ "Collider_Rail", Vector3.new(0, 6.25, -10.95), Vector3.new(5.8, 2.5, 0.5), 0, 0, "" },
			{ "Collider_Mast", Vector3.new(0, 20, -19), Vector3.new(30, 2.627, 2.627), 0, 0, "Cylinder" },
			{ "Collider_Mast", Vector3.new(0, 20, 6), Vector3.new(30, 2.627, 2.627), 0, 0, "Cylinder" },
			{ "Collider_Helm", Vector3.new(0, 15.15, 20.1), Vector3.new(1.4, 3.5, 1), 0, 0, "" },
			{ "Ladder", Vector3.new(-10.74, 1.2, -29.9), Vector3.new(2, 10, 2), 0, 0, "TrussPart" },
		},
	},
}
-- </DATA>

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local IRON_TINT = Color3.fromRGB(215, 196, 176) -- menahan pantulan biru langit pada besi
local LAMP = Color3.fromRGB(255, 190, 120)
local HOLD_LAMP = Color3.fromRGB(255, 196, 138)
local HOLD_BRIGHTNESS = 0.9 -- hanya di mode Edit; di game memakai ShipsConfig.LowerDeckLamp.Brightness
local HOLD_GLOW = Color3.fromRGB(255, 176, 92)
local GLOOM = Color3.fromRGB(14, 11, 9)
local GLOOM_Y = -0.6 -- sedikit di atas puncak ombak yang menembus lambung
local CAMERA_WALLS = { Collider_Cabin = true, Collider_Roof = true, Collider_Hull = true }

local function block(name: string, size: Vector3, cframe: CFrame, parent: Instance, className: string?): BasePart
	local part =
		Instance.new(if className and className ~= "" and className ~= "Cylinder" then className else "Part") :: BasePart
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Transparency = 1
	part.CastShadow = false
	part.CanTouch = false
	part.Massless = true
	part.Anchored = false
	part.Parent = parent
	return part
end

local function model(name: string, parent: Instance?): Model
	local result = Instance.new("Model")
	result.Name = name
	result.Parent = parent
	return result
end

local function attachment(name: string, cframe: CFrame, parent: BasePart): Attachment
	local point = Instance.new("Attachment")
	point.Name = name
	point.CFrame = parent.CFrame:ToObjectSpace(cframe)
	point.Parent = parent
	return point
end

local function build(shipId: string, data: any, kit: Instance): Model
	local function mesh(name: string, origin: CFrame, parent: Instance, rename: string?)
		local part = assert(kit:FindFirstChild(name, true), name):Clone() :: MeshPart
		part.Name = rename or name
		part.CFrame = origin * CFrame.new(data.Centers[name]) * FLIP
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.Massless = true
		part.Anchored = false
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		if surface then
			surface.MetalnessMap = "" -- importir mengisinya putih
			if name:match("_ShipTrim$") and not name:match("^Sail") then
				surface.Color = IRON_TINT
			end
		end
		if name == "Sail_ShipTrim" then
			part.CastShadow = false -- kain tipis membayangi dirinya sendiri
		end
		part.Parent = parent
	end

	local ship = model(shipId)
	ship:SetAttribute("ShipId", shipId)
	local hull = block("Hull", data.HullSize, CFrame.identity, ship)
	hull.CanCollide = false
	hull.Massless = false
	ship.PrimaryPart = hull
	local helmSlot, sailSlot = CFrame.new(data.Helm), CFrame.new(data.Sail)
	attachment("BowProbe", CFrame.new(data.BowProbe), hull)
	attachment("PushPort", CFrame.new(data.Push * Vector3.new(-1, 1, 1)), hull)
	attachment("PushStarboard", CFrame.new(data.Push), hull)
	attachment("HelmSlot", helmSlot, hull)
	attachment("SailSlot", sailSlot, hull)
	attachment("FigureheadSlot", CFrame.new(data.Figurehead), hull)
	attachment("Nameplate", CFrame.new(data.Nameplate) * FLIP, hull)

	local deck = block("Deck", Vector3.new(16, 1, 8), CFrame.new(0, data.Deck - 0.5, -14), ship)
	deck.CanCollide = false -- hanya penanda; pijakannya Collider_Hull
	for index, spot in data.Spawns do
		attachment(`DeckSpawn{index}`, CFrame.new(spot), deck)
	end

	local body = model("HullModel", ship)
	for _, name in
		{ "Hull_Wood", "Hull_Metal", "Hull_ShipTrim", "HoldRoom_Wood", "HoldRoom_Metal", "HoldRoom_ShipTrim" }
	do
		mesh(name, CFrame.identity, body)
	end
	local helm = model("Helm", ship)
	mesh("HelmBase_Wood", helmSlot, helm)
	mesh("HelmWheel_Wood", helmSlot, helm, "Wheel")
	-- Semua layar (dua tiang, side sail, back sail) berganti bersama sebagai satu Sail.
	local sail = model("Sail", ship)
	for _, name in { "Sail_Wood", "Sail_Metal", "Sail_ShipTrim" } do
		mesh(name, sailSlot, sail)
	end
	for index, position in data.Barrels do
		local spot = CFrame.new(position)
		attachment(`BarrelSlot{index}`, spot, hull)
		local barrel = model("Barrel", ship)
		local upright = spot * CFrame.Angles(0, 0, math.rad(90));
		(block("StorageBarrel", Vector3.new(3.6, 2.7, 2.7), upright, barrel) :: Part).Shape = Enum.PartType.Cylinder
		mesh("Barrel_Wood", spot, barrel)
		mesh("Barrel_Metal", spot, barrel)
	end
	for _, lamp in data.Lights do
		local light = Instance.new("PointLight")
		local below = lamp.Name:match("^Hold") ~= nil
		light.Color = if below then HOLD_LAMP else LAMP
		light.Range = lamp.Range
		light.Brightness = if below then HOLD_BRIGHTNESS else 1.2
		light.Shadows = false
		light.Parent = attachment(lamp.Name, CFrame.new(lamp.Position), hull)
		if below then
			CollectionService:AddTag(light, "HoldLamp")
			local glass = Vector3.new(0.78, 1.16, 0.78) * lamp.Glow
			local glow = block("HoldGlow", glass, CFrame.new(lamp.Position), body)
			glow.Material = Enum.Material.Neon
			glow.Color = HOLD_GLOW
			glow.Transparency = 0
			glow.CanCollide, glow.CanQuery = false, false
		end
	end
	local seat = block("HelmSeat", Vector3.new(2, 1, 2), helmSlot * CFrame.new(0, 0.5, 3), ship, "Seat")
	seat.CanCollide = false
	for index, position in data.Cannons do
		local side = math.sign(position.X)
		attachment(`CannonSlot{index}`, CFrame.new(position) * CFrame.Angles(0, side * math.rad(-90), 0), hull)
	end

	local folder = Instance.new("Folder")
	folder.Name = "Colliders"
	folder.Parent = ship
	for _, item in data.Colliders do
		local turn = CFrame.Angles(0, math.rad(item[4]), 0)
			* CFrame.Angles(math.rad(item[5]), 0, math.rad(item[7] or 0))
		local part = block(item[1], item[3], CFrame.new(item[2]) * turn, folder, item[6])
		if item[6] == "Cylinder" then
			(part :: Part).Shape = Enum.PartType.Cylinder
			part.CFrame *= CFrame.Angles(0, 0, math.rad(90))
		end
		if part.Name == "Collider_Bilge" then
			part.CanQuery = false -- hanya menahan kaki; sinar kamera, tambalan, & AI menembusnya
		end
		if CAMERA_WALLS[part.Name] then
			CollectionService:AddTag(part, "CameraWall")
		end
	end

	-- Anak langsung Model kapal: HoldController memakai induknya sebagai saringan raycast kamera.
	local low, high = data.Hold.Low, data.Hold.High
	local middle, size = (low + high) / 2, high - low
	local hold = block("Hold", size, CFrame.new(middle), ship)
	-- Ruangnya menyempit ke haluan & buritan, dan lantainya panggung di kedua ujung (dibaca ShipHolds).
	local widths = {}
	for index, point in data.HalfWidths do
		widths[index] = NumberSequenceKeypoint.new(point[1], point[2])
	end
	hold:SetAttribute("HalfWidths", NumberSequence.new(widths))
	hold:SetAttribute("FloorRise", data.Hold.Rise)
	hold:SetAttribute("FlatFloor", NumberRange.new(data.Hold.FlatFrom - middle.Z, data.Hold.FlatTo - middle.Z))
	hold.CanCollide, hold.CanQuery = false, false
	CollectionService:AddTag(hold, "ShipHold")
	local function gloom(size: Vector3, cframe: CFrame, className: string?)
		local part = block("HoldGloom", size, cframe, ship, className)
		part.Transparency = 0
		part.Color = GLOOM
		part.CanCollide, part.CanQuery = false, false
		CollectionService:AddTag(part, "HoldGloom")
	end
	for _, strip in data.Gloom do
		-- Trapesium = balok tengah + dua baji rebah, supaya tepinya tidak menembus lambung.
		local first, last, from, to = strip[1], strip[2], strip[3], strip[4]
		local narrow, extra, z = math.min(first, last), math.abs(last - first), (from + to) / 2
		gloom(Vector3.new(narrow * 2, 0.1, to - from), CFrame.new(0, GLOOM_Y, z))
		if extra > 0.05 then
			local wide = Vector3.zAxis * (if last > first then 1 else -1)
			for _, side in { Vector3.xAxis, -Vector3.xAxis } do
				local position = side * (narrow + extra / 2) + Vector3.new(0, GLOOM_Y, z)
				local cframe = CFrame.fromMatrix(position, side:Cross(wide), side, wide)
				gloom(Vector3.new(0.1, extra, to - from), cframe, "WedgePart")
			end
		end
	end

	for _, part in ship:GetDescendants() do
		if part:IsA("BasePart") and part ~= hull then
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = hull
			weld.Part1 = part
			weld.Parent = part
		end
	end
	return ship
end

local ships = ServerStorage.Assets.Ships
for shipId, data in SHIPS do
	local kit = workspace:FindFirstChild(`{shipId}Kit`)
	if kit then
		local ship = build(shipId, data, kit)
		local old = ships:FindFirstChild(shipId)
		if old then
			old:Destroy()
		end
		ship.Parent = ships
		kit:Destroy()
	end
end
ChangeHistoryService:SetWaypoint("Pasang kapal berdek bawah")
