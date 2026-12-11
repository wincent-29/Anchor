--!strict
-- KONTRAK REMOTE TERPUSAT (Tier A). Satu-satunya tempat mendaftarkan RemoteEvent/RemoteFunction.
-- Menambah/mengubah entri di sini = mengubah kontrak; wajib dicatat di vault/Logs/Changelog.md.
--
-- Kind:
--   "Event"          -> RemoteEvent (reliable)
--   "UnreliableEvent"-> UnreliableRemoteEvent (data sering & boleh hilang, misal posisi visual)
--   "Function"       -> RemoteFunction (HANYA klien -> server; server tidak pernah InvokeClient)
-- Direction:
--   "ServerToClient" | "ClientToServer" | "Both"
-- Places: Place yang membuat remote ini ("Lobby", "Game", atau keduanya).

export type RemoteKind = "Event" | "UnreliableEvent" | "Function"
export type Direction = "ServerToClient" | "ClientToServer" | "Both"
export type PlaceName = "Lobby" | "Game"

export type Definition = {
	Kind: RemoteKind,
	Direction: Direction,
	Places: { PlaceName },
}

local Definitions: { [string]: Definition } = {
	-- Server mengirim snapshot profil (mata uang, unlock, stats) untuk tampilan UI.
	ProfileChanged = { Kind = "Event", Direction = "ServerToClient", Places = { "Lobby", "Game" } },
}

return Definitions
