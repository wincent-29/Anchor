--!strict
-- DevAccess: siapa yang boleh memakai alat developer (panel DEV & SIM). Satu-satunya tempat pengecekan izin.
-- * Studio biasa: semua pemain. * Team Test & live (server di sana bukan Studio): hanya DevConfig.AllowedUserIds.
-- Hasilnya dikirim ke klien lewat Player Attribute "DevAccess" hanya untuk menampilkan panel; perintah selalu dicek di sini.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)

local DevAccess = {}

function DevAccess.isAllowed(player: Player): boolean
	return RunService:IsStudio() or table.find(Config.Dev.AllowedUserIds, player.UserId) ~= nil
end

function DevAccess.isAnyoneAllowed(): boolean
	for _, player in Players:GetPlayers() do
		if DevAccess.isAllowed(player) then
			return true
		end
	end
	return false
end

return DevAccess
