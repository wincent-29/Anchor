--!strict
-- Persediaan seluruh kru = stok kapal + Backpack semua pemain + tas kru AI.

local Players = game:GetService("Players")

local Bag = require(script.Parent.Parent.CrewAi.Bag)
local Services = script.Parent.Parent.Services
local InventoryService = require(Services.InventoryService)
local StorageService = require(Services.StorageService)

local CrewSupplies = {}

function CrewSupplies.total(resource: string): number
	local amount = StorageService:GetEndpoint().get(resource)
	for _, player in Players:GetPlayers() do
		amount += InventoryService:GetAmount(player, resource)
	end
	return amount + Bag.total(resource)
end

return CrewSupplies
