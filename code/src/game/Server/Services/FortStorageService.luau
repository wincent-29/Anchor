--!strict
-- FortStorageService: stok bersama Fortress. Semua barrel (4 per lantai) membuka stok yang sama. Selalu ada, tanpa
-- batas slot, dan tidak hilang saat kapal tenggelam.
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

local BarrelsConfig = Config.Fortress.Barrels
local PROMPT_MARGIN = 3 -- prompt muncul sedikit lebih dekat dari batas validasi server

local FortStorageService = {}
FortStorageService.Tag = "FortStorage"

local stock = CrewStock.new("FortStorage", function(used)
	return used + BarrelsConfig.SpareSlots
end)

function FortStorageService:Start()
	local top = WorldService:GetFortressTop()
	for id, place in BarrelsConfig.Places do
		local base = top * CFrame.new(place.Position) * CFrame.Angles(0, math.rad(place.Yaw or 0), 0)
		local barrel = PropFactory.fortBarrel(base, BarrelsConfig.Height, BarrelsConfig.Diameter, BarrelsConfig.Color)
		barrel:SetAttribute("PlaceId", id)
		Prompts.create(barrel, {
			Name = "StoragePrompt",
			ActionText = "Open Storage",
			ObjectText = "Fort Barrel",
			MaxActivationDistance = Config.Resources.ShipStorageDistance - PROMPT_MARGIN,
		})
		CollectionService:AddTag(barrel, FortStorageService.Tag)
		barrel.Parent = ContainerService:GetPropsFolder()
	end
end

function FortStorageService:GetEndpoint(): Stacks.Endpoint
	return stock:endpoint()
end

return FortStorageService
