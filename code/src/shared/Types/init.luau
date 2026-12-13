--!strict
-- Definisi tipe bersama. Hanya berisi tipe (tidak ada logika runtime).

export type CurrencyName = "Pearl" | "BlackPearl"

-- Statistik per mode (tampil di Plot Showcase). LoseStreak internal, tidak ditampilkan ke pemain.
export type ModeStats = {
	Played: number,
	Won: number,
	WinStreak: number,
	BestWinStreak: number,
	LoseStreak: number,
}

export type TotalStatName = "EnemyDamage" | "ShipDamage" | "EnemiesKilled" | "Repairs" | "PlaytimeSeconds"

export type PlayerStats = {
	Modes: { [ModeName]: ModeStats },
	Totals: { [TotalStatName]: number },
}

-- Class pemain (bukan Role; Role hanya untuk Ship Crew AI).
export type PlayerClasses = {
	Owned: { [string]: boolean }, -- ClassId -> dimiliki
	Equipped: string, -- class yang dipakai saat berlayar
}

export type PlayerProfile = {
	SchemaVersion: number,
	Currencies: { [CurrencyName]: number },
	UnlockedLateGame: boolean,
	Stats: PlayerStats,
	Classes: PlayerClasses,
}

export type ModeName = "Easy" | "Medium" | "Hard" | "Extreme"

export type CrewVisibility = "Public" | "Friends" | "InviteOnly"
-- Open = mengumpulkan kru di Lobby | Staging = kru di kapal host (kustomisasi terakhir) | Departing = teleport.
export type CrewStatus = "Open" | "Staging" | "Departing"

-- Snapshot kru yang dikirim ke klien lewat CrewListChanged.
-- Ringkasan statistik untuk Quick Stats (lihat Utils/StatsSummary).
export type MemberStats = {
	Played: number,
	Won: number,
	BestWinStreak: number,
	EnemiesKilled: number,
	Repairs: number,
}

export type CrewMemberInfo = {
	UserId: number,
	Name: string,
	Class: string?, -- class yang dipakai anggota kru (hanya diisi untuk anggota kru)
	Stats: MemberStats?, -- hanya untuk sesama kru, dan untuk host pada PendingRequests
}

export type CrewInfo = {
	Id: string,
	HostUserId: number,
	Mode: ModeName,
	Visibility: CrewVisibility,
	MaxPlayers: number,
	Status: CrewStatus,
	Members: { CrewMemberInfo },
	PendingRequests: { CrewMemberInfo }, -- hanya diisi untuk host kru tsb
}

-- Sesi kru Lobby -> Main Game (MemoryStore, server-only). Members = UserId yang boleh masuk server ini.
export type CrewSession = {
	SessionId: string,
	CrewId: string,
	Mode: ModeName,
	HostUserId: number,
	Members: { number },
	CreatedAt: number,
}

-- Notifikasi CrewNotify.
export type CrewNotification = {
	Type: "Invite" | "JoinRequest" | "StagingRequest" | "Kicked" | "Disbanded" | "Info" | "Error",
	RequestKind: ("Mode" | "ShipCustomization" | "Component")?, -- untuk StagingRequest
	Mode: string?, -- untuk StagingRequest Kind "Mode"
	CrewId: string?,
	FromUserId: number?,
	FromName: string?,
	Message: string?,
}

return {}
