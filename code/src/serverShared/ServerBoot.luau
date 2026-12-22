--!strict
-- Menyalakan server satu place: Remote -> Services bersama -> Services place itu.
-- Modul bertanda `Critical` yang gagal dimuat (atau modul apa pun yang gagal di-require) membuat server live menolak
-- pemain, karena bermain di server setengah jadi bisa menghilangkan progres. Di Studio hanya diperingatkan.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Loader = require(ReplicatedStorage.Shared.Utils.Loader)
local Net = require(ReplicatedStorage.Shared.Net)

local CLOSED_MESSAGE = "This server failed to start. Please rejoin."

local ServerBoot = {}

local closed = false

local function closeServer(name: string)
	warn(`[Boot] {name} wajib ada tetapi gagal dimuat`)
	if closed or RunService:IsStudio() then
		return
	end
	closed = true
	Players.PlayerAdded:Connect(function(player)
		player:Kick(CLOSED_MESSAGE)
	end)
	for _, player in Players:GetPlayers() do
		player:Kick(CLOSED_MESSAGE)
	end
end

function ServerBoot.start(placeName: any, services: Instance?)
	Net.initServer(placeName)
	Loader.loadFolders({ script.Parent:FindFirstChild("Services"), services }, function(name, module)
		if not module or module.Critical then
			closeServer(name)
		end
	end)
	print(`[{placeName}] Server siap`)
end

return ServerBoot
