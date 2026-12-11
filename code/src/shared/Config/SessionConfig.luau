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

	-- KHUSUS STUDIO: sesi palsu agar Main Game bisa diuji langsung tanpa teleport. Semua pemain = anggota.
	StudioTestSession = {
		Mode = "Easy",
	},
}
