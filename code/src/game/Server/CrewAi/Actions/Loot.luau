--!strict
-- Perintah "Loot" (dipakai aksi Order): kosongkan container di sekitar LootPoint, setor ke kapal saat tas penuh,
-- lalu kembali. Habis = setor sisanya dan kembali mengikuti pemain.
-- Tahap 2: mengangkut Treasure yang tergeletak dan menandai tool yang ditemukan.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ContainerService = require(script.Parent.Parent.Parent.Services.ContainerService)
local Bag = require(script.Parent.Parent.Bag)
local Crew = require(script.Parent.Parent.Crew)
local Places = require(script.Parent.Parent.Places)
local Types = require(script.Parent.Parent.Types)

local LootConfig = Config.AICrew.Loot
local CONTAINER_TAG = "ResourceContainer"

local Loot = {}

-- Container berisi yang terdekat dari AI, di pulau dan radius yang sama dengan `center`.
local function nearest(crew: Types.Crew, center: Vector3): Model?
	local ground = Places.ground(center)
	local from = crew.Body.Root.Position
	local best: Model? = nil
	local bestDistance = math.huge
	for _, instance in CollectionService:GetTagged(CONTAINER_TAG) do
		local model = instance :: Model
		local position = model:GetPivot().Position
		local distance = (position - from).Magnitude
		if
			distance < bestDistance
			and (position - center).Magnitude <= LootConfig.Radius
			and Crew.isFree(crew, model)
			and ContainerService:IsFilled(model)
			and Places.ground(position) == ground
		then
			best, bestDistance = model, distance
		end
	end
	return best
end

local function take(crew: Types.Crew, model: Model)
	ContainerService:Open(model)
	local endpoint = ContainerService:GetEndpoint(model)
	if not endpoint then
		return
	end
	for _, resource in Config.Resources.Order do
		local amount = math.min(endpoint.get(resource), Bag.room(crew, resource))
		if amount > 0 then
			endpoint.change(resource, -amount)
			Bag.addHaul(crew, resource, amount)
		end
	end
end

local function deliver(crew: Types.Crew)
	Crew.show(crew, "Returning")
	if not Crew.board(crew) then
		return
	end
	crew.Delivering = false
	if not Bag.depositHaul(crew) then
		Crew.say(crew, "StorageFull")
		Crew.setOrder(crew, "Guard")
	end
end

function Loot.step(crew: Types.Crew)
	local center = crew.LootPoint
	if not center then
		Crew.setOrder(crew, "Follow")
		return
	end
	if crew.Delivering then
		deliver(crew)
		return
	end
	local target = nearest(crew, center)
	if not target then
		if Bag.hasHaul(crew) then
			crew.Delivering = true
		else
			Crew.say(crew, "LootDone")
			Crew.setOrder(crew, "Follow")
		end
		return
	end
	Crew.claim(crew, target)
	Crew.show(crew, "Looting")
	if
		Crew.travel(crew, target:GetPivot().Position, LootConfig.ReachDistance)
		and Crew.work(crew, target, LootConfig.OpenSeconds)
	then
		take(crew, target)
		Crew.release(crew)
		if ContainerService:IsFilled(target) then -- masih ada sisa = tasnya tidak muat lagi
			crew.Delivering = true
			Crew.say(crew, "BagFull")
		end
	end
end

return Loot
