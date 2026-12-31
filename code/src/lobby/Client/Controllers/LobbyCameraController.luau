--!strict
-- Kamera Lobby: batas zoom + tidak menembus dunia (Shared/Utils/CameraCollision). Semua part berkolisi menahan kamera,
-- kecuali karakter dan dinding pembatas tak terlihat.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local CameraCollision = require(ReplicatedStorage.Shared.Utils.CameraCollision)
local CameraZoom = require(ReplicatedStorage.Shared.Utils.CameraZoom)
local Config = require(ReplicatedStorage.Shared.Config)

local LobbyCameraController = {}

local function ignorePlayers(params: RaycastParams)
	local ignored: { Instance } = {}
	local border = Workspace:FindFirstChild(Config.Lobby.Border.FolderName)
	if border then
		table.insert(ignored, border) -- dinding tak terlihat hanya menahan pemain, bukan kamera
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignored, player.Character)
		end
	end
	params.FilterDescendantsInstances = ignored
end

function LobbyCameraController:Init()
	CameraZoom.apply()
end

function LobbyCameraController:Start()
	CameraCollision.start("LobbyCameraCollision", 1, Enum.RaycastFilterType.Exclude, ignorePlayers)
end

return LobbyCameraController
