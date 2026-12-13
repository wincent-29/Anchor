--!strict
-- Jumlah kru yang sudah naik di bar atas (Design Backlog GM-01).
-- Data dari Attribute Workspace "SessionCrewSize" yang diisi GameSessionService.

local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local Text = require(script.Parent.Parent.Text)
local TopBar = require(script.Parent.Parent.Ui.TopBar)

local SessionHudController = {}

local function render()
	local crewSize = Workspace:GetAttribute("SessionCrewSize")
	local aboard = #Players:GetPlayers()
	TopBar.set("Crew", if type(crewSize) == "number" then Text.TopBar.Crew:format(aboard, crewSize) else "")
end

function SessionHudController:Start()
	Workspace:GetAttributeChangedSignal("SessionCrewSize"):Connect(render)
	Players.PlayerAdded:Connect(render)
	Players.PlayerRemoving:Connect(function()
		task.defer(render)
	end)
	render()
end

return SessionHudController
