--!strict
-- Pengaturan Place 1 (Lobby).

return {
	MaxPlayers = 15,

	-- Plot Showcase di tiap boat slip (papan statistik + mannequin avatar pemilik). *(AI)*
	Showcase = {
		MannequinEnabled = true,
		MannequinLoadAttempts = 3, -- CreateHumanoidModelFromUserIdAsync bisa gagal sesaat
		BoardRefreshDelay = 1, -- detik; perubahan profil beruntun digabung jadi 1 refresh papan
	},
}
