--!strict
-- Tampilan tumbang & mati: panel milik sendiri (timer, penolong, Give Up), penanda di atas teman yang tumbang, dan
-- pesan kru. Mematikan UI, tombol, dan prompt lain diurus ActivityController (aktivitas "Downed").
-- Kontrak UI: ScreenGui "DownedTint" > Frame "Vignette"; "LifeHud" > Frame "Panel" > ImageLabel "Title", TextLabel "Timer", "Hint",
--   Frame "TimerBar", ImageButton "GiveUp"; ImageLabel "MarkerTemplate".
--   Penanda: BillboardGui "DownedMarker" > salinan "MarkerTemplate".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)

local LifeConfig = Config.Life
local HudConfig = Config.GameHud.Life
local LifeText = Text.Life

local player = Players.LocalPlayer

local LifeController = {}

local gui: any
local panel: any
local vignette: Frame
local timerState: any = nil -- keadaan yang sedang dihitung mundur
local timerTotal = 1 -- detik penuhnya, untuk panjang bar
local confirmUntil = 0
local markers: { [Player]: BillboardGui } = {}

local function secondsLeft(target: Player): number
	local endsAt = target:GetAttribute("LifeEndsAt")
	return if type(endsAt) == "number" then math.max(math.ceil(endsAt - Workspace:GetServerTimeNow()), 0) else 0
end

local function hasCrewmate(): boolean
	for _, other in Players:GetPlayers() do
		if other ~= player and other:GetAttribute("LifeState") == nil then
			return true
		end
	end
	local crewAi = ReplicatedStorage:FindFirstChild("CrewAi") -- kru AI juga bisa menolong
	for _, status in if crewAi then crewAi:GetChildren() else {} do
		if status:GetAttribute("State") == nil then
			return true
		end
	end
	return false
end

local function renderPanel()
	local state = player:GetAttribute("LifeState")
	panel.Visible = state ~= nil
	vignette.Visible = state ~= nil
	if state == nil then
		timerState = nil
		confirmUntil = 0
		return
	end
	local isDowned = state == "Downed"
	local helper = player:GetAttribute("LifeHelper")
	local left = secondsLeft(player)
	if timerState ~= state then
		timerState, timerTotal = state, math.max(left, 1)
	end
	timerTotal = math.max(timerTotal, left)
	Hud.setText(panel.Title, if isDowned then LifeText.DownedTitle else LifeText.DeadTitle)
	panel.Timer.Text = (if isDowned then LifeText.DownedTimer else LifeText.DeadTimer):format(left)
	Hud.setBar(panel.TimerBar, left / timerTotal)
	panel.Hint.Text = if not isDowned
		then LifeText.DeadHint
		elseif helper then LifeText.Helping:format(tostring(helper))
		elseif hasCrewmate() then LifeText.DownedHint
		else LifeText.AloneHint
	panel.GiveUp.Visible = isDowned and not helper
	Hud.setText(panel.GiveUp, if os.clock() < confirmUntil then LifeText.GiveUpConfirm else LifeText.GiveUp)
end

local function onGiveUp()
	-- Ketukan pertama hanya meminta kepastian supaya tidak mati karena salah pencet.
	if os.clock() >= confirmUntil then
		confirmUntil = os.clock() + LifeConfig.GiveUpConfirmSeconds
		return
	end
	confirmUntil = 0
	pcall(function()
		Net.func("LifeAction"):InvokeServer("GiveUp")
	end)
end

local function removeMarker(other: Player)
	local marker = markers[other]
	if marker then
		marker:Destroy()
		markers[other] = nil
	end
end

local function buildMarker(other: Player, root: BasePart): BillboardGui
	local marker = Instance.new("BillboardGui")
	marker.Name = "DownedMarker"
	marker.Adornee = root
	marker.AlwaysOnTop = true
	marker.MaxDistance = LifeConfig.MarkerDistance
	marker.Size = UDim2.fromOffset(HudConfig.MarkerSize.X, HudConfig.MarkerSize.Y)
	marker.StudsOffsetWorldSpace = Vector3.new(0, HudConfig.MarkerHeight, 0)
	marker.ResetOnSpawn = false
	Hud.clone(gui.MarkerTemplate, "Marker", marker)
	marker.Parent = player:WaitForChild("PlayerGui")
	markers[other] = marker
	return marker
end

local function renderMarkers()
	for _, other in Players:GetPlayers() do
		if other ~= player then
			local character = other.Character
			local root = character and character:FindFirstChild("HumanoidRootPart")
			if other:GetAttribute("LifeState") ~= "Downed" or not root or not root:IsA("BasePart") then
				removeMarker(other)
			else
				local marker = markers[other] or buildMarker(other, root)
				marker.Adornee = root
				Hud.setText((marker :: any).Marker, LifeText.Marker:format(other.DisplayName, secondsLeft(other)))
			end
		end
	end
end

function LifeController:Start()
	gui = Hud.screen("LifeHud")
	panel = Hud.find(gui, "Panel")
	vignette = Hud.find(Hud.screen("DownedTint"), "Vignette")
	Hud.onClick(panel.GiveUp, onGiveUp)
	Players.PlayerRemoving:Connect(removeMarker)
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if data.Type == "PlayerDowned" and data.UserId ~= player.UserId then
			Feed.push(LifeText.CrewDowned:format(data.Name))
		elseif data.Type == "PlayerRevived" and data.Helper then
			Feed.push(LifeText.CrewRevived:format(data.Helper, data.Name))
		end
	end)
	RunService.Heartbeat:Connect(function()
		renderPanel()
		renderMarkers()
	end)
end

return LifeController
