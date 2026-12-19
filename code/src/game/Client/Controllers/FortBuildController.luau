--!strict
-- Pesan bangunan Fortress: naik level (semua kru) dan Gold kurang (pemain yang menuang).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)

local FortBuildController = {}

function FortBuildController:Start()
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if data.Type == "FortDenied" then
			Feed.push(Text.Errors[data.Error])
		elseif data.Type == "FortBuilt" then
			Feed.push(Text.Fort.Built:format(Config.FortBuilds.Builds[data.Build].DisplayName, data.Level))
		end
	end)
end

return FortBuildController
