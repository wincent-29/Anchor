--!strict
-- BlacksmithController: panel greybox untuk upgrade tier tool di NPC Blacksmith dengan Gold.
-- Dibuka lewat ProximityPrompt "BlacksmithPrompt" (tombol E); otomatis tutup saat pemain menjauh.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local UiSound = require(ReplicatedStorage.Shared.Ui.UiSound)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Panels = require(script.Parent.Parent.Ui.Panels)

local ToolsConfig = Config.Tools
local UpgradeConfig = Config.ToolUpgrades

local PANEL_NAME = "Blacksmith"
local PROMPT_NAME = "BlacksmithPrompt"
local BLACKSMITH_TAG = "Blacksmith"

local player = Players.LocalPlayer

local BlacksmithController = {}

local panel: Frame
local goldLabel: TextLabel
local listFrame: ScrollingFrame
local emptyLabel: TextLabel
local active: Model? = nil

local function distanceTo(model: Model): number
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") or not model:IsDescendantOf(Workspace) then
		return math.huge
	end
	return (root.Position - model:GetPivot().Position).Magnitude
end

local function statLine(current: any, nextInfo: any?): string
	if current.Melee then
		local nowDamage = current.Melee.Damage
		if nextInfo and nextInfo.Melee then
			return Text.Blacksmith.Damage:format(nowDamage, nextInfo.Melee.Damage)
		end
		return Text.Blacksmith.DamageMax:format(nowDamage)
	elseif current.Ranged then
		local nowDamage = current.Ranged.Damage
		if nextInfo and nextInfo.Ranged then
			return Text.Blacksmith.Damage:format(nowDamage, nextInfo.Ranged.Damage)
		end
		return Text.Blacksmith.DamageMax:format(nowDamage)
	elseif current.DigPower then
		if nextInfo and nextInfo.DigPower then
			return Text.Blacksmith.Dig:format(current.DigPower, nextInfo.DigPower)
		end
		return Text.Blacksmith.DigMax:format(current.DigPower)
	end
	return ""
end

local function render()
	if not panel.Visible or not active then
		return
	end
	local gold = FreeResources.inPurse(player)
	goldLabel.Text = Text.Blacksmith.Gold:format(gold)
	Greybox.clear(listFrame)

	local shown = 0
	for slot = 1, EquippedTool.slotCount(player) do
		local toolId = EquippedTool.toolId(player, slot)
		local info = if toolId ~= "" then ToolsConfig.Tools[toolId] else nil
		if not info then
			continue
		end
		shown += 1
		local isMax = info.Tier >= UpgradeConfig.MaxTier
		local nextId = `{info.Weapon}T{info.Tier + 1}`
		local nextInfo = if not isMax then ToolsConfig.Tools[nextId] else nil
		local cost = if nextInfo then UpgradeConfig.Gold[info.Tier] else nil
		local canAfford = cost ~= nil and gold >= cost

		local row = Greybox.row(`Slot{slot}`, 58, listFrame)
		row.LayoutOrder = slot
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0, 8)
		pad.PaddingRight = UDim.new(0, 8)
		pad.Parent = row

		local infoCol = Instance.new("Frame")
		infoCol.Name = "Info"
		infoCol.BackgroundTransparency = 1
		infoCol.Size = UDim2.new(1, -172, 1, 0)
		infoCol.LayoutOrder = 1
		infoCol.Parent = row

		Greybox.label("Name", info.DisplayName, {
			Position = UDim2.fromOffset(0, 4),
			Size = UDim2.new(1, 0, 0, 26),
			TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = ToolsConfig.TierColors[info.Tier] or Greybox.Colors.Text,
		}, infoCol)
		Greybox.label("Stats", statLine(info, nextInfo), {
			Position = UDim2.fromOffset(0, 30),
			Size = UDim2.new(1, 0, 0, 22),
			TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = Color3.fromRGB(215, 215, 215),
		}, infoCol)

		local buttonText = if cost then Text.Blacksmith.Upgrade:format(cost) else Text.Blacksmith.MaxTier
		local buttonColor = if canAfford then Greybox.Colors.Primary else Color3.fromRGB(70, 70, 70)
		local btn = Greybox.button("UpgradeButton", buttonText, function()
			if active and canAfford then
				UiSound.play("Click")
				InventoryClient.request("UpgradeTool", { Blacksmith = active, Slot = slot })
			end
		end, {
			Size = UDim2.fromOffset(160, 42),
			BackgroundColor3 = buttonColor,
			LayoutOrder = 2,
		}, row)
		btn.AutoButtonColor = canAfford
	end

	emptyLabel.Visible = shown == 0
end

local function close()
	active = nil
	panel.Visible = false
	Panels.closed(PANEL_NAME)
end

local function open(smith: Model)
	close()
	active = smith
	Panels.opened(PANEL_NAME, close)
	panel.Visible = true
	render()
end

local function buildUi()
	local gui = Greybox.screen("BlacksmithPanel", { DisplayOrder = 7 })
	panel = Greybox.frame("Panel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(460, 380),
		Visible = false,
		Active = true,
	}, gui)

	Greybox.label("Title", Text.Blacksmith.Title, {
		Position = UDim2.fromOffset(16, 10),
		Size = UDim2.new(1, -120, 0, 32),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, panel)
	Greybox.button("CloseButton", Text.Blacksmith.Close, close, {
		Position = UDim2.new(1, -92, 0, 8),
		Size = UDim2.fromOffset(80, 36),
		BackgroundColor3 = Greybox.Colors.Danger,
	}, panel)
	goldLabel = Greybox.label("Gold", "", {
		Position = UDim2.fromOffset(16, 46),
		Size = UDim2.new(1, -32, 0, 24),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = Color3.fromRGB(245, 206, 92),
	}, panel)
	listFrame = Greybox.list("List", {
		Position = UDim2.fromOffset(12, 78),
		Size = UDim2.new(1, -24, 1, -90),
	}, panel)
	emptyLabel = Greybox.label("Empty", Text.Blacksmith.Empty, {
		Position = UDim2.fromOffset(16, 140),
		Size = UDim2.new(1, -32, 0, 28),
		Visible = false,
		TextColor3 = Color3.fromRGB(180, 180, 180),
	}, panel)
	gui.Parent = player:WaitForChild("PlayerGui")
end

local function onPrompt(prompt: ProximityPrompt)
	if prompt.Name ~= PROMPT_NAME then
		return
	end
	local model = prompt:FindFirstAncestorOfClass("Model")
	if model and CollectionService:HasTag(model, BLACKSMITH_TAG) then
		open(model)
	end
end

local function onNotify(data: any)
	if data.Type ~= "ToolUpgraded" then
		return
	end
	local tool = ToolsConfig.Tools[data.ToolId]
	if tool then
		Feed.push(Text.Feed.ToolUpgraded:format(tool.DisplayName, data.Cost), ToolsConfig.TierColors[tool.Tier])
	end
	render()
end

function BlacksmithController:Start()
	buildUi()
	ProximityPromptService.PromptTriggered:Connect(onPrompt)
	Net.event("GameNotify").OnClientEvent:Connect(onNotify)
	player.AttributeChanged:Connect(function(name)
		if name == "Gold" or name == FreeResources.Attribute or name == "SlotCount" or name:sub(1, 4) == "Slot" then
			render()
		end
	end)
	RunService.Heartbeat:Connect(function()
		if active and distanceTo(active) > UpgradeConfig.CloseDistance then
			close()
		end
	end)
end

return BlacksmithController
