--!strict
-- FortStorageService: stok bersama di Fortress. Semua Storehouse membuka stok yang SAMA; slotnya dijumlahkan.
-- Kontrak: ReplicatedStorage > Configuration "FortStorage"; Part "FortBarrel" bertag "FortStorage" > ProximityPrompt
--   "StoragePrompt" (klien membuka panel). Storehouse hilang atau rusak: isinya tetap ada, hanya tidak bisa dibuka.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewStock = require(script.Parent.Parent.World.CrewStock)

local PROMPT_MARGIN = 3 -- prompt muncul sedikit lebih dekat dari batas validasi server

local FortStorageService = {}
FortStorageService.Tag = "FortStorage"

local slots = 0
local stock = CrewStock.new("FortStorage", function()
	return slots
end)

function FortStorageService:SetSlots(amount: number)
	if amount ~= slots then
		slots = amount
		stock:publish()
	end
end

function FortStorageService:AddBarrel(barrel: BasePart)
	Prompts.create(barrel, {
		Name = "StoragePrompt",
		ActionText = "Open Storage",
		ObjectText = "Storehouse",
		MaxActivationDistance = Config.Resources.ShipStorageDistance - PROMPT_MARGIN,
	})
	CollectionService:AddTag(barrel, FortStorageService.Tag)
end

function FortStorageService:GetEndpoint(): Stacks.Endpoint
	return stock:endpoint()
end

return FortStorageService
