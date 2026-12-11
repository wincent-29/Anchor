--!strict
-- Angka balancing lintas sistem (lihat vault/Architecture/Config_Design.md).

return {
	IncapacitateDuration = 30, -- detik sebelum pemain incapacitate mati
	RespawnDuration = 40, -- detik tunggu respawn setelah mati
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
