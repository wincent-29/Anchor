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
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewStock = require(script.Parent.Parent.World.CrewStock)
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

local handled: { [Player]: boolean } = {}

local function slotCount(): number
	local ship = ShipService:GetSessionShip()
	local shipId = ship and ship:GetAttribute("ShipId")
	local stats = ShipsConfig.Stats[if type(shipId) == "string" then shipId else ShipsConfig.DefaultShipId]
		or ShipsConfig.Stats[ShipsConfig.DefaultShipId]
	return stats.StorageSlots
end

local stock = CrewStock.new("ShipStorage", slotCount, ResourcesConfig.ShipStartingStock :: any)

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
		Prompts.create(barrel, {
			Name = "StoragePrompt",
			ActionText = "Open Storage",
			ObjectText = "Ship Supplies",
			MaxActivationDistance = ResourcesConfig.ShipStorageDistance - PROMPT_MARGIN,
		})
		CollectionService:AddTag(barrel, STORAGE_TAG)
	end
end

-- Pindahkan seluruh isi Bag ke stok kapal (mati / keluar sesi). Yang tidak muat hilang.
local function emptyBag(player: Player)
	for _, resource in ResourcesConfig.Order do
		local held = InventoryService:GetAmount(player, resource)
		local moved = math.min(stock:room(resource), held)
		if held > 0 and InventoryService:Remove(player, resource, held) then
			stock:change(resource, moved)
		end
	end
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
	stock:publish()

	local controls = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder)
	local control = controls:WaitForChild(ship.Name)
	control:GetAttributeChangedSignal("RespawnCount"):Connect(function()
		stock:clear()
	end)
end

-- ===== API Publik (server) =====

-- Jarak pemain ke barrel dicek TransferService.
function StorageService:GetEndpoint(): Stacks.Endpoint
	return stock:endpoint()
end

return StorageService
