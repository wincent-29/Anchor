--!strict
-- Aturan umum aksi pemain di Main Game: toleransi jarak server & batas spam Remote.
-- Jarak tombol tiap benda tetap di Config benda itu (ActivationDistance).

export type RateLimit = { Burst: number, PerSecond: number }

return {
	-- Studs tambahan yang diterima server di atas jarak tombol: pemain & kapal bergerak, jadi posisi di klien dan
	-- server sedikit berbeda.
	DistanceTolerance = 6,

	-- Satu tombol untuk semua aksi benda: hanya prompt terdekat yang terlihat di layar yang aktif (PromptFocusController).
	Focus = {
		Interval = 0.1, -- dtk antar pemilihan
		Stickiness = 0.75, -- studs; prompt lain harus sedekat ini lebih dekat untuk merebut
		-- Nama prompt -> prioritas (kosong = 0). Lebih tinggi menang walau lebih jauh.
		Priority = {
			RevivePrompt = 1, -- menolong teman tidak boleh kalah oleh barang di sekitarnya
			OrderPrompt = -1, -- kru AI mengikuti pemain, jadi mengalah pada semua benda
		} :: { [string]: number },
	},

	-- Token bucket per pemain untuk tiap RemoteFunction (Server/ActionServer).
	RateLimits = {
		InventoryAction = { Burst = 12, PerSecond = 8 },
		CombatAction = { Burst = 10, PerSecond = 6 },
		CrewAiAction = { Burst = 6, PerSecond = 3 },
		ShipOrder = { Burst = 6, PerSecond = 3 },
		LifeAction = { Burst = 4, PerSecond = 2 },
	} :: { [string]: RateLimit },
}
