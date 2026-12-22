--!strict
-- HotbarService: slot tool pemain (terbatas) & tool yang sedang dipegang.
-- Kontrak: Attribute Player "Slot1".."SlotN" = ToolId ("" bila kosong), "EquippedSlot" = nomor slot (0 = tangan
--   kosong). Karakter > Model "EquippedTool" (dibuat ToolFactory).
-- Semua pemain selalu punya Config.Tools.StarterTools; tool bawaan tidak hilang saat mati.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local ToolFactory = require(script.Parent.Parent.World.ToolFactory)
local GameSessionService = require(script.Parent.GameSessionService)

local ToolsConfig = Config.Tools

type Hotbar = { Slots: { string }, Equipped: number, Model: Model? }

local HotbarService = {}

local hotbars: { [Player]: Hotbar } = {}

local function publish(player: Player, hotbar: Hotbar)
	for index, toolId in hotbar.Slots do
		player:SetAttribute(`Slot{index}`, toolId)
	end
	player:SetAttribute("EquippedSlot", hotbar.Equipped)
end

local function unequip(hotbar: Hotbar)
	hotbar.Equipped = 0
	if hotbar.Model then
		hotbar.Model:Destroy()
		hotbar.Model = nil
	end
end

local function onMember(player: Player)
	local hotbar: Hotbar = { Slots = table.create(ToolsConfig.HotbarSlots, ""), Equipped = 0, Model = nil }
	hotbars[player] = hotbar
	for _, toolId in ToolsConfig.StarterTools do
		HotbarService:GiveTool(player, toolId)
	end
	publish(player, hotbar)
	player.CharacterAdded:Connect(function()
		unequip(hotbar)
		publish(player, hotbar)
	end)
end

function HotbarService:Init()
	GameSessionService:OnMember(onMember)
end

-- ===== API Publik (server) =====

-- false bila tool tidak dikenal atau Hotbar penuh.
function HotbarService:GiveTool(player: Player, toolId: string): boolean
	local hotbar = hotbars[player]
	if not hotbar or not ToolsConfig.Tools[toolId] then
		return false
	end
	local free = table.find(hotbar.Slots, "")
	if not free then
		return false
	end
	hotbar.Slots[free] = toolId
	publish(player, hotbar)
	return true
end

-- Ambil tool yang ditemukan di pulau. Tool sejenis yang tier-nya lebih rendah langsung digantikan di slotnya,
-- supaya Hotbar tidak penuh barang lama.
function HotbarService:PickUp(player: Player, toolId: string): (boolean, string?)
	local hotbar = hotbars[player]
	local found = ToolsConfig.Tools[toolId]
	if not hotbar or not found then
		return false, "Unavailable"
	end
	for index, ownedId in hotbar.Slots do
		local owned = ToolsConfig.Tools[ownedId]
		if owned and owned.Kind == found.Kind then
			if owned.Tier >= found.Tier then
				return false, "AlreadyOwned"
			end
			if hotbar.Equipped == index then
				unequip(hotbar)
			end
			hotbar.Slots[index] = toolId
			publish(player, hotbar)
			return true, nil
		end
	end
	if not HotbarService:GiveTool(player, toolId) then
		return false, "HotbarFull"
	end
	return true, nil
end

-- Pemain keluar: hapus Hotbar-nya. Mengembalikan tool hasil temuan (tanpa tool bawaan) untuk dijatuhkan.
function HotbarService:Release(player: Player): { string }
	local hotbar = hotbars[player]
	local found: { string } = {}
	if hotbar then
		hotbars[player] = nil
		unequip(hotbar)
		for _, toolId in hotbar.Slots do
			if toolId ~= "" and not table.find(ToolsConfig.StarterTools, toolId) then
				table.insert(found, toolId)
			end
		end
	end
	return found
end

-- Alat uji (DevService): kembali ke tool bawaan saja.
function HotbarService:Reset(player: Player)
	local hotbar = hotbars[player]
	if not hotbar then
		return
	end
	unequip(hotbar)
	for index in hotbar.Slots do
		hotbar.Slots[index] = ToolsConfig.StarterTools[index] or ""
	end
	publish(player, hotbar)
end

-- Pegang tool di `slot`; slot yang sama atau 0 = simpan tool.
function HotbarService:Equip(player: Player, slot: number): (boolean, string?)
	local hotbar = hotbars[player]
	local character = player.Character
	if not hotbar or not character or not CharacterCheck.aliveRoot(player) then
		return false, "Unavailable"
	end
	if player:GetAttribute("CarryingTreasure") then
		return false, "HandsFull"
	end
	local previous = hotbar.Equipped
	unequip(hotbar)
	local toolId = hotbar.Slots[slot]
	if slot ~= previous and toolId and toolId ~= "" then
		local model = ToolFactory.attach(character, toolId, ToolsConfig.Tools[toolId].Kind)
		if model then
			hotbar.Equipped = slot
			hotbar.Model = model
		end
	end
	publish(player, hotbar)
	return true, nil
end

function HotbarService:Unequip(player: Player)
	local hotbar = hotbars[player]
	if hotbar then
		unequip(hotbar)
		publish(player, hotbar)
	end
end

function HotbarService:GetEquipped(player: Player): ToolsTypes.ToolInfo?
	local hotbar = hotbars[player]
	if not hotbar or hotbar.Equipped == 0 then
		return nil
	end
	return ToolsConfig.Tools[hotbar.Slots[hotbar.Equipped]]
end

return HotbarService
