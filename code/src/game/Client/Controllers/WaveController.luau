--!strict
-- Peringatan Aggressive Wave dan HP Fortress. GREYBOX (Design Backlog GM-19).
-- Selalu tampil, termasuk saat di kemudi atau meriam (tidak didaftarkan di GameHud.Activity.SecondaryHud).
-- Data: Attribute Workspace "WavePhase", "WaveShips", "WaveHitsFortress", "FortressHealth", "FortressMaxHealth".
-- Kontrak UI final: ScreenGui "WaveHud" > TextLabel "Alert", Frame "Fortress" (Frame "Fill", TextLabel "Amount").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)

local HudConfig = Config.GameHud.Wave

local ALERT_COLOR = Color3.fromRGB(176, 44, 38)
local FORTRESS_COLOR = Color3.fromRGB(196, 92, 60)
local FEED_COLORS: { [string]: Color3 } = {
	Omen = Color3.fromRGB(255, 196, 110),
	Defeated = Color3.fromRGB(255, 214, 110),
}

local WaveController = {}

local alert: TextLabel
local fortress: Frame
local fill: Frame
local amount: TextLabel
local shownPhase = ""
local fortressHitAt = -math.huge
local lastFortress = math.huge

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "WaveHud"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7
	alert = Greybox.label("Alert", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, HudConfig.Top),
		Size = UDim2.fromOffset(HudConfig.Width, HudConfig.AlertHeight),
		BackgroundColor3 = ALERT_COLOR,
		BackgroundTransparency = 0.15,
		TextStrokeTransparency = 0.5,
		Visible = false,
	}, gui)
	fortress = Greybox.frame("Fortress", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, HudConfig.Top + HudConfig.AlertHeight + 4),
		Size = UDim2.fromOffset(HudConfig.Width, HudConfig.FortressHeight),
		Visible = false,
	}, gui)
	fill = Greybox.frame("Fill", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = FORTRESS_COLOR }, fortress)
	amount = Greybox.label("Amount", "", {
		Size = UDim2.fromScale(1, 1),
		TextStrokeTransparency = 0.4,
		ZIndex = 2,
	}, fortress)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

local function renderAlert()
	local phase = (Workspace:GetAttribute("WavePhase") or "") :: string
	local ships = (Workspace:GetAttribute("WaveShips") or 0) :: number
	alert.Visible = phase == "Incoming" or (phase == "Active" and ships > 0)
	if phase == "Incoming" then
		alert.Text = Text.Wave.Incoming
	elseif Workspace:GetAttribute("WaveHitsFortress") == true then
		alert.Text = Text.Wave.HitsFortress:format(ships)
	else
		alert.Text = Text.Wave.Active:format(ships)
	end
	if phase ~= shownPhase then
		shownPhase = phase
		if alert.Visible then
			HudMotion.pop(alert)
		end
	end
end

-- HP Fortress hanya muncul saat sedang diserang dan sebentar sesudahnya.
local function renderFortress()
	local health = (Workspace:GetAttribute("FortressHealth") or 0) :: number
	local maxHealth = (Workspace:GetAttribute("FortressMaxHealth") or 1) :: number
	if health ~= lastFortress then
		if lastFortress ~= math.huge then
			fortressHitAt = os.clock()
		end
		lastFortress = health
	end
	fortress.Visible = Workspace:GetAttribute("WaveHitsFortress") == true
		or os.clock() - fortressHitAt < HudConfig.FortressLinger
	fill.Size = UDim2.fromScale(math.clamp(health / maxHealth, 0, 1), 1)
	amount.Text = Text.Wave.Fortress:format(math.ceil(health), maxHealth)
end

function WaveController:Start()
	build()
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if type(data) == "table" and data.Type == "Wave" then
			Feed.push(Text.Wave.Events[data.Event], FEED_COLORS[data.Event])
		end
	end)
	while true do
		renderAlert()
		renderFortress()
		task.wait(HudConfig.UpdateInterval)
	end
end

return WaveController
