--!strict
-- Penyimpanan data pemain (DataStore). Dipakai server; klien tidak punya akses DataStore.

return {
	StoreName = "PlayerData_v1",
	KeyPrefix = "User_", -- key = "User_<UserId>" (pola wajib agar RTBF otomatis Roblox bisa menghapus data)
	SchemaVersion = 3, -- v2: Stats per mode + total (Plot Showcase) | v3: Classes (Owned, Equipped)
	MaxStatValue = 1e12, -- batas atas tiap angka statistik (cegah overflow)

	AutosaveInterval = 120, -- detik; autosave juga memperbarui session lock
	LockStaleAfter = 600, -- detik; lock lebih tua dari ini dianggap milik server yang crash
	LoadMaxAttempts = 10, -- percobaan load saat profil masih dikunci server lain (misal saat teleport)
	LoadRetryDelay = 3, -- detik antar percobaan load
	SaveMaxAttempts = 3,
	SaveRetryDelay = 2,
	StatPushInterval = 5, -- detik; perubahan statistik dikirim ke klien paling sering sekian
}
