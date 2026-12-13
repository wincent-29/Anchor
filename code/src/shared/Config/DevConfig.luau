--!strict
-- Panel developer (hanya hidup di Roblox Studio). Batas & nilai awal alat uji.

return {
	FlySpeed = { Default = 80, Min = 5, Max = 600 }, -- studs/dtk
	WalkSpeed = { Default = 16, Min = 5, Max = 200 }, -- studs/dtk
	ItemAmount = { Default = 10, Min = 1, Max = 5000 }, -- dipotong sesuai ruang Bag / stok kapal

	GoldAmount = { Default = 500, Min = 1, Max = 100000 },

	HullDamageMax = 1000,

	FlyMaxForce = 1e6, -- cukup mengalahkan gravitasi & kontrol jalan Humanoid

	-- Pencarian laut kosong untuk memanggil kapal.
	ShipSearch = {
		Step = 15, -- jarak antar cincin pencarian (studs)
		MaxDistance = 400,
		Directions = 16, -- titik per cincin
		Clearance = 12, -- jarak aman lambung ke daratan (studs)
	},

	TeleportHeight = 5, -- tinggi badan pemain di atas pijakan saat teleport (studs)
	InfoInterval = 0.25, -- detik antar pembaruan teks info
}
