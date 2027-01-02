--!strict
-- Hotbar di tengah bawah layar + tombol Backpack di kanan bawah.
-- Ketuk slot = pegang / simpan tool; seret keluar dari Hotbar = jatuhkan.
-- Data dari Attribute Player (HotbarService). Isi Backpack ditangani InventoryPanelController.
-- Kontrak UI: ScreenGui "InventoryHud" > Frame "Hotbar" & "ExtraSlots" (diisi salinan "SlotTemplate": Frame "Empty",
--   "Filled" (ImageLabel "Icon", "Aura", Frame "Glow" > "Shape", TextLabel "Ammo", "Upgrades"), "Held", "Key");
--   ImageButton "BagButton" (Frame "Count").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local Config = require(ReplicatedStorage.Shared.Config)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local Net = require(ReplicatedStorage.Shared.Net)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local DragOut = require(script.Parent.Parent.Ui.DragOut)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)
local Icons = require(script.Parent.Parent.Ui.Icons)
local TierAura = require(script.Parent.Parent.Ui.TierAura)

local ResourcesConfig = Config.Resources
local ToolsConfig = Config.Tools

local AMMO_COLOR = Color3.fromHex("fff3d6")
local AMMO_EMPTY_COLOR = Color3.fromRGB(255, 110, 95)
local CARRYING_TRANSPARENCY = 0.55 -- ikon tool memudar selama tangan membawa Treasure

local player = Players.LocalPlayer

local InventoryHudController = {}

local hotbarFrame: Frame
local slotTemplate: ImageButton
local slots: { any } = {}
local extraFrame: Frame
local extraSlots: { any } = {} -- slot ke HotbarSlots + 1 dst. (alat uji Unlimited Slots)
local bagButton: any

local function watch(attribute: string, callback: () -> ())
	player:GetAttributeChangedSignal(attribute):Connect(callback)
	callback()
end

-- `key` nil = tanpa tombol keyboard (slot tambahan).
local function createSlot(slot: number, key: string?, parent: Frame): any
	local button = Hud.clone(slotTemplate, `Slot{slot}`, parent)
	button.LayoutOrder = slot
	if key then
		button.Key.KeyLabel.Text = key
	else
		button.Key:Destroy()
	end
	return button
end

local function renderSlot(index: number, button: any, equipped: boolean, carrying: boolean)
	local toolId = EquippedTool.toolId(player, index)
	local tool = if toolId then ToolsConfig.Tools[toolId] else nil
	local filled = button.Filled
	filled.Visible = tool ~= nil
	button.Empty.Visible = tool == nil
	if equipped and not button.Held.Visible then
		HudMotion.pop(button)
	end
	button.Held.Visible = equipped and tool ~= nil
	if not tool then
		return
	end
	filled.Icon.Image = Icons.image(tool.Kind)
	filled.Icon.ImageTransparency = if carrying then CARRYING_TRANSPARENCY else 0
	-- Warna aura = tier (kekuatan), +N kecil di pojok atas = jumlah upgrade.
	TierAura.show(filled, tool.Kind, tool.Tier, carrying)
	filled.Upgrades.Text = if tool.Upgrades > 0 then Text.ToolUpgrades:format(tool.Upgrades) else ""
	-- Senjata api menampilkan sisa amunisi di pojok bawah; merah bila habis.
	local ranged = tool.Ranged
	local count = if ranged then FreeResources.inBag(player, ranged.Ammo) else 0
	filled.Ammo.Text = if ranged then Text.Weapon.Ammo:format(count) else ""
	filled.Ammo.TextColor3 = if count > 0 then AMMO_COLOR else AMMO_EMPTY_COLOR
end

-- Slot Backpack yang terpakai.
local function renderBagCount()
	local used = 0
	for _, resource in ResourcesConfig.Order do
		local amount = (player:GetAttribute(`Bag_{resource}`) or 0) :: number
		used += Stacks.count(amount, (player:GetAttribute(`BagMax_{resource}`) or 1) :: number)
	end
	Hud.setText(bagButton.Count, Text.BagCount:format(used, ResourcesConfig.Bag.Slots))
end

local function renderHotbar()
	local equipped = player:GetAttribute("EquippedSlot")
	local carrying = player:GetAttribute("Carrying") ~= nil
	for index, button in slots do
		renderSlot(index, button, equipped == index, carrying)
	end
	for offset, button in extraSlots do
		local index = ToolsConfig.HotbarSlots + offset
		renderSlot(index, button, equipped == index, carrying)
	end
end

local function equip(slot: number)
	local toolId = EquippedTool.toolId(player, slot)
	if toolId and toolId ~= "" then
		InventoryClient.request("Equip", slot)
	end
end

-- Gamepad: slot terisi berikutnya, lalu tangan kosong.
local function nextSlot()
	local equipped = (player:GetAttribute("EquippedSlot") or 0) :: number
	for slot = equipped + 1, EquippedTool.slotCount(player) do
		local toolId = EquippedTool.toolId(player, slot)
		if toolId and toolId ~= "" then
			InventoryClient.request("Equip", slot)
			return
		end
	end
	if equipped ~= 0 then
		InventoryClient.request("Equip", 0)
	end
end

local function drop(slot: number)
	local toolId = EquippedTool.toolId(player, slot)
	local tool = if toolId then ToolsConfig.Tools[toolId] else nil
	if tool and InventoryClient.request("DropTool", slot) then
		Feed.push(Text.Feed.ToolDropped:format(tool.DisplayName), ToolsConfig.TierColors[tool.Tier])
	end
end

local function hitButton(button: GuiObject, position: Vector3): boolean
	if not button.Visible then
		return false
	end
	local from = button.AbsolutePosition
	local to = from + button.AbsoluteSize
	return position.X >= from.X and position.X <= to.X and position.Y >= from.Y and position.Y <= to.Y
end

local function slotAt(position: Vector3): number?
	for index, button in slots do
		if hitButton(button, position) then
			return index
		end
	end
	for offset, button in extraSlots do
		if hitButton(button, position) then
			return ToolsConfig.HotbarSlots + offset
		end
	end
	return nil
end

-- Ketuk & seret satu slot. `input` = nama input di Activity (slot terkunci saat memegang kemudi, dst.).
local function bindSlot(slot: number, button: any, input: string)
	button.Activated:Connect(function()
		if Activity.allowsInput(input) and not DragOut.isDragging(button) then
			equip(slot)
		end
	end)
	DragOut.bind(button, {
		Areas = { hotbarFrame, extraFrame },
		Icon = button.Filled.Icon,
		Label = button.Filled.Ammo,
		Hint = Text.DropTool,
		CanDrag = function()
			local toolId = EquippedTool.toolId(player, slot)
			return if toolId ~= "" and Activity.allowsInput(input) then toolId else nil
		end,
		Dropped = function()
			drop(slot)
		end,
		OnDropInside = function(position)
			local targetSlot = slotAt(position)
			if targetSlot and targetSlot ~= slot then
				InventoryClient.request("SwapSlot", { From = slot, To = targetSlot })
			end
		end,
	})
end

-- Samakan jumlah tombol tambahan dengan "SlotCount". Tanpa tombol keyboard: dipilih dengan klik.
local function syncExtraSlots()
	local wanted = EquippedTool.slotCount(player) - ToolsConfig.HotbarSlots
	extraFrame.Visible = wanted > 0 -- area kosong tidak menghalangi seretan keluar Hotbar
	for offset = #extraSlots, math.max(wanted, 0) + 1, -1 do
		extraSlots[offset]:Destroy()
		extraSlots[offset] = nil
	end
	for offset = #extraSlots + 1, wanted do
		local slot = ToolsConfig.HotbarSlots + offset
		local button = createSlot(slot, nil, extraFrame)
		extraSlots[offset] = button
		bindSlot(slot, button, "ExtraSlot")
	end
	renderHotbar()
end

local function bindHud()
	local gui = Hud.screen("InventoryHud")
	slotTemplate = Hud.find(gui, "SlotTemplate")
	hotbarFrame = Hud.find(gui, "Hotbar")
	extraFrame = Hud.find(gui, "ExtraSlots")
	bagButton = Hud.find(gui, "BagButton")
	HudMotion.bindButton(bagButton)
	Hud.Changed:Connect(function()
		hotbarFrame.Visible = not Hud.isCrowded()
	end)
	GameInput.bindButton("ToggleBag", bagButton)

	for slot = 1, ToolsConfig.HotbarSlots do
		local button = createSlot(slot, tostring(slot), hotbarFrame)
		slots[slot] = button
		bindSlot(slot, button, `Slot{slot}`)
		GameInput.onPressed(`Slot{slot}`, function()
			equip(slot)
		end)
		player:GetAttributeChangedSignal(`Slot{slot}`):Connect(renderHotbar)
	end
	player:GetAttributeChangedSignal("Carrying"):Connect(renderHotbar)
	player:GetAttributeChangedSignal(FreeResources.Attribute):Connect(renderHotbar)
	for _, resource in ResourcesConfig.Order do
		player:GetAttributeChangedSignal(`Bag_{resource}`):Connect(function()
			renderHotbar()
			renderBagCount()
		end)
		player:GetAttributeChangedSignal(`BagMax_{resource}`):Connect(renderBagCount)
	end
	renderBagCount()
	watch("EquippedSlot", renderHotbar)
	watch("SlotCount", syncExtraSlots)
end

local function onNotify(data: any)
	if data.Type == "ToolPickup" then
		local tool = ToolsConfig.Tools[data.ToolId]
		if data.Error then
			Feed.push(Text.Errors[data.Error] or data.Error)
		else
			Feed.push(Text.Feed.ToolFound:format(tool.DisplayName), ToolsConfig.TierColors[tool.Tier])
		end
		return
	elseif data.Type == "ToolsDropped" then
		Feed.push(Text.Feed.ToolsDropped:format(data.Name))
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
	task.spawn(Icons.preload)
	-- Hotbar sendiri menggantikan Backpack bawaan.
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)

	bindHud()
	GameInput.onPressed("NextSlot", nextSlot)
	GameInput.onPressed("Eat", function()
		InventoryClient.request("Eat")
	end)
	Net.event("GameNotify").OnClientEvent:Connect(onNotify)
end

return InventoryHudController
