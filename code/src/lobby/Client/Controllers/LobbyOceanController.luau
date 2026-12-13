--!strict
-- Laut Lobby: renderer laut bersama dengan ombak tenang.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)

local OceanConfig = Config.Waves.Ocean

local LobbyOceanController = {}

function LobbyOceanController:Start()
	Workspace:SetAttribute("WaveIntensity", Config.Waves.LobbyIntensity)
	-- Workspace.Lobby.Ocean hanya pratinjau laut di mode Edit; saat main diganti laut animasi.
	local lobby = Workspace:WaitForChild("Lobby", 15)
	local preview = lobby and lobby:WaitForChild("Ocean", 15)
	local ok = OceanRenderer.start(OceanConfig.LobbySurfaceTransparency, OceanConfig.LobbySurfaceColor)
	if ok and preview then
		preview:Destroy()
	end
end

return LobbyOceanController
