--!strict
-- Bootstrap server Place Lobby. Satu-satunya Script server; semua logika ada di ServerShared/Services & Services/ (ModuleScript).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Loader = require(Shared.Utils.Loader)
local Net = require(Shared.Net)

Net.initServer("Lobby")
Loader.loadFolders({
	ServerScriptService.ServerShared:FindFirstChild("Services"), -- dipakai kedua Place (PlayerData, dll.)
	script.Parent:FindFirstChild("Services"), -- khusus Place ini
})

print("[Lobby] Server siap")
