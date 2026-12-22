--!strict
-- Tool yang sedang dipegang pemain, dibaca dari Attribute Player (HotbarService). Dipakai server & klien.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local ToolsConfig = Config.Tools
local ToolSkillsConfig = Config.ToolSkills

local EquippedTool = {}

-- Alat uji "Unlimited Slots" di panel DEV (bool, hanya ditulis HotbarService).
EquippedTool.UnlimitedAttribute = "DevUnlimitedSlots"

-- Folder di Player berisi StringValue "Slot5", "Slot6", ...: isi slot tambahan. Bukan Attribute, karena total
-- Attribute Player juga dibatasi 1024 byte (habis di sekitar 25 slot).
EquippedTool.ExtraFolder = "ExtraSlots"

-- ToolId di slot ini ("" atau nil bila kosong).
function EquippedTool.toolId(player: Player, slot: number): string?
	if slot <= ToolsConfig.HotbarSlots then
		return player:GetAttribute(`Slot{slot}`) :: string?
	end
	local folder = player:FindFirstChild(EquippedTool.ExtraFolder)
	local value = folder and folder:FindFirstChild(`Slot{slot}`)
	return if value and value:IsA("StringValue") then value.Value else nil
end

-- Jumlah slot Hotbar pemain ini sekarang (lebih dari HotbarSlots hanya saat Unlimited Slots menyala).
function EquippedTool.slotCount(player: Player): number
	return (player:GetAttribute("SlotCount") or ToolsConfig.HotbarSlots) :: number
end

-- Slot penyimpan cooldown skill tool yang dipegang. Slot tambahan berbagi dengan slot biasa (5 = 1, 6 = 2, ...)
-- karena Attribute karakter yang diprediksi dibatasi 1024 byte.
function EquippedTool.cooldownSlot(player: Player): number
	local slot = math.max((player:GetAttribute("EquippedSlot") or 1) :: number, 1)
	return (slot - 1) % ToolsConfig.HotbarSlots + 1
end

function EquippedTool.info(player: Player): any?
	local slot = player:GetAttribute("EquippedSlot") :: number?
	local toolId = slot and EquippedTool.toolId(player, slot)
	return if toolId then ToolsConfig.Tools[toolId] else nil
end

-- (nama skill, datanya) bila tool yang dipegang punya Active Skill.
function EquippedTool.skill(player: Player): (string?, any?)
	local tool = EquippedTool.info(player)
	local skillId = if tool then tool.Skill else nil
	if not skillId then
		return nil, nil
	end
	return skillId, ToolSkillsConfig[skillId]
end

return EquippedTool
