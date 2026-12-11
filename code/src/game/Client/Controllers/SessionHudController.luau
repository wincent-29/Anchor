--!strict
-- GREYBOX HUD sesi Main Game (Design Backlog GM-01): mode & jumlah kru yang sudah naik kapal.
-- Data dari Attribute Workspace (SessionMode, SessionCrewSize, SessionIsTest) yang diisi GameSessionService.
-- Kontrak UI final: ScreenGui "SessionHud" > Frame "Container" > TextLabel "ModeLabel", "CrewLabel".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)

local localPlayer = Players.LocalPlayer

local SessionHudController = {}

local modeLabel: TextLabel
local crewLabel: TextLabel

local function render()
	local mode = workspace:GetAttribute("SessionMode")
	local crewSize = workspace:GetAttribute("SessionCrewSize")
	local testTag = if workspace:GetAttribute("SessionIsTest") then " (Test)" else ""
	modeLabel.Text = if mode then `Voyage: {mode}{testTag}` else "Joining voyage..."
	local aboard = #Players:GetPlayers()
	crewLabel.Text = if type(crewSize) == "number" then `Crew aboard: {aboard}/{crewSize}` else ""
end

function SessionHudController:Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "SessionHud"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = false

	local container = Greybox.frame("Container", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 8),
		Size = UDim2.fromOffset(240, 64),
		BackgroundTransparency = 0.2,
	}, gui)
	modeLabel = Greybox.label("ModeLabel", "", {
		Size = UDim2.new(1, -12, 0, 30),
		Position = UDim2.fromOffset(6, 2),
	}, container)
	crewLabel = Greybox.label("CrewLabel", "", {
		Size = UDim2.new(1, -12, 0, 26),
		Position = UDim2.fromOffset(6, 34),
	}, container)

	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	for _, attribute in { "SessionMode", "SessionCrewSize", "SessionIsTest" } do
		workspace:GetAttributeChangedSignal(attribute):Connect(render)
	end
	Players.PlayerAdded:Connect(render)
	Players.PlayerRemoving:Connect(function()
		task.defer(render)
	end)
	render()
end

return SessionHudController
