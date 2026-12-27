--!strict
-- Peringatan Aggressive Wave dan HP Fortress.
-- Selalu tampil, termasuk saat di kemudi atau meriam (tidak didaftarkan di GameHud.Activity.SecondaryHud).
-- Data: Attribute Workspace "WavePhase", "WaveShips", "WaveHitsFortress", "FortressHealth", "FortressMaxHealth".
-- Kontrak UI: ScreenGui "WaveHud" > Frame "Alert" (TextLabel "Label"), Frame "Fortress" (Frame "Bar", TextLabel "Amount").

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Text = require(script.Parent.Parent.Text)
local Cursor = require(script.Parent.Parent.Ui.Cursor)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)

local HudConfig = Config.GameHud.Wave

local FEED_COLORS: { [string]: Color3 } = {
	Omen = Color3.fromRGB(255, 196, 110),
	Defeated = Color3.fromRGB(255, 214, 110),
}

local WaveController = {}

local topBar: Frame

local alert: Frame
local fortress: any
local shownPhase = ""
local fortressHitAt = -math.huge
local lastFortress = math.huge

local function renderAlert()
	local phase = (Workspace:GetAttribute("WavePhase") or "") :: string
	local ships = (Workspace:GetAttribute("WaveShips") or 0) :: number
	alert.Visible = phase == "Incoming" or (phase == "Active" and ships > 0)
	if phase == "Incoming" then
		Hud.setText(alert, Text.Wave.Incoming)
	elseif Workspace:GetAttribute("WaveHitsFortress") == true then
		Hud.setText(alert, Text.Wave.HitsFortress:format(ships))
	else
		Hud.setText(alert, Text.Wave.Active:format(ships))
	end
	-- Ada panel terbuka: peringatan mengambil tempat bar atas, tidak menutupi judul panel.
	local covered = Cursor.isNeeded()
	Hud.variant(alert, if covered then "Panel" else nil)
	topBar.Visible = not (covered and alert.Visible)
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
	fortress.Visible = not Cursor.isNeeded()
		and not Hud.isCrowded()
		and (
			Workspace:GetAttribute("WaveHitsFortress") == true
			or os.clock() - fortressHitAt < HudConfig.FortressLinger
		)
	Hud.setBar(fortress.Bar, health / maxHealth)
	fortress.Amount.Text = Text.Wave.Fortress:format(math.ceil(health), maxHealth)
end

function WaveController:Start()
	local gui = Hud.screen("WaveHud")
	alert = Hud.find(gui, "Alert")
	topBar = Hud.find(Hud.screen("TopBar"), "Bar")
	fortress = Hud.find(gui, "Fortress")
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
