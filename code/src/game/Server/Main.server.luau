--!strict
-- Bootstrap server Place MainGame. Satu-satunya Script server; semua logika ada di ServerShared/Services & Services/ (ModuleScript).

local ServerScriptService = game:GetService("ServerScriptService")

local ServerBoot = require(ServerScriptService:WaitForChild("ServerShared").ServerBoot)

ServerBoot.start("Game", script.Parent:FindFirstChild("Services"))
