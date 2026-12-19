--!strict
-- TransferService: satu aturan pindah resource untuk semua panel (container pulau, barrel kapal, teman kru, tas kru AI).
-- Dipanggil InventoryActionService dengan { Target: Instance, Take: boolean, Resource: string? (nil = semua) }.
-- Dari Bag teman kru tidak bisa diambil; hanya bisa memberi.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local ContainerService = require(script.Parent.ContainerService)
local CrewAiService = require(script.Parent.CrewAiService)
local FortStorageService = require(script.Parent.FortStorageService)
local GameSessionService = require(script.Parent.GameSessionService)
local InventoryService = require(script.Parent.InventoryService)
local StorageService = require(script.Parent.StorageService)

local ResourcesConfig = Config.Resources

type Endpoint = Stacks.Endpoint

local TransferService = {}

-- Tempat penyimpanan milik `target` bila pemain boleh mengaksesnya sekarang.
local function resolve(player: Player, target: Instance, take: boolean): (Endpoint?, string?)
	if not CharacterCheck.aliveRoot(player) then
		return nil, "Unavailable"
	end
	if target:IsA("Player") then
		if take or target == player or not GameSessionService:IsMember(target) then
			return nil, "Invalid"
		end
		local root = CharacterCheck.aliveRoot(target)
		if not root or not CharacterCheck.isNear(player, root.Position, ResourcesConfig.Bag.GiveDistance) then
			return nil, "TooFar"
		end
		return InventoryService:GetEndpoint(target), nil
	end
	if target:IsA("Model") and CollectionService:HasTag(target, "CrewAi") then
		if not CharacterCheck.isNear(player, target:GetPivot().Position, ResourcesConfig.Bag.GiveDistance) then
			return nil, "TooFar"
		end
		return CrewAiService:GetBag(target), "Unavailable"
	end
	local fort = CollectionService:HasTag(target, FortStorageService.Tag)
	if target:IsA("BasePart") and (fort or CollectionService:HasTag(target, "ShipStorage")) then
		if not CharacterCheck.isNear(player, target.Position, ResourcesConfig.ShipStorageDistance) then
			return nil, "TooFar"
		end
		if fort then
			local prompt = target:FindFirstChild("StoragePrompt")
			if not prompt or not prompt:IsA("ProximityPrompt") or not prompt.Enabled then
				return nil, "Unavailable" -- Storehouse sedang rusak
			end
			return FortStorageService:GetEndpoint(), nil
		end
		return StorageService:GetEndpoint(), nil
	end
	if target:IsA("Model") and CollectionService:HasTag(target, "ResourceContainer") then
		if not CharacterCheck.isNear(player, target:GetPivot().Position, ResourcesConfig.Container.PanelDistance) then
			return nil, "TooFar"
		end
		if not take and target:GetAttribute("AcceptsItems") ~= true then
			return nil, "Invalid"
		end
		return ContainerService:GetEndpoint(target), nil
	end
	return nil, "Invalid"
end

function TransferService:Transfer(player: Player, request: any): (boolean, string?)
	local take: boolean, target: Instance = request.Take, request.Target
	local other, problem = resolve(player, target, take)
	if not other then
		return false, problem or "Invalid"
	end
	local bag = InventoryService:GetEndpoint(player)
	local from, to = bag, other
	if take then
		from, to = other, bag
	end

	local moved: { [string]: number } = {}
	local anyAvailable = false
	for _, resource in if request.Resource then { request.Resource } else ResourcesConfig.Order do
		local available = from.get(resource)
		anyAvailable = anyAvailable or available > 0
		local amount = math.min(available, to.room(resource))
		if amount > 0 then
			from.change(resource, -amount)
			to.change(resource, amount)
			moved[resource] = amount
		end
	end

	if next(moved) == nil then
		if not anyAvailable then
			return false, if take then "Empty" else "NothingToStore"
		end
		return false, if take then "BagFull" else "TargetFull"
	end
	if target:IsA("Player") then
		Net.event("GameNotify"):FireClient(target, { Type = "Received", From = player.DisplayName, Resources = moved })
	end
	return true, nil
end

return TransferService
