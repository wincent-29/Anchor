--!strict
-- Panel developer: siapa yang boleh memakainya, serta batas & nilai awal alat uji.

return {
	-- Akun yang boleh memakai panel DEV di Team Test dan server live. Di Studio biasa semua pemain boleh.
	AllowedUserIds = {
		4997513896, -- BoiledSwan
		1043733567, -- ratdeathzx
	},

	-- Alat uji yang langsung menyala saat pemain berizin masuk (tetap bisa dimatikan di panel).
	OnByDefault = { FreeResources = true, GodMode = true, NoCooldown = true },
	-- Jumlah yang dianggap dimiliki selama "Full Resource" menyala (angka ini juga yang tampil di layar).
	Unlimited = { Resource = 999, Gold = 999999 },

	FlySpeed = { Default = 80, Min = 5, Max = 600 }, -- studs/dtk
	WalkSpeed = { Default = 16, Min = 5, Max = 200 }, -- studs/dtk
	ItemAmount = { Default = 10, Min = 1, Max = 5000 }, -- dipotong sesuai ruang Bag / stok kapal

	CrewSize = { Default = 4, Min = 1, Max = 8 }, -- ukuran kru pura-pura untuk mencoba Multiplayer Scaling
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

	TestShipDistance = 90, -- kapal uji muncul sejauh ini di depan kapal kru (studs)

	-- Tombol "Fleet Battle Test".
	FleetBattle = {
		Supplies = 40, -- Wood & Cannonball masing-masing
		Crew = 2, -- kru AI di kapal sampai sebanyak ini
		Enemies = { "PirateSloop", "SkeletonSloop", "DrownedSloop" } :: { string },
	},

	QuestSailDistance = 260, -- kapal mulai sejauh ini dari tepi pulau saat memilih pulau di ISLAND QUESTS (studs)
	FortRaiderDistance = 420, -- kapal uji RaidFortress muncul sejauh ini dari pusat Fortress (studs)
	TeleportHeight = 5, -- tinggi badan pemain di atas pijakan saat teleport (studs)
	InfoInterval = 0.25, -- detik antar pembaruan teks info
}
