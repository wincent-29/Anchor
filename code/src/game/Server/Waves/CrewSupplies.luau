--!strict
-- Persediaan seluruh kru = stok kapal + Backpack semua pemain, dan nilai harta yang dibawa.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Services = script.Parent.Parent.Services
local InventoryService = require(Services.InventoryService)
local ShipService = require(Services.ShipService)
local StorageService = require(Services.StorageService)
local TreasureItemService = require(Services.TreasureItemService)

local ResourcesConfig = Config.Resources

local CrewSupplies = {}

function CrewSupplies.total(resource: string): number
	local amount = StorageService:GetEndpoint().get(resource)
	for _, player in Players:GetPlayers() do
		amount += InventoryService:GetAmount(player, resource)
	end
	return amount
end

-- Total Gold dari peti di kapal & yang sedang dipegang.
function CrewSupplies.treasureGold(): number
	local gold = 0
	for _, entry in TreasureItemService:GetSecured() do
		gold += (entry:GetAttribute("Gold") or 0) :: number
	end
	return gold
end

-- 0..1 slot stok kapal yang terpakai.
function CrewSupplies.storageRatio(): number
	local stock = StorageService:GetEndpoint()
	local used = 0
	for _, resource in ResourcesConfig.Order do
		used += math.ceil(stock.get(resource) / (ResourcesConfig.Items :: any)[resource].BarrelStack)
	end
	return math.clamp(used / ShipService:GetStats().StorageSlots, 0, 1)
end

return CrewSupplies
