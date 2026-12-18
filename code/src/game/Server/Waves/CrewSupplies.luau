--!strict
-- Persediaan seluruh kru = stok kapal + Backpack semua pemain + tas kru AI, dan nilai harta yang dibawa.

local Players = game:GetService("Players")

local Bag = require(script.Parent.Parent.CrewAi.Bag)
local Services = script.Parent.Parent.Services
local InventoryService = require(Services.InventoryService)
local StorageService = require(Services.StorageService)
local TreasureItemService = require(Services.TreasureItemService)

local CrewSupplies = {}

function CrewSupplies.total(resource: string): number
	local amount = StorageService:GetEndpoint().get(resource)
	for _, player in Players:GetPlayers() do
		amount += InventoryService:GetAmount(player, resource)
	end
	return amount + Bag.total(resource)
end

-- Total Gold dari peti di kapal & yang sedang dipegang.
function CrewSupplies.treasureGold(): number
	local gold = 0
	for _, entry in TreasureItemService:GetSecured() do
		gold += (entry:GetAttribute("Gold") or 0) :: number
	end
	return gold
end

return CrewSupplies
