--!strict
-- Pengaturan Place 1 (Lobby).

return {
	MaxPlayers = 16, -- 1 pemain = 1 plot Fishbone Dock (samakan dengan batas server di Creator Dashboard)

	-- Plot Showcase di tiap boat slip (papan statistik + mannequin avatar pemilik). *(AI)*
	Showcase = {
		MannequinEnabled = true,
		MannequinLoadAttempts = 3, -- CreateHumanoidModelFromUserIdAsync bisa gagal sesaat
		BoardRefreshDelay = 1, -- detik; perubahan profil beruntun digabung jadi 1 refresh papan
	},

	-- Sprint (Design Backlog LB-20): jarak dermaga & pulau terasa jauh. Kecepatan jalan biasa = StarterPlayer.
	-- PC: tahan Shift kiri; gamepad: tekan L3; HP: tombol SprintButton (nyala/mati). *(AI)*
	Sprint = {
		Speed = 26, -- studs/dtk saat lari (jalan biasa 16)
		FieldOfView = 70, -- FOV kamera normal (bawaan Roblox)
		SprintFieldOfView = 78, -- FOV saat lari & bergerak; sedikit melebar agar terasa cepat
		FovTweenTime = 0.35, -- detik
		ButtonGap = 10, -- jarak tombol HP ke kiri tombol Jump bawaan (px)
		ShiftLockKeys = "LeftControl,RightControl", -- Shift dipakai lari, jadi Shift Lock pindah ke Ctrl
	},
}
