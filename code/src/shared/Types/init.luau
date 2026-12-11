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
-- Open = mengumpulkan kru di Lobby | Staging = kru di kapal host (kustomisasi terakhir) | Departing = teleport.
export type CrewStatus = "Open" | "Staging" | "Departing"

-- Snapshot kru yang dikirim ke klien lewat CrewListChanged.
export type CrewMemberInfo = {
	UserId: number,
	Name: string,
	Role: string?, -- hanya diisi untuk anggota kru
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
	Type: "Invite" | "JoinRequest" | "StagingRequest" | "Kicked" | "Disbanded" | "Info" | "Error",
	RequestKind: ("Mode" | "ShipCustomization" | "Component")?, -- untuk StagingRequest
	Mode: string?, -- untuk StagingRequest Kind "Mode"
	CrewId: string?,
	FromUserId: number?,
	FromName: string?,
	Message: string?,
}

return {}
