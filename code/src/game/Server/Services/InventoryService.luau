--!strict
-- InventoryService: Bag pemain (resource mentah), maksimal Bag.MaxStacks tumpukan per resource.
-- Kontrak: Attribute Player "Bag_<Resource>" (jumlah) & "BagMax_<Resource>" (isi 1 slot) untuk tampilan klien.
-- Status asli disimpan di server; Attribute hanya salinan untuk dibaca.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local GameSessionService = require(script.Parent.GameSessionService)

local ResourcesConfig = Config.Resources
local ClassesConfig = Config.Classes

local CLASS_POLL_INTERVAL = 0.5

local InventoryService = {}

-- Kunci lemah: Bag terhapus sendiri setelah pemain keluar dan tidak dirujuk lagi.
local bags: { [Player]: { [string]: number } } = setmetatable({}, { __mode = "k" }) :: any

-- Isi maksimum 1 slot Bag untuk pemain ini.
function InventoryService:GetStackSize(player: Player, resource: string): number
	local classId = PlayerDataService:GetEquippedClass(player) or ClassesConfig.DefaultClass
	local class = (ClassesConfig.Classes :: any)[classId]
	local multiplier = if class then class.BagCapacityMultiplier[resource] or 1 else 1
	return math.floor((ResourcesConfig.Items :: any)[resource].BagStack * multiplier)
end

local function publish(player: Player)
	local bag = bags[player]
	if not bag then
		return
	end
	for _, resource in ResourcesConfig.Order do
		player:SetAttribute(`Bag_{resource}`, bag[resource])
		player:SetAttribute(`BagMax_{resource}`, InventoryService:GetStackSize(player, resource))
	end
end

local function onMember(player: Player)
	local bag: { [string]: number } = {}
	for _, resource in ResourcesConfig.Order do
		bag[resource] = 0
	end
	bags[player] = bag
	publish(player)
	-- Batas Bag bergantung Class; perbarui setelah profil termuat.
	while player.Parent and not PlayerDataService:IsLoaded(player) do
		task.wait(CLASS_POLL_INTERVAL)
	end
	if player.Parent then
		publish(player)
	end
end

function InventoryService:Init()
	GameSessionService:OnMember(onMember)
end

-- ===== API Publik (server) =====

function InventoryService:GetAmount(player: Player, resource: string): number
	local bag = bags[player]
	return if bag then bag[resource] or 0 else 0
end

-- Jumlah yang bisa dipakai membayar (tanpa batas saat alat uji Full Resource menyala). Biaya baru wajib memakai ini,
-- bukan GetAmount.
function InventoryService:GetSpendable(player: Player, resource: string): number
	return FreeResources.amount(player, InventoryService:GetAmount(player, resource))
end

function InventoryService:GetEndpoint(player: Player): Stacks.Endpoint
	return {
		get = function(resource)
			return InventoryService:GetAmount(player, resource)
		end,
		room = function(resource)
			local bag = bags[player]
			if not bag then
				return 0
			end
			local bagConfig = ResourcesConfig.Bag
			return Stacks.room(bag, resource, function(other)
				return InventoryService:GetStackSize(player, other)
			end, bagConfig.Slots, bagConfig.MaxStacks)
		end,
		change = function(resource, delta)
			local bag = bags[player]
			if bag then
				bag[resource] += delta
				publish(player)
			end
		end,
	}
end

-- Membayar biaya: true bila jumlahnya cukup dan sudah dikurangi (Full Resource: selalu cukup, tidak dikurangi).
-- Untuk memindahkan isi tas, pakai GetEndpoint.
function InventoryService:Remove(player: Player, resource: string, amount: number): boolean
	local bag = bags[player]
	if not bag or amount <= 0 then
		return false
	end
	if FreeResources.isOn(player) then
		return true
	end
	if (bag[resource] or 0) < amount then
		return false
	end
	bag[resource] -= amount
	publish(player)
	return true
end

return InventoryService
