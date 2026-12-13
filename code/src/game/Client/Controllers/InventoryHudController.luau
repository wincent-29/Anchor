--!strict
-- Hotbar klasik di tengah bawah layar + tombol Backpack di ujung kanannya. GREYBOX (Design Backlog GM-11).
-- Data dari Attribute Player (HotbarService). Isi Backpack ditangani InventoryPanelController.
-- Kontrak UI final: ScreenGui "InventoryHud" > Frame "Hotbar" > TextButton "Slot1".."SlotN", "BagButton"
--   (TextLabel "Key").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local GameInput = require(script.Parent.Parent.GameInput)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Icons = require(script.Parent.Parent.Ui.Icons)

local HudConfig = Config.GameHud
local ResourcesConfig = Config.Resources
local ToolsConfig = Config.Tools

local player = Players.LocalPlayer

local InventoryHudController = {}

local hotbarFrame: Frame
local slots: { TextButton } = {}
local bagButton: TextButton

local function watch(attribute: string, callback: () -> ())
	player:GetAttributeChangedSignal(attribute):Connect(callback)
	callback()
end

local function createSlot(name: string, key: string, order: number): TextButton
	local button = Greybox.button(name, "", function() end, { LayoutOrder = order }, hotbarFrame)
	local padding = button:FindFirstChildOfClass("UIPadding")
	if padding then
		padding:Destroy()
	end
	Greybox.label("Key", key, {
		Position = UDim2.fromOffset(4, 2),
		Size = UDim2.fromOffset(14, 14),
		TextTransparency = 0.2,
		ZIndex = 3,
	}, button)
	return button
end

local function setIcon(button: TextButton, kind: string?)
	local current = button:FindFirstChild("Icon")
	if button:GetAttribute("IconKind") == kind then
		return
	end
	button:SetAttribute("IconKind", kind)
	if current then
		current:Destroy()
	end
	if kind then
		Icons.create(kind, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.8, 0.8),
			ZIndex = 2,
		}, button)
	end
end

local function renderHotbar()
	local equipped = player:GetAttribute("EquippedSlot")
	local showKeys = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	local carrying = player:GetAttribute("CarryingTreasure") ~= nil
	for index, button in slots do
		local toolId = player:GetAttribute(`Slot{index}`)
		local tool = if type(toolId) == "string" then ToolsConfig.Tools[toolId] else nil
		setIcon(button, if tool then tool.Kind else nil)
		local tier = button:FindFirstChild("Tier") :: TextLabel
		tier.Text = if tool and tool.Tier > 1 then Text.ToolTier:format(tool.Tier) else ""
		button.BackgroundColor3 = if equipped == index then Greybox.Colors.Primary else Greybox.Colors.Panel
		button.BackgroundTransparency = if tool and not carrying then 0.1 else 0.5
	end
	for _, button in { bagButton, table.unpack(slots) } do
		(button:FindFirstChild("Key") :: TextLabel).Visible = showKeys
	end
end

local function equip(slot: number)
	local toolId = player:GetAttribute(`Slot{slot}`)
	if type(toolId) == "string" and toolId ~= "" then
		InventoryClient.request("Equip", slot)
	end
end

-- Gamepad: slot terisi berikutnya, lalu tangan kosong.
local function nextSlot()
	local equipped = (player:GetAttribute("EquippedSlot") or 0) :: number
	for slot = equipped + 1, ToolsConfig.HotbarSlots do
		local toolId = player:GetAttribute(`Slot{slot}`)
		if type(toolId) == "string" and toolId ~= "" then
			InventoryClient.request("Equip", slot)
			return
		end
	end
	if equipped ~= 0 then
		InventoryClient.request("Equip", 0)
	end
end

local function buildHotbar(gui: ScreenGui)
	hotbarFrame = Greybox.frame("Hotbar", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -HudConfig.Hotbar.BottomMargin),
		BackgroundTransparency = 1,
	}, gui)
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.Padding = UDim.new(0, HudConfig.Hotbar.Gap)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = hotbarFrame

	bagButton = createSlot("BagButton", "Q", ToolsConfig.HotbarSlots + 1)
	bagButton.BackgroundColor3 = Greybox.Colors.Button
	setIcon(bagButton, "Backpack")
	GameInput.bindButton("ToggleBag", bagButton)

	for slot = 1, ToolsConfig.HotbarSlots do
		local button = createSlot(`Slot{slot}`, tostring(slot), slot)
		slots[slot] = button
		Greybox.label("Tier", "", {
			AnchorPoint = Vector2.new(1, 1),
			Position = UDim2.new(1, -4, 1, -2),
			Size = UDim2.fromOffset(20, 14),
			ZIndex = 3,
		}, button)
		GameInput.bindButton(`Slot{slot}`, button)
		GameInput.onPressed(`Slot{slot}`, function()
			equip(slot)
		end)
		player:GetAttributeChangedSignal(`Slot{slot}`):Connect(renderHotbar)
	end
	player:GetAttributeChangedSignal("CarryingTreasure"):Connect(renderHotbar)
	watch("EquippedSlot", renderHotbar)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(renderHotbar)
end

local function layout()
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	local compact = math.min(view.X, view.Y) < HudConfig.CompactShortestSide
	local size = if compact then HudConfig.Hotbar.CompactSlotSize else HudConfig.Hotbar.SlotSize
	local count = #slots + 1
	for _, button in { bagButton, table.unpack(slots) } do
		button.Size = UDim2.fromOffset(size, size)
	end
	hotbarFrame.Size = UDim2.fromOffset(count * (size + HudConfig.Hotbar.Gap) - HudConfig.Hotbar.Gap, size)
end

local function onNotify(data: any)
	if data.Type == "ToolPickup" then
		Feed.push(
			if data.Error
				then Text.Errors[data.Error] or data.Error
				else Text.Feed.ToolFound:format(ToolsConfig.Tools[data.ToolId].DisplayName)
		)
		return
	elseif data.Type ~= "Received" then
		return
	end
	for _, resource in ResourcesConfig.Order do
		local amount = data.Resources[resource]
		if amount then
			local info = (ResourcesConfig.Items :: any)[resource]
			Feed.push(Text.Feed.Received:format(data.From, amount, info.DisplayName), info.Color)
		end
	end
end

function InventoryHudController:Start()
	-- Hotbar sendiri menggantikan Backpack bawaan.
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)

	local gui = Instance.new("ScreenGui")
	gui.Name = "InventoryHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	buildHotbar(gui)
	layout()
	gui.Parent = player:WaitForChild("PlayerGui")

	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
	end
	GameInput.onPressed("NextSlot", nextSlot)
	GameInput.onPressed("Eat", function()
		InventoryClient.request("Eat")
	end)
	Net.event("GameNotify").OnClientEvent:Connect(onNotify)
end

return InventoryHudController
