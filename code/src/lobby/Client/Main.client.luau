--!strict
-- Bootstrap klien Place Lobby. Satu-satunya LocalScript; semua logika ada di Controllers/ (ModuleScript).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Loader = require(Shared.Utils.Loader)

Loader.loadFolder(script.Parent:FindFirstChild("Controllers"))

print("[Lobby] Klien siap")
