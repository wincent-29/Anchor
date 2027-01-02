--!strict
-- Blacksmith: naikkan tier tool (T1 -> T4) dengan Gold. Angka biaya ada di Balancing/LootAndEconomy.
-- Stat tiap tier tetap di ToolsConfig; Active Skill di ToolSkillsConfig / Config/Moves.

local LootAndEconomy = require(script.Parent.Balancing.LootAndEconomy)

return {
	MaxTier = 4,
	Gold = LootAndEconomy.ToolUpgradeGold :: { [number]: number },
	PromptDistance = 8, -- studs
	CloseDistance = 14, -- panel menutup otomatis bila pemain menjauh lewat ini (studs)
	DistanceTolerance = 4, -- toleransi jarak server (studs)
	-- Cadangan bila Stalls.BlacksmithSpot belum ada di Model Fortress.
	FallbackOffset = Vector3.new(-32, 0, -24),
}
