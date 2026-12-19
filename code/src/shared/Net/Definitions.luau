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

	-- Crew Lobby: semua aksi pemain (Host, Join, AskToJoin, Invite, Respond*, Leave, Kick, UpdateSettings,
	-- Start -> Staging, CancelStaging, SetClass, RequestChange, RespondStagingRequest, SetSail).
	-- Argumen: (action: string, payload: table?) -> { Ok: boolean, Error: string? }. Server memvalidasi semuanya.
	CrewAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Lobby" } },
	-- Daftar semua kru aktif di server Lobby ini (dikirim ulang setiap ada perubahan).
	CrewListChanged = { Kind = "Event", Direction = "ServerToClient", Places = { "Lobby" } },
	-- Notifikasi personal: undangan masuk, permintaan join, di-kick, gagal teleport, dll.
	CrewNotify = { Kind = "Event", Direction = "ServerToClient", Places = { "Lobby" } },

	-- Main Game: aksi Bag, Hotbar, stok kapal, galian, dan Gold (Equip, UseTool, Eat, Transfer, PlaceTreasure,
	-- SellTreasure, BuyGood, GiveGold).
	-- Argumen: (action: string, value: any?) -> { Ok: boolean, Error: string? }. Server memvalidasi semuanya.
	InventoryAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
	-- Umpan balik Main Game: { Type: string, ... } (Received, MapFound, Dig, ChestFound, TreasureSecured,
	-- TreasureSold, GoodBought, GoldReceived, RepairFailed, CannonDenied, PlayerDowned, PlayerRevived, FortDenied, FortBuilt).
	GameNotify = { Kind = "Event", Direction = "ServerToClient", Places = { "Game" } },
	-- Main Game: aksi tempur (FireCannon, LeaveCannon, FireWeapon, Swing). Bentuk sama dengan InventoryAction.
	CombatAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
	-- Kejadian tempur untuk digambar klien: { Type: string, ... }
	--   Hit { Position, Amount, Killed } (hanya ke penyerang)
	--   Cannonball { Id, Origin, Velocity, Team }, CannonballHit { Id, Position, Surface }
	--   Shot { Shooter, Origin, Position }
	CombatEvent = { Kind = "Event", Direction = "ServerToClient", Places = { "Game" } },
	-- Main Game: pilihan pemain yang tumbang ("GiveUp") -> { Ok: boolean, Error: string? }.
	LifeAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
	-- Main Game: perintah kru AI (order: "Follow" | "Guard" | "Loot" | "Return", id: string? (nil = semua))
	-- -> { Ok: boolean, Error: string? }.
	CrewAiAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
	-- Main Game: Titik Bangun Fortress ("Choose", { Post: BasePart, Build: string }) -> { Ok: boolean, Error: string? }.
	FortAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
	-- Panel developer. Ditolak server kecuali pemain lolos DevAccess (DevService).
	-- Argumen: (action: string, value: any?) -> { Ok: boolean, Error: string? }.
	DevAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
	-- Panel simulasi balancing. Ditolak server kecuali pemain lolos DevAccess (SimService); tidak mengubah game.
	-- Argumen: ("Describe") -> { Ok, Tabs }, ("Run", { Tab, Inputs, Changes }) -> { Ok, Rows?, Error? }.
	SimAction = { Kind = "Function", Direction = "ClientToServer", Places = { "Game" } },
}

return Definitions
