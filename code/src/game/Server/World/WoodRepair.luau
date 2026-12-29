--!strict
-- Menambal lubang dengan Wood dari Backpack (lubang kapal, retakan Fortress).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Net = require(ReplicatedStorage.Shared.Net)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local InventoryService = require(script.Parent.Parent.Services.InventoryService)

local WOOD = "Wood"

local WoodRepair = {}

-- Ambil Wood untuk menutup sampai `level` tingkat. Mengembalikan jumlah tingkat yang terbayar (0 = tidak punya Wood,
-- pemain diberi tahu).
function WoodRepair.pay(player: Player, level: number, woodPerLevel: number): number
	local fixed = math.min(level, math.floor(InventoryService:GetSpendable(player, WOOD) / woodPerLevel))
	if fixed <= 0 then
		Net.event("GameNotify"):FireClient(player, { Type = "RepairFailed", Error = "NoWood" })
		return 0
	end
	if not InventoryService:Remove(player, WOOD, fixed * woodPerLevel) then
		return 0
	end
	PlayerDataService:IncrementStat(player, "Repairs", fixed)
	return fixed
end

return WoodRepair
