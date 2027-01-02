--!strict
-- Peringatan Aggressive Wave, Final Siege, highlight musuh siege, dan HP Fortress.
-- Selalu tampil, termasuk saat di kemudi atau meriam (tidak didaftarkan di GameHud.Activity.SecondaryHud).
-- Data: Attribute Workspace "WavePhase", "WaveShips", "WaveHitsFortress", "FortressHealth", "FortressMaxHealth",
--   "SiegePhase", "SiegeWave", "SiegeTotalWaves", "SiegeShipsLeft", "SiegeLandLeft", "SiegeWeakened".
-- Kontrak UI: ScreenGui "WaveHud" > Frame "Alert" (TextLabel "Label"), Frame "Fortress" (Frame "Bar", TextLabel "Amount").

local CollectionService = game:GetService("CollectionService")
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
local HighlightConfig = Config.FinalSiege.Highlight

local FEED_COLORS: { [string]: Color3 } = {
	Omen = Color3.fromRGB(255, 196, 110),
	Defeated = Color3.fromRGB(255, 214, 110),
}

local SIEGE_COLORS: { [string]: Color3 } = {
	FinalBeaconLit = Color3.fromRGB(165, 235, 255),
	Warning = Color3.fromRGB(255, 145, 110),
	WaveStart = Color3.fromRGB(145, 240, 205),
	Landfall = Color3.fromRGB(255, 175, 110),
	WaveCleared = Color3.fromRGB(190, 245, 170),
	Victory = Color3.fromRGB(255, 224, 115),
	Defeat = Color3.fromRGB(255, 115, 115),
}

local SIEGE_TAG = "SiegeEnemy"

local WaveController = {}

local topBar: Frame

local alert: Frame
local fortress: any
local shownPhase = ""
local fortressHitAt = -math.huge
local lastFortress = math.huge

local function isSiegeOngoing(siegePhase: string): boolean
	return siegePhase == "Warning" or siegePhase == "Active" or siegePhase == "Intermission"
end

local function attachHighlight(instance: Instance)
	if not instance:IsA("Model") or instance:FindFirstChild("SiegeHighlight") then
		return
	end
	local highlight = Instance.new("Highlight")
	highlight.Name = "SiegeHighlight"
	highlight.FillColor = HighlightConfig.FillColor
	highlight.OutlineColor = HighlightConfig.OutlineColor
	highlight.FillTransparency = HighlightConfig.FillTransparency
	highlight.OutlineTransparency = HighlightConfig.OutlineTransparency
	highlight.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
	highlight.Parent = instance

	local function updateDead()
		if instance:GetAttribute("Dead") == true or (instance:GetAttribute("Health") :: number? or 1) <= 0 then
			highlight:Destroy()
		end
	end
	instance:GetAttributeChangedSignal("Dead"):Connect(updateDead)
	instance:GetAttributeChangedSignal("Health"):Connect(updateDead)
end

local function renderAlert()
	local siegePhase = (Workspace:GetAttribute("SiegePhase") or "Idle") :: string
	local key = ""
	if siegePhase ~= "Idle" then
		alert.Visible = true
		key = `Siege:{siegePhase}:{Workspace:GetAttribute("SiegeWave") or 0}`
		if siegePhase == "Warning" then
			local weakened = Workspace:GetAttribute("SiegeWeakened") == true
			Hud.setText(alert, if weakened then Text.FinalSiege.WarningWeakened else Text.FinalSiege.Warning)
		elseif siegePhase == "Active" then
			local wave = (Workspace:GetAttribute("SiegeWave") or 1) :: number
			local total = (Workspace:GetAttribute("SiegeTotalWaves") or 1) :: number
			local shipsLeft = (Workspace:GetAttribute("SiegeShipsLeft") or 0) :: number
			local landLeft = (Workspace:GetAttribute("SiegeLandLeft") or 0) :: number
			Hud.setText(alert, Text.FinalSiege.Active:format(wave, total, shipsLeft, landLeft))
		elseif siegePhase == "Intermission" then
			local wave = (Workspace:GetAttribute("SiegeWave") or 1) :: number
			local total = (Workspace:GetAttribute("SiegeTotalWaves") or 1) :: number
			Hud.setText(alert, Text.FinalSiege.Intermission:format(wave, total))
		elseif siegePhase == "Victory" then
			Hud.setText(alert, Text.FinalSiege.Victory)
		elseif siegePhase == "Defeat" then
			Hud.setText(alert, Text.FinalSiege.Defeat)
		end
	else
		local phase = (Workspace:GetAttribute("WavePhase") or "") :: string
		local ships = (Workspace:GetAttribute("WaveShips") or 0) :: number
		alert.Visible = phase == "Incoming" or (phase == "Active" and ships > 0)
		key = phase
		if phase == "Incoming" then
			Hud.setText(alert, Text.Wave.Incoming)
		elseif Workspace:GetAttribute("WaveHitsFortress") == true then
			Hud.setText(alert, Text.Wave.HitsFortress:format(ships))
		else
			Hud.setText(alert, Text.Wave.Active:format(ships))
		end
	end
	-- Ada panel terbuka: peringatan mengambil tempat bar atas, tidak menutupi judul panel.
	local covered = Cursor.isNeeded()
	Hud.variant(alert, if covered then "Panel" else nil)
	topBar.Visible = not (covered and alert.Visible)
	if key ~= shownPhase then
		shownPhase = key
		if alert.Visible then
			HudMotion.pop(alert)
		end
	end
end

-- HP Fortress hanya muncul saat sedang diserang, selama Final Siege, dan sebentar sesudahnya.
local function renderFortress()
	local health = (Workspace:GetAttribute("FortressHealth") or 0) :: number
	local maxHealth = (Workspace:GetAttribute("FortressMaxHealth") or 1) :: number
	if health ~= lastFortress then
		if lastFortress ~= math.huge then
			fortressHitAt = os.clock()
		end
		lastFortress = health
	end
	local siegePhase = (Workspace:GetAttribute("SiegePhase") or "Idle") :: string
	fortress.Visible = not Cursor.isNeeded()
		and not Hud.isCrowded()
		and (
			isSiegeOngoing(siegePhase)
			or Workspace:GetAttribute("WaveHitsFortress") == true
			or os.clock() - fortressHitAt < HudConfig.FortressLinger
		)
	Hud.setBar(fortress.Bar, health / maxHealth)
	fortress.Amount.Text = Text.Wave.Fortress:format(math.ceil(health), maxHealth)
end

local function formatSiegeEvent(data: { [string]: any }): string?
	local template = Text.FinalSiege.Events[data.Event]
	if not template then
		return nil
	end
	if data.Event == "WaveStart" then
		return template:format(data.Wave or 1, data.Total or 1, data.Name or "")
	elseif data.Event == "WaveCleared" then
		return template:format(data.Wave or 1, data.Total or 1)
	end
	return template
end

function WaveController:Start()
	local gui = Hud.screen("WaveHud")
	alert = Hud.find(gui, "Alert")
	topBar = Hud.find(Hud.screen("TopBar"), "Bar")
	fortress = Hud.find(gui, "Fortress")

	CollectionService:GetInstanceAddedSignal(SIEGE_TAG):Connect(attachHighlight)
	for _, instance in CollectionService:GetTagged(SIEGE_TAG) do
		attachHighlight(instance)
	end

	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if type(data) ~= "table" then
			return
		end
		if data.Type == "Wave" then
			Feed.push(Text.Wave.Events[data.Event], FEED_COLORS[data.Event])
		elseif data.Type == "FinalSiege" then
			local message = formatSiegeEvent(data)
			if message then
				Feed.push(message, SIEGE_COLORS[data.Event])
			end
		end
	end)
	while true do
		renderAlert()
		renderFortress()
		task.wait(HudConfig.UpdateInterval)
	end
end

return WaveController
