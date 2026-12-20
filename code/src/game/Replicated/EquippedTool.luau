--!strict
-- Tool yang sedang dipegang pemain, dibaca dari Attribute Player (HotbarService). Dipakai server & klien.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local ToolsConfig = Config.Tools
local ToolSkillsConfig = Config.ToolSkills

local EquippedTool = {}

function EquippedTool.info(player: Player): any?
	local slot = player:GetAttribute("EquippedSlot")
	local toolId = slot and player:GetAttribute(`Slot{slot}`)
	return if type(toolId) == "string" then ToolsConfig.Tools[toolId] else nil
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
