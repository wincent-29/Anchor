--!strict
-- Angka balancing lintas sistem (lihat vault/Architecture/Config_Design.md).

return {
	MerchantResetInterval = 300, -- detik reset stok Merchant Fort
	MaxDDAAdjustment = 0.10, -- maksimal buff/nerf Dynamic Difficulty (10%)
	AggressiveWaveProximityRadius = 80, -- studs dari kapal (default sementara)
	CannonZones = {
		NormalMin = 0.5,
		NormalMax = 1.0,
		PerfectMin = 1.1,
		PerfectMax = 1.3,
	},
}
