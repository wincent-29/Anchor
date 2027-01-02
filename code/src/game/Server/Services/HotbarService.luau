--!strict
-- HotbarService: slot tool pemain (terbatas) & tool yang sedang dipegang.
-- Kontrak: Attribute Player "Slot1".."SlotN" = ToolId ("" bila kosong), "SlotCount" = N, "EquippedSlot" = nomor slot (0 = tangan
--   kosong). Karakter > Model "EquippedTool" (dibuat ToolFactory).
-- Slot di atas HotbarSlots (alat uji Unlimited Slots) = StringValue di folder EquippedTool.ExtraFolder.
-- Semua pemain selalu punya Config.Tools.StarterTools; tool bawaan tidak hilang saat mati.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local ToolFactory = require(script.Parent.Parent.World.ToolFactory)
local GameSessionService = require(script.Parent.GameSessionService)

local ToolsConfig = Config.Tools

type Hotbar = { Slots: { string }, Equipped: number, Model: Model?, Unlimited: boolean }

local HotbarService = {}

local hotbars: { [Player]: Hotbar } = {}

-- Slot tambahan: buat/isi StringValue sebanyak slot yang ada, buang sisanya.
local function publishExtra(player: Player, hotbar: Hotbar)
	local folder = player:FindFirstChild(EquippedTool.ExtraFolder)
	if #hotbar.Slots <= ToolsConfig.HotbarSlots then
		if folder then
			folder:Destroy()
		end
		return
	end
	local parent = folder or Instance.new("Folder")
	parent.Name = EquippedTool.ExtraFolder
	for index = ToolsConfig.HotbarSlots + 1, #hotbar.Slots do
		local name = `Slot{index}`
		local value = (parent:FindFirstChild(name) or Instance.new("StringValue")) :: StringValue
		value.Name = name
		value.Value = hotbar.Slots[index]
		value.Parent = parent
	end
	parent.Parent = player
end

local function publish(player: Player, hotbar: Hotbar)
	for index = 1, ToolsConfig.HotbarSlots do
		player:SetAttribute(`Slot{index}`, hotbar.Slots[index])
	end
	publishExtra(player, hotbar)
	player:SetAttribute("SlotCount", #hotbar.Slots)
	player:SetAttribute("EquippedSlot", hotbar.Equipped)
end

local function unequip(hotbar: Hotbar)
	hotbar.Equipped = 0
	if hotbar.Model then
		hotbar.Model:Destroy()
		hotbar.Model = nil
	end
end

-- Buang slot tambahan (Unlimited Slots), sisakan slot biasa.
local function trim(hotbar: Hotbar)
	if hotbar.Equipped > ToolsConfig.HotbarSlots then
		unequip(hotbar)
	end
	for index = #hotbar.Slots, ToolsConfig.HotbarSlots + 1, -1 do
		hotbar.Slots[index] = nil
	end
end

local function onMember(player: Player)
	local hotbar: Hotbar = {
		Slots = table.create(ToolsConfig.HotbarSlots, ""),
		Equipped = 0,
		Model = nil,
		Unlimited = false,
	}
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
	local free = table.find(hotbar.Slots, "") or (if hotbar.Unlimited then #hotbar.Slots + 1 else nil)
	if not free then
		return false
	end
	hotbar.Slots[free] = toolId
	publish(player, hotbar)
	return true
end

-- Ambil tool yang ditemukan di pulau. Tool yang sama dengan tier lebih rendah langsung digantikan di slotnya,
-- supaya Hotbar tidak penuh barang lama.
function HotbarService:PickUp(player: Player, toolId: string): (boolean, string?)
	local hotbar = hotbars[player]
	local found = ToolsConfig.Tools[toolId]
	if not hotbar or not found then
		return false, "Unavailable"
	end
	-- Unlimited Slots: semua tier boleh dimiliki bersamaan, hanya salinan persis yang ditolak.
	if hotbar.Unlimited then
		if table.find(hotbar.Slots, toolId) then
			return false, "AlreadyOwned"
		end
		return HotbarService:GiveTool(player, toolId), nil
	end
	for index, ownedId in hotbar.Slots do
		local owned = ToolsConfig.Tools[ownedId]
		if owned and owned.Weapon == found.Weapon then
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

-- Tool bawaan dengan jenis yang sama ("CutlassT3" -> "CutlassT1"); nil bila jenis itu bukan bawaan.
local function starterOf(toolId: string): string?
	for _, starterId in ToolsConfig.StarterTools do
		if ToolsConfig.Tools[starterId].Weapon == ToolsConfig.Tools[toolId].Weapon then
			return starterId
		end
	end
	return nil
end

-- Tool di `slot` yang boleh dijatuhkan sendiri; tool bawaan selalu dimiliki, jadi ditolak.
function HotbarService:GetDroppable(player: Player, slot: number): (string?, string?)
	local hotbar = hotbars[player]
	local toolId = if hotbar then hotbar.Slots[slot] else nil
	if not toolId or toolId == "" then
		return nil, "Unavailable"
	elseif table.find(ToolsConfig.StarterTools, toolId) then
		return nil, "KeepStarter"
	end
	return toolId, nil
end

-- Keluarkan isi slot. Jenis bawaan kembali ke tier bawaannya supaya pemain selalu punya senjata & sekop.
function HotbarService:Remove(player: Player, slot: number)
	local hotbar = hotbars[player]
	if not hotbar or not hotbar.Slots[slot] or hotbar.Slots[slot] == "" then
		return
	end
	if hotbar.Equipped == slot then
		unequip(hotbar)
	end
	local starterId = starterOf(hotbar.Slots[slot])
	hotbar.Slots[slot] = if starterId and not table.find(hotbar.Slots, starterId) then starterId else ""
	publish(player, hotbar)
end

-- Pemain keluar: hapus Hotbar-nya. Mengembalikan tool hasil temuan (tanpa tool bawaan) untuk dijatuhkan.
function HotbarService:Release(player: Player): { string }
	local hotbar = hotbars[player]
	local found: { string } = {}
	if hotbar then
		hotbars[player] = nil
		unequip(hotbar)
		trim(hotbar) -- tool uji di slot tambahan tidak ikut jatuh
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
	trim(hotbar)
	for index in hotbar.Slots do
		hotbar.Slots[index] = ToolsConfig.StarterTools[index] or ""
	end
	publish(player, hotbar)
end

-- Alat uji (DevService): slot bertambah sesuai kebutuhan. Dimatikan = slot tambahan dibuang.
function HotbarService:SetUnlimited(player: Player, on: boolean)
	local hotbar = hotbars[player]
	if not hotbar then
		return
	end
	hotbar.Unlimited = on
	player:SetAttribute(EquippedTool.UnlimitedAttribute, on)
	if not on then
		trim(hotbar)
	end
	publish(player, hotbar)
end

-- Nomor slot yang berisi tool ini; nil bila tidak punya.
function HotbarService:FindSlot(player: Player, toolId: string): number?
	local hotbar = hotbars[player]
	return if hotbar then table.find(hotbar.Slots, toolId) else nil
end

function HotbarService:GetSlot(player: Player, slot: number): string?
	local hotbar = hotbars[player]
	local toolId = if hotbar then hotbar.Slots[slot] else nil
	return if toolId and toolId ~= "" then toolId else nil
end

-- Ganti tool di `slot` (dipakai Blacksmith saat menaikkan tier). Bila sedang dipegang, langsung pasang ulang modelnya.
function HotbarService:SetSlot(player: Player, slot: number, toolId: string): boolean
	local hotbar = hotbars[player]
	local info = ToolsConfig.Tools[toolId]
	if not hotbar or not info or not hotbar.Slots[slot] then
		return false
	end
	hotbar.Slots[slot] = toolId
	if hotbar.Equipped == slot then
		local character = player.Character
		if hotbar.Model then
			hotbar.Model:Destroy()
			hotbar.Model = nil
		end
		if character then
			hotbar.Model = ToolFactory.attach(character, info)
		end
	end
	publish(player, hotbar)
	return true
end

-- Tukar posisi dua slot Hotbar (drag-to-swap dari klien).
function HotbarService:SwapSlots(player: Player, fromSlot: number, toSlot: number): (boolean, string?)
	local hotbar = hotbars[player]
	if not hotbar or fromSlot == toSlot or not hotbar.Slots[fromSlot] or not hotbar.Slots[toSlot] then
		return false, "Invalid"
	end
	hotbar.Slots[fromSlot], hotbar.Slots[toSlot] = hotbar.Slots[toSlot], hotbar.Slots[fromSlot]
	if hotbar.Equipped == fromSlot then
		hotbar.Equipped = toSlot
	elseif hotbar.Equipped == toSlot then
		hotbar.Equipped = fromSlot
	end
	publish(player, hotbar)
	return true, nil
end

-- Pegang tool di `slot`; slot yang sama atau 0 = simpan tool.
function HotbarService:Equip(player: Player, slot: number): (boolean, string?)
	local hotbar = hotbars[player]
	local character = player.Character
	if not hotbar or not character or not CharacterCheck.aliveRoot(player) then
		return false, "Unavailable"
	end
	if player:GetAttribute("Carrying") then
		return false, "HandsFull"
	end
	local previous = hotbar.Equipped
	unequip(hotbar)
	local toolId = hotbar.Slots[slot]
	if slot ~= previous and toolId and toolId ~= "" then
		local model = ToolFactory.attach(character, ToolsConfig.Tools[toolId])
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
