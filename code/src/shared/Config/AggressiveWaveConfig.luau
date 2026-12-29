--!strict
-- Aggressive Wave (vault Design/Entities_and_AI bagian 2.1). Waktu aman dulu, lalu diundi berkala sampai wave datang;
-- kekuatannya dihitung dari kemampuan tempur kru & Game Mode. Angka Trigger dari user, sisanya *(AI)*.

local Waves = require(script.Parent.Balancing.Waves)

export type ModeStrength = {
	Baseline: { [number]: number }, -- kekuatan dasar per layer (layer tanpa angka memakai layer di bawahnya)
	SupplyInfluence: number, -- 0..1 seberapa besar persediaan kru mengubah kekuatan (Hard & Extreme kecil)
	Min: number,
	Max: number,
}

return {
	ProximityRadius = Waves.ProximityRadius,
	UpdateInterval = 0.5, -- dtk antar pengecekan

	Trigger = Waves.Trigger,

	MinLayer = Waves.MinLayer,

	Strength = Waves.Strength,

	-- ===== 3. Serangan =====
	ShipId = "RaiderSloop", -- EnemiesConfig.Ships
	WarningSeconds = Waves.WarningSeconds,
	RetryDelay = Waves.RetryDelay,
	Spawn = {
		Distances = { 360, 300, 420 } :: { number }, -- jarak dari kapal pemain (studs)
		-- Sudut dari arah Fortress: depan dulu, baru samping, lalu belakang.
		AnglesDegrees = { 0, 22, -22, 44, -44, 66, -66, 90, -90, 120, -120, 150, -150, 180 } :: { number },
		ShipSpacing = 50, -- jarak minimum antar kapal wave (studs)
	},
	FortressShare = Waves.FortressShare,
	MaxSeconds = Waves.MaxSeconds,
	RetreatSeconds = 12, -- kapal yang mundur berlayar menjauh selama ini lalu hilang
}
