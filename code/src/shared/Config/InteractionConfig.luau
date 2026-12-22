--!strict
-- Aturan umum aksi pemain di Main Game: toleransi jarak server & batas spam Remote.
-- Jarak tombol tiap benda tetap di Config benda itu (ActivationDistance).

export type RateLimit = { Burst: number, PerSecond: number }

return {
	-- Studs tambahan yang diterima server di atas jarak tombol: pemain & kapal bergerak, jadi posisi di klien dan
	-- server sedikit berbeda.
	DistanceTolerance = 6,
	PromptMargin = 3, -- tombol panel muncul sedikit lebih dekat dari batas validasi server (studs)

	-- Token bucket per pemain untuk tiap RemoteFunction (Server/ActionServer).
	RateLimits = {
		InventoryAction = { Burst = 12, PerSecond = 8 },
		CombatAction = { Burst = 10, PerSecond = 6 },
		CrewAiAction = { Burst = 6, PerSecond = 3 },
		LifeAction = { Burst = 4, PerSecond = 2 },
	} :: { [string]: RateLimit },
}
