--!strict
-- Hosting / Crew di Lobby (Play Menu, Join, Invite, Ask to Join, Start -> teleport ke Main Game).

return {
	-- PlaceId Place 2 (Main Game) di universe yang sama. 0 = belum dibuat; Start akan ditolak dengan pesan jelas.
	MainGamePlaceId = 0,

	-- Kapasitas kru sementara sampai sistem Hull ada (desain: kapasitas mengikuti komponen Hull).
	DefaultMaxPlayers = 4,
	MinMaxPlayers = 1,
	AbsoluteMaxPlayers = 8, -- batas atas keras untuk validasi (Hull terbesar tidak boleh melebihi ini)

	Visibilities = { "Public", "Friends", "InviteOnly" },
	DefaultVisibility = "Public",
	DefaultMode = "Easy",

	InviteExpiry = 60, -- detik undangan berlaku
	JoinRequestExpiry = 60, -- detik permintaan Ask to Join berlaku
	InviteCooldown = 5, -- detik jeda kirim undangan ke pemain yang sama
	AskToJoinCooldown = 10, -- detik jeda Ask to Join ke kru yang sama (anti-spam)

	-- Rate limit semua aksi crew dari klien (token bucket).
	ActionBurst = 6,
	ActionRefillPerSecond = 2,
}
