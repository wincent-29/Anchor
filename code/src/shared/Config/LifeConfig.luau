--!strict
-- Tumbang (Downed), revive, mati, dan respawn pemain. Harga Instant Revive ada di EconomyAndBuffsConfig.

local Player = require(script.Parent.Balancing.Player)

return {
	DownedDuration = Player.DownedDuration,
	RespawnDuration = Player.RespawnDuration,
	DownedWalkSpeed = Player.DownedWalkSpeed,
	DownedHealth = 1, -- HP yang tampil selama tumbang

	Revive = {
		HoldDuration = Player.Revive.HoldDuration,
		ActivationDistance = 5.5, -- studs
		AiReach = 4, -- kru AI menolong dari sedekat ini (studs)
		HealthRatio = Player.Revive.HealthRatio,
		ProtectSeconds = Player.Revive.ProtectSeconds,
		-- Timer habis saat teman masih menahan tombol: pemain tidak mati sampai tahanan itu selesai, ditambah
		-- toleransi latensi ini (detik).
		HoldGrace = 0.5,
	},

	TickInterval = 0.1, -- detik antar pengecekan timer
	GiveUpConfirmSeconds = 3, -- tombol Give Up harus ditekan sekali lagi dalam waktu ini
	MarkerDistance = 400, -- penanda teman yang tumbang terlihat sejauh ini (studs)
}
