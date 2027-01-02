--!strict
-- StorageService: stok kru di kapal. Semua barrel kapal membuka stok yang SAMA (slot bertumpuk).
-- Kontrak:
--   ReplicatedStorage > Configuration "ShipStorage" (Attribute "Item_<Resource>" = jumlah, "Slots").
--   Kapal > Part "StorageBarrel" (Tag "ShipStorage") > ProximityPrompt "StoragePrompt" (klien membuka panel).
-- * Pemain mati / keluar sesi: isi Bag kembali ke stok kapal (yang tidak muat hilang).
-- * Kapal tenggelam (ShipService.Sunk): seluruh stok hilang.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewStock = require(script.Parent.Parent.World.CrewStock)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local GameSessionService = require(script.Parent.GameSessionService)
local InventoryService = require(script.Parent.InventoryService)
local ShipService = require(script.Parent.ShipService)

local ResourcesConfig = Config.Resources

local STORAGE_TAG = "ShipStorage"
local BARREL_NAME = "StorageBarrel"

local StorageService = {}

local function slotCount(): number
	return ShipService:GetStats().StorageSlots
end

local stock = CrewStock.new("ShipStorage", slotCount)

local function fillStartingStock()
	local mode = GameSessionService:GetMode() or "Easy"
	local scale = (ResourcesConfig.ShipStartingStockScale :: { [string]: number })[mode] or 1
	for _, resource in ResourcesConfig.Order do
		local base = (ResourcesConfig.ShipStartingStock :: { [string]: number })[resource] or 0
		if base > 0 then
			local amount = math.min(math.round(base * scale), stock:room(resource))
			if amount > 0 then
				stock:change(resource, amount)
			end
		end
	end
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
		Prompts.create(barrel, {
			Name = "StoragePrompt",
			ActionText = "Open Storage",
			ObjectText = "Ship Supplies",
			MaxActivationDistance = ResourcesConfig.StoragePromptDistance,
		})
		CollectionService:AddTag(barrel, STORAGE_TAG)
	end
end

-- Pindahkan seluruh isi Bag ke stok kapal (mati / keluar sesi). Yang tidak muat hilang.
local function emptyBag(player: Player)
	local bag = InventoryService:GetEndpoint(player)
	for _, resource in ResourcesConfig.Order do
		local held = bag.get(resource)
		local moved = math.min(stock:room(resource), held)
		if held > 0 then
			bag.change(resource, -held)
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
	player.CharacterAdded:Connect(function(character)
		watchCharacter(player, character)
	end)
	if player.Character then
		task.spawn(watchCharacter, player, player.Character)
	end
end

function StorageService:Init()
	GameSessionService:OnMember(onMember)
	Players.PlayerRemoving:Connect(emptyBag)
end

function StorageService:Start()
	local ship = ShipService:WaitForShip()
	setupBarrels(ship)
	fillStartingStock()
	stock:publish()
	ShipService.Replaced:Connect(function()
		setupBarrels(ShipService:WaitForShip())
		stock:publish() -- jumlah slot mengikuti Hull
	end)

	ShipService.Sunk:Connect(function()
		stock:clear()
	end)
end

-- ===== API Publik (server) =====

-- Jarak pemain ke barrel dicek TransferService.
function StorageService:GetEndpoint(): Stacks.Endpoint
	return stock:endpoint()
end

return StorageService
