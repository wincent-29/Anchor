--!strict
-- Tampilan tumbang & mati: panel milik sendiri (timer, penolong, Give Up), penanda di atas teman yang tumbang, dan
-- pesan kru. Mematikan UI, tombol, dan prompt lain diurus ActivityController (aktivitas "Downed"). GREYBOX.
-- Kontrak UI final: ScreenGui "LifeHud" > Frame "Panel" > TextLabel "Title", "Timer", "Hint", TextButton "GiveUp".
--   Penanda: BillboardGui "DownedMarker" > TextLabel "Label".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)

local LifeConfig = Config.Life
local HudConfig = Config.GameHud.Life
local LifeText = Text.Life

local player = Players.LocalPlayer

local LifeController = {}

local panel: Frame
local title: TextLabel
local timer: TextLabel
local hint: TextLabel
local giveUp: TextButton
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
	if state == nil then
		confirmUntil = 0
		return
	end
	local isDowned = state == "Downed"
	local helper = player:GetAttribute("LifeHelper")
	title.Text = if isDowned then LifeText.DownedTitle else LifeText.DeadTitle
	timer.Text = (if isDowned then LifeText.DownedTimer else LifeText.DeadTimer):format(secondsLeft(player))
	hint.Text = if not isDowned
		then LifeText.DeadHint
		elseif helper then LifeText.Helping:format(tostring(helper))
		elseif hasCrewmate() then LifeText.DownedHint
		else LifeText.AloneHint
	giveUp.Visible = isDowned and not helper
	giveUp.Text = if os.clock() < confirmUntil then LifeText.GiveUpConfirm else LifeText.GiveUp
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
	Greybox.label("Label", "", {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 0.2,
		BackgroundColor3 = Greybox.Colors.Danger,
	}, marker)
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
				marker.Adornee = root;
				(marker:FindFirstChild("Label") :: TextLabel).Text =
					LifeText.Marker:format(other.DisplayName, secondsLeft(other))
			end
		end
	end
end

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "LifeHud"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 9
	panel = Greybox.frame("Panel", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -HudConfig.BottomMargin),
		Size = UDim2.fromOffset(HudConfig.Width, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		BackgroundTransparency = 0.2,
		Visible = false,
	}, gui)
	local layout = Instance.new("UIListLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0, 4)
	layout.Parent = panel
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 10)
	padding.PaddingRight = UDim.new(0, 10)
	padding.PaddingTop = UDim.new(0, 8)
	padding.PaddingBottom = UDim.new(0, 8)
	padding.Parent = panel
	title = Greybox.label("Title", "", { LayoutOrder = 1 }, panel)
	timer = Greybox.label("Timer", "", { LayoutOrder = 2, Size = UDim2.new(1, 0, 0, 22) }, panel)
	hint = Greybox.label("Hint", "", { LayoutOrder = 3, Size = UDim2.new(1, 0, 0, 18) }, panel)
	giveUp = Greybox.button("GiveUp", LifeText.GiveUp, onGiveUp, {
		LayoutOrder = 4,
		BackgroundColor3 = Greybox.Colors.Danger,
	}, panel)
	gui.Parent = player:WaitForChild("PlayerGui")
end

function LifeController:Start()
	build()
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
