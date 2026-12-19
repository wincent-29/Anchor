--!strict
-- Perbaikan bangunan dengan Wood dari Backpack (HP Fortress, Titik Bangun).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Net = require(ReplicatedStorage.Shared.Net)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local InventoryService = require(script.Parent.Parent.Services.InventoryService)

local WOOD = "Wood"

local WoodRepair = {}

export type Rules = { HealthPerWood: number, WoodPerUse: number }

-- Ambil Wood secukupnya untuk `missing` HP. Mengembalikan HP yang pulih (0 = tidak punya Wood, pemain diberi tahu).
function WoodRepair.use(player: Player, missing: number, rules: Rules): number
	local wood =
		math.min(math.ceil(missing / rules.HealthPerWood), rules.WoodPerUse, InventoryService:GetAmount(player, WOOD))
	if wood <= 0 then
		Net.event("GameNotify"):FireClient(player, { Type = "RepairFailed", Error = "NoWood" })
		return 0
	end
	if not InventoryService:Remove(player, WOOD, wood) then
		return 0
	end
	PlayerDataService:IncrementStat(player, "Repairs", wood)
	return wood * rules.HealthPerWood
end

return WoodRepair
