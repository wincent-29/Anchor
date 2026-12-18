--!strict
-- Tas kru AI: dipakai untuk bekerja (Wood, Cannonball, Bullet), membawa hasil loot, dan bisa dibuka pemain.
-- Isi disalin ke Attribute "Item_<Resource>" dan "Slots" di Configuration AI supaya panel klien bisa membacanya.
-- `Haul` mencatat bagian yang berasal dari loot: hanya itu yang disetor, jadi titipan pemain tidak ikut pindah.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local StorageService = require(script.Parent.Parent.Services.StorageService)
local Types = require(script.Parent.Types)

local ResourcesConfig = Config.Resources

local Bag = {}

local owners: { [Types.Crew]: boolean } = {}

local function stackSize(resource: string): number
	return (ResourcesConfig.Items :: any)[resource].BagStack
end

function Bag.get(crew: Types.Crew, resource: string): number
	return crew.Bag[resource] or 0
end

function Bag.room(crew: Types.Crew, resource: string): number
	return Stacks.room(crew.Bag, resource, stackSize, crew.BagSlots)
end

function Bag.change(crew: Types.Crew, resource: string, delta: number)
	local amount = math.max(Bag.get(crew, resource) + delta, 0)
	crew.Bag[resource] = amount
	crew.Haul[resource] = math.min(crew.Haul[resource] or 0, amount)
	crew.Status:SetAttribute(`Item_{resource}`, amount)
end

-- true bila cukup dan sudah dikurangi.
function Bag.take(crew: Types.Crew, resource: string, amount: number): boolean
	if Bag.get(crew, resource) < amount then
		return false
	end
	Bag.change(crew, resource, -amount)
	return true
end

function Bag.addHaul(crew: Types.Crew, resource: string, amount: number)
	Bag.change(crew, resource, amount)
	crew.Haul[resource] += amount
end

function Bag.hasHaul(crew: Types.Crew): boolean
	for _, amount in crew.Haul do
		if amount > 0 then
			return true
		end
	end
	return false
end

-- Untuk TransferService.
function Bag.endpoint(crew: Types.Crew): Stacks.Endpoint
	return {
		get = function(resource)
			return Bag.get(crew, resource)
		end,
		room = function(resource)
			return Bag.room(crew, resource)
		end,
		change = function(resource, delta)
			Bag.change(crew, resource, delta)
		end,
	}
end

-- Pindahkan paling banyak `amount` ke stok kapal; mengembalikan jumlah yang muat.
local function store(crew: Types.Crew, resource: string, amount: number): number
	local storage = StorageService:GetEndpoint()
	local moved = math.min(amount, storage.room(resource))
	if moved > 0 then
		storage.change(resource, moved)
		Bag.change(crew, resource, -moved)
	end
	return moved
end

-- Setor hasil loot ke stok kapal; yang tidak muat tetap di tas. true bila semuanya tersetor.
function Bag.depositHaul(crew: Types.Crew): boolean
	for _, resource in ResourcesConfig.Order do
		local haul = crew.Haul[resource] or 0
		if haul > 0 then
			crew.Haul[resource] = haul - store(crew, resource, haul)
		end
	end
	return not Bag.hasHaul(crew)
end

-- Kembalikan seluruh isi ke stok kapal (AI mati atau dihapus), sama seperti Backpack pemain. Sisanya hilang.
function Bag.empty(crew: Types.Crew)
	for _, resource in ResourcesConfig.Order do
		store(crew, resource, Bag.get(crew, resource))
		Bag.change(crew, resource, -Bag.get(crew, resource))
	end
end

function Bag.attach(crew: Types.Crew)
	owners[crew] = true
	crew.Status:SetAttribute("Slots", crew.BagSlots)
	for _, resource in ResourcesConfig.Order do
		Bag.change(crew, resource, 0)
	end
end

function Bag.detach(crew: Types.Crew)
	Bag.empty(crew)
	owners[crew] = nil
end

-- Jumlah di semua tas AI. Ikut dihitung sebagai persediaan kru (Waves/CrewSupplies) supaya memindahkan bekal dari
-- barrel ke tas AI tidak mengubah skor pulang & kekuatan wave.
function Bag.total(resource: string): number
	local amount = 0
	for crew in owners do
		amount += Bag.get(crew, resource)
	end
	return amount
end

return Bag
