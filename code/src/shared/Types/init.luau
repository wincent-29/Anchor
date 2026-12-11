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

return {}
