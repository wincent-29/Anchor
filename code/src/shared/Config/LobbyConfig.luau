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

	-- Dinding tak terlihat supaya pemain tidak masuk ke air (LobbyBorderService).
	Border = {
		FolderName = "LobbyBorder", -- folder di Workspace; kamera Lobby mengabaikan isinya
		-- Persegi daratan yang boleh diinjak (sudut ke sudut, posisi dunia). Yang bersentuhan otomatis menyatu.
		-- Dermaga tidak perlu ditulis: dibaca langsung dari lantainya.
		Land = {
			{ From = Vector3.new(-130, 0, -60), To = Vector3.new(130, 0, 186) }, -- pulau
			{ From = Vector3.new(-102, 0, -76.5), To = Vector3.new(102, 0, -60) }, -- tepi pelabuhan
			{ From = Vector3.new(-21, 0, -105), To = Vector3.new(21, 0, -76.5) }, -- panggung tinggi di tengah
		},
		-- Pagar rendah tambahan; Y ikut dipakai. Ini menutup kolong panggung tinggi.
		Fences = {
			{ From = Vector3.new(-21, -10, -77.5), To = Vector3.new(21, 11.5, -76.5) },
		},
		Thickness = 1, -- tebal dinding (studs)
		BottomY = -10,
		TopY = 120, -- di atas puncak bukit (±64) supaya tidak bisa dilompati
		ShipWallHeight = 32, -- tinggi dinding kapal dari pangkal pagar
		GateDistance = 5.45, -- sisi dalam pagar kapal dari garis tengah kapal, di papan titian
		DockSpotDistance = 12, -- dari garis tengah kapal ke tengah cabang dermaga
		BowOverhang = 3, -- haluan kapal menonjol sejauh ini dari slip (studs)
		StandHeight = 4, -- tinggi karakter dari lantai saat dipindahkan
		WaterY = 1.5, -- badan karakter di bawah ini dianggap di air
		CheckInterval = 0.25, -- detik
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
