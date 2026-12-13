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
}
