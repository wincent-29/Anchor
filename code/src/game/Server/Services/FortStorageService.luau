--!strict
-- FortStorageService: stok bersama di Storehouse Fortress. Selalu ada, tanpa batas slot, dan tidak hilang saat kapal
-- tenggelam.
-- Kontrak: ReplicatedStorage > Configuration "FortStorage"; Workspace.World.Props > Part "FortBarrel" (Tag
--   "FortStorage") > ProximityPrompt "StoragePrompt" (klien membuka panel).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewStock = require(script.Parent.Parent.World.CrewStock)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local WorldService = require(script.Parent.WorldService)

local StorehouseConfig = Config.Fortress.Storehouse
local PROMPT_MARGIN = 3 -- prompt muncul sedikit lebih dekat dari batas validasi server

local FortStorageService = {}
FortStorageService.Tag = "FortStorage"

local stock = CrewStock.new("FortStorage", function(used)
	return used + StorehouseConfig.SpareSlots
end)

function FortStorageService:Start()
	local barrel = PropFactory.shipBarrel()
	barrel.Name = "FortBarrel"
	barrel.Anchored = true
	barrel.CFrame = WorldService:GetFortressTop()
		* CFrame.new(StorehouseConfig.Offset + Vector3.new(0, barrel.Size.X / 2, 0))
		* barrel.CFrame.Rotation
	Prompts.create(barrel, {
		Name = "StoragePrompt",
		ActionText = "Open Storage",
		ObjectText = "Storehouse",
		MaxActivationDistance = Config.Resources.ShipStorageDistance - PROMPT_MARGIN,
	})
	CollectionService:AddTag(barrel, FortStorageService.Tag)
	barrel.Parent = ContainerService:GetPropsFolder()
end

function FortStorageService:GetEndpoint(): Stacks.Endpoint
	return stock:endpoint()
end

return FortStorageService
