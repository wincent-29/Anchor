--!strict
-- StorageService: stok kru di kapal. Semua barrel kapal membuka stok yang SAMA (slot bertumpuk).
-- Kontrak:
--   ReplicatedStorage > Configuration "ShipStorage" (Attribute "Item_<Resource>" = jumlah, "Slots").
--   Kapal > Part "StorageBarrel" (Tag "ShipStorage") > ProximityPrompt "StoragePrompt" (klien membuka panel).
-- * Pemain mati / keluar sesi: isi Bag kembali ke stok kapal (yang tidak muat hilang).
-- * Kapal tenggelam (RespawnCount naik): seluruh stok hilang.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local GameSessionService = require(script.Parent.GameSessionService)
local InventoryService = require(script.Parent.InventoryService)
local ShipService = require(script.Parent.ShipService)

local ResourcesConfig = Config.Resources
local ShipsConfig = Config.Ships

local STORAGE_TAG = "ShipStorage"
local BARREL_NAME = "StorageBarrel"
local PROMPT_MARGIN = 3 -- prompt muncul sedikit lebih dekat dari batas validasi server

local StorageService = {}

local stock: { [string]: number } = {}
local replicated: Configuration
local handled: { [Player]: boolean } = {}

local function slotCount(): number
	local ship = ShipService:GetSessionShip()
	local shipId = ship and ship:GetAttribute("ShipId")
	local stats = ShipsConfig.Stats[if type(shipId) == "string" then shipId else ShipsConfig.DefaultShipId]
		or ShipsConfig.Stats[ShipsConfig.DefaultShipId]
	return stats.StorageSlots
end

local function stackSize(resource: string): number
	return (ResourcesConfig.Items :: any)[resource].BarrelStack
end

local function room(resource: string): number
	return Stacks.room(stock, resource, stackSize, slotCount())
end

local function publish()
	for _, resource in ResourcesConfig.Order do
		replicated:SetAttribute(`Item_{resource}`, stock[resource])
	end
	replicated:SetAttribute("Slots", slotCount())
end

local function setupBarrels(ship: Model)
	local hull = ship.PrimaryPart :: BasePart
	local barrels: { BasePart } = {}
	for _, child in ship:GetDescendants() do
		if child:IsA("BasePart") and child.Name == BARREL_NAME then
			table.insert(barrels, child)
		end
	end
	if #barrels == 0 then
		-- GREYBOX sampai model kapal final punya barrel sendiri.
		local barrel = PropFactory.shipBarrel()
		barrel.Name = BARREL_NAME
		barrel.CFrame = hull.CFrame * CFrame.new(ResourcesConfig.ShipBarrelOffset) * barrel.CFrame.Rotation
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = hull
		weld.Part1 = barrel
		weld.Parent = barrel
		barrel.Parent = ship
		table.insert(barrels, barrel)
	end
	for _, barrel in barrels do
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "StoragePrompt"
		prompt.ActionText = "Open Storage"
		prompt.ObjectText = "Ship Supplies"
		prompt.MaxActivationDistance = ResourcesConfig.ShipStorageDistance - PROMPT_MARGIN
		prompt.RequiresLineOfSight = false
		prompt.Parent = barrel
		CollectionService:AddTag(barrel, STORAGE_TAG)
	end
end

-- Pindahkan seluruh isi Bag ke stok kapal (mati / keluar sesi). Yang tidak muat hilang.
local function emptyBag(player: Player)
	for _, resource in ResourcesConfig.Order do
		local held = InventoryService:GetAmount(player, resource)
		local moved = math.min(room(resource), held)
		if held > 0 and InventoryService:Remove(player, resource, held) then
			stock[resource] += moved
		end
	end
	publish()
end

local function watchCharacter(player: Player, character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid and humanoid:IsA("Humanoid") then
		humanoid.Died:Once(function()
			emptyBag(player)
		end)
	end
end

local function onMember(player: Player)
	if handled[player] then
		return
	end
	handled[player] = true
	player.CharacterAdded:Connect(function(character)
		watchCharacter(player, character)
	end)
	if player.Character then
		task.spawn(watchCharacter, player, player.Character)
	end
end

function StorageService:Init()
	for _, resource in ResourcesConfig.Order do
		stock[resource] = (ResourcesConfig.ShipStartingStock :: any)[resource] or 0
	end
	replicated = Instance.new("Configuration")
	replicated.Name = "ShipStorage"
	publish()
	replicated.Parent = ReplicatedStorage

	GameSessionService.MemberJoined:Connect(onMember)
	Players.PlayerRemoving:Connect(function(player)
		emptyBag(player)
		handled[player] = nil
	end)
end

function StorageService:Start()
	for _, player in Players:GetPlayers() do
		if GameSessionService:IsMember(player) then
			onMember(player)
		end
	end

	local ship = ShipService:GetSessionShip()
	while not ship do
		task.wait(0.5)
		ship = ShipService:GetSessionShip()
	end
	setupBarrels(ship)
	publish()

	local controls = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder)
	local control = controls:WaitForChild(ship.Name)
	control:GetAttributeChangedSignal("RespawnCount"):Connect(function()
		for _, resource in ResourcesConfig.Order do
			stock[resource] = 0
		end
		publish()
	end)
end

-- ===== API Publik (server) =====

-- Jarak pemain ke barrel dicek TransferService.
function StorageService:GetEndpoint(): Stacks.Endpoint
	return {
		get = function(resource)
			return stock[resource]
		end,
		room = room,
		change = function(resource, delta)
			stock[resource] += delta
			publish()
		end,
	}
end

return StorageService
