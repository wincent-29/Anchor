--!strict
-- Hosting / Crew di Lobby (Play Menu, Join, Invite, Ask to Join, Start -> Staging di kapal host -> Set Sail ke Main Game).

return {
	-- PlaceId Place 2 (Main Game) di universe yang sama. 0 = belum dibuat; Start akan ditolak dengan pesan jelas.
	MainGamePlaceId = 119005176932345, -- Place 2 "Game" di universe 9933626870

	-- Kapasitas kru sementara sampai sistem Hull ada (desain: kapasitas mengikuti komponen Hull).
	DefaultMaxPlayers = 2, -- Starter Hull = 2 pemain + 1 kru AI (keputusan user 2027-01-01)
	MinMaxPlayers = 1,
	AbsoluteMaxPlayers = 8, -- batas atas keras untuk validasi (Hull terbesar tidak boleh melebihi ini)

	-- Berth khusus AI dari Hull *(AI)*: sementara sampai sistem Hull & Ship Crew AI ada.
	BonusAiSlots = 1,

	Visibilities = { "Public", "Friends", "InviteOnly" },
	DefaultVisibility = "Public",
	DefaultMode = "Easy",

	InviteExpiry = 60, -- detik undangan berlaku
	JoinRequestExpiry = 60, -- detik permintaan Ask to Join berlaku
	InviteCooldown = 5, -- detik jeda kirim undangan ke pemain yang sama
	AskToJoinCooldown = 10, -- detik jeda Ask to Join ke kru yang sama (anti-spam)

	-- Pre-Departure Staging (kru di kapal host sebelum Set Sail).
	-- Class yang bisa dipilih di Staging = class yang dimiliki pemain (Config.Classes + profil).
	StagingRequestKinds = { "Mode", "ShipCustomization", "Component" },
	StagingRequestCooldown = 5, -- detik jeda request ke host (anti-spam)
	StagingRequestExpiry = 60,

	-- Rate limit semua aksi crew dari klien (token bucket).
	ActionBurst = 6,
	ActionRefillPerSecond = 2,
}
