--!strict
-- Bekal kerja: AI mengambil Wood, Cannonball, dan Bullet dari barrel kapal ke tasnya sendiri, menyisakan stok minimum
-- untuk pemain. Angka per resource: AICrewConfig.Supply.Items.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local StorageService = require(script.Parent.Parent.Services.StorageService)
local Bag = require(script.Parent.Bag)
local Body = require(script.Parent.Body)
local Crew = require(script.Parent.Crew)
local Deck = require(script.Parent.Deck)
local Types = require(script.Parent.Types)

local CrewConfig = Config.AICrew
local SupplyConfig = CrewConfig.Supply
local BARREL_TAG = "ShipStorage"
local WORK_KEY = "Supply"

export type Result = "Ready" | "Fetching" | "Empty"

local Supply = {}

-- Jumlah yang boleh & perlu diambil sekarang.
local function wanted(crew: Types.Crew, resource: string): number
	local item = SupplyConfig.Items[resource]
	local spare = StorageService:GetEndpoint().get(resource) - item.Keep
	return math.max(math.min(item.Fill - Bag.get(crew, resource), spare, Bag.room(crew, resource)), 0)
end

-- Letak barrel terdekat, lokal Hull.
local function barrelPoint(crew: Types.Crew, hull: BasePart): Vector3?
	local best: Vector3? = nil
	local bestDistance = math.huge
	for _, barrel in CollectionService:GetTagged(BARREL_TAG) do
		if barrel:IsA("BasePart") and hull.Parent and barrel:IsDescendantOf(hull.Parent) then
			local point = hull.CFrame:PointToObjectSpace(barrel.Position)
			local distance = (point - crew.Body.DeckPoint).Magnitude
			if distance < bestDistance then
				best, bestDistance = point, distance
			end
		end
	end
	return best
end

-- Jalan ke barrel lalu isi semua bekal sekaligus.
local function fetch(crew: Types.Crew)
	local hull = Deck.hull()
	local point = if hull then barrelPoint(crew, hull) else nil
	if not point then
		return
	end
	Crew.show(crew, "Restocking")
	if
		not Body.walkDeck(crew.Body, point, CrewConfig.Stats.WalkSpeed)
		or not Crew.work(crew, WORK_KEY, SupplyConfig.FetchSeconds)
	then
		return
	end
	local storage = StorageService:GetEndpoint()
	for resource in SupplyConfig.Items do
		local amount = wanted(crew, resource)
		if amount > 0 then
			storage.change(resource, -amount)
			Bag.change(crew, resource, amount)
		end
	end
end

-- Pastikan ada `amount` di tas. "Fetching" = sedang mengambil ke barrel; "Empty" = tidak ada yang bisa diambil.
function Supply.ensure(crew: Types.Crew, resource: string, amount: number): Result
	if Bag.get(crew, resource) >= amount then
		return "Ready"
	end
	if wanted(crew, resource) <= 0 then
		return "Empty"
	end
	fetch(crew)
	return "Fetching"
end

-- Isi ulang selagi senggang. true bila sedang mengambil.
function Supply.refill(crew: Types.Crew): boolean
	for resource, item in SupplyConfig.Items do
		if Bag.get(crew, resource) < item.Low and wanted(crew, resource) > 0 then
			fetch(crew)
			return true
		end
	end
	return false
end

return Supply
