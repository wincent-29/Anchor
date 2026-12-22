--!strict
-- Bootstrap server Place Lobby. Satu-satunya Script server; semua logika ada di ServerShared/Services & Services/ (ModuleScript).

local ServerScriptService = game:GetService("ServerScriptService")

local ServerBoot = require(ServerScriptService:WaitForChild("ServerShared").ServerBoot)

ServerBoot.start("Lobby", script.Parent:FindFirstChild("Services"))
