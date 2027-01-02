--!strict
-- Stok bersama kru yang berslot (barrel kapal, barrel Fortress).
--   local stock = CrewStock.new("ShipStorage", slotCount, startingAmounts)
-- slotCount(used) menerima jumlah slot yang terisi; `used + n` = tanpa batas (selalu tersisa n slot kosong).
-- Kontrak: ReplicatedStorage > Configuration <name> (Attribute "Item_<Resource>" = jumlah, "Slots").
-- Slot berkurang di bawah isinya: isi tetap ada, hanya tidak bisa ditambah.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)

local ResourcesConfig = Config.Resources

local CrewStock = {}
CrewStock.__index = CrewStock

type Slots = (used: number) -> number
type Fields = { _amounts: { [string]: number }, _slots: Slots, _replicated: Configuration }
export type CrewStock = typeof(setmetatable({} :: Fields, CrewStock))

local function stackSize(resource: string): number
	return (ResourcesConfig.Items :: any)[resource].BarrelStack
end

function CrewStock.new(name: string, slots: Slots, starting: { [string]: number }?): CrewStock
	local amounts: { [string]: number } = {}
	for _, resource in ResourcesConfig.Order do
		amounts[resource] = if starting then starting[resource] or 0 else 0
	end
	for _, child in ReplicatedStorage:GetChildren() do
		if child.Name == name then
			child:Destroy()
		end
	end
	local replicated = Instance.new("Configuration")
	replicated.Name = name
	local self = setmetatable({ _amounts = amounts, _slots = slots, _replicated = replicated } :: Fields, CrewStock)
	self:publish()
	replicated.Parent = ReplicatedStorage
	return self
end

local function capacity(self: CrewStock): number
	local used = 0
	for resource, amount in self._amounts do
		used += Stacks.count(amount, stackSize(resource))
	end
	return self._slots(used)
end

-- Salin isi & jumlah slot ke klien. Panggil juga setelah jumlah slot berubah.
function CrewStock.publish(self: CrewStock)
	for resource, amount in self._amounts do
		self._replicated:SetAttribute(`Item_{resource}`, amount)
	end
	self._replicated:SetAttribute("Slots", capacity(self))
end

function CrewStock.room(self: CrewStock, resource: string): number
	return Stacks.room(self._amounts, resource, stackSize, capacity(self))
end

function CrewStock.change(self: CrewStock, resource: string, delta: number)
	self._amounts[resource] += delta
	self:publish()
end

function CrewStock.clear(self: CrewStock)
	for resource in self._amounts do
		self._amounts[resource] = 0
	end
	self:publish()
end

function CrewStock.endpoint(self: CrewStock): Stacks.Endpoint
	return {
		get = function(resource)
			return self._amounts[resource]
		end,
		room = function(resource)
			return self:room(resource)
		end,
		change = function(resource, delta)
			self:change(resource, delta)
		end,
	}
end

return CrewStock
