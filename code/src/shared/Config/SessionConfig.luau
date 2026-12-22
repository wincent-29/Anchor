--!strict
-- Sesi kru Lobby -> Main Game (data sesi tepercaya di MemoryStore, bukan dari TeleportData klien).

return {
	LobbyPlaceId = 98497258283953, -- Place 1 "Lobby" (tujuan kembali / tolak pemain tanpa sesi)

	MemoryMapName = "CrewSessions_v1", -- MemoryStore HashMap; key = SessionId (= TeleportOptions.ReservedServerId)
	SessionTtl = 6 * 60 * 60, -- detik; cukup untuk sesi terpanjang + rejoin
	StoreAttempts = 3, -- percobaan baca/tulis MemoryStore
	StoreRetryDelay = 1, -- detik

	-- Waktu tunggu sebelum pemain tanpa sesi valid dikembalikan ke Lobby (agar pesan sempat terbaca).
	RejectDelay = 3,
	RejectTimeout = 20, -- detik; teleport ke Lobby tidak kunjung jalan = kick

	-- Keberangkatan (Set Sail): percobaan ulang selalu menuju server yang sama.
	Departure = {
		Attempts = 4, -- percobaan teleport per pemain sebelum dianggap tertinggal
		RetryDelay = 2, -- detik
		FloodedDelay = 15, -- detik; jeda bila Roblox membatasi karena terlalu sering
		Timeout = 45, -- detik sejak percobaan terakhir; lewat dari ini kembali ke Staging
		CheckInterval = 0.5, -- detik
	},

	-- KHUSUS STUDIO: sesi palsu bila Main Game dibuka langsung (bukan lewat Set Sail). Semua pemain = anggota.
	StudioTestSession = {
		Mode = "Easy",
	},
}
