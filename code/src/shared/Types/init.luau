--!strict
-- Definisi tipe bersama. Hanya berisi tipe (tidak ada logika runtime).

export type CurrencyName = "Pearl" | "BlackPearl"

export type PlayerStats = {
	GamesPlayed: number,
	GamesWon: number,
}

export type PlayerProfile = {
	SchemaVersion: number,
	Currencies: { [CurrencyName]: number },
	UnlockedLateGame: boolean,
	Stats: PlayerStats,
}

export type ModeName = "Easy" | "Medium" | "Hard" | "Extreme"

export type CrewVisibility = "Public" | "Friends" | "InviteOnly"
export type CrewStatus = "Open" | "Departing"

-- Snapshot kru yang dikirim ke klien lewat CrewListChanged.
export type CrewMemberInfo = {
	UserId: number,
	Name: string,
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

-- Notifikasi CrewNotify.
export type CrewNotification = {
	Type: "Invite" | "JoinRequest" | "Kicked" | "Disbanded" | "Info" | "Error",
	CrewId: string?,
	FromUserId: number?,
	FromName: string?,
	Message: string?,
}

return {}
