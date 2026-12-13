--!strict
-- Tumbang (Downed), revive, mati, dan respawn pemain. Harga Instant Revive ada di EconomyAndBuffsConfig.

return {
	DownedDuration = 30, -- detik sebelum pemain tumbang mati
	RespawnDuration = 40, -- detik tunggu respawn setelah mati
	DownedWalkSpeed = 4, -- merayap pelan ke arah teman (studs/dtk); 0 = diam di tempat *(AI)*
	DownedHealth = 1, -- HP yang tampil selama tumbang

	Revive = {
		HoldDuration = 4, -- detik menahan tombol *(AI)*
		ActivationDistance = 8, -- studs
		Key = Enum.KeyCode.H, -- tombol sendiri supaya tidak berebut dengan prompt lain (E, R)
		HealthRatio = 0.5, -- bagian dari HP maksimum setelah bangkit *(AI)*
		ProtectSeconds = 2, -- kebal sebentar setelah bangkit *(AI)*
		-- Timer habis saat teman masih menahan tombol: pemain tidak mati sampai tahanan itu selesai, ditambah
		-- toleransi latensi ini (detik).
		HoldGrace = 0.5,
	},

	TickInterval = 0.1, -- detik antar pengecekan timer
	GiveUpConfirmSeconds = 3, -- tombol Give Up harus ditekan sekali lagi dalam waktu ini
	MarkerDistance = 400, -- penanda teman yang tumbang terlihat sejauh ini (studs)
}
