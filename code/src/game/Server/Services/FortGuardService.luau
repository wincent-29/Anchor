--!strict
-- FortGuardService: guard yang sudah ikut kru. Dicatat & berdiri di Fortress sebagai NPC greybox; ikut menjaga Fortress
-- (patroli, bertempur, naik level) belum ada (vault Design/Entities_and_AI 1.2, Tahap 2 Fortress).
-- Kontrak: ReplicatedStorage.FortGuards > Configuration per guard (Name = GuardId, Attribute DisplayName, Island).
-- Tiap guard hanya sekali per sesi: Add mengembalikan false bila sudah ada.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local Surface = require(script.Parent.Parent.World.Surface)
local WorldService = require(script.Parent.WorldService)

local Posts = Config.IslandQuests.FortGuards.Posts

local FortGuardService = {}

local records: Folder
local models: { [string]: Model } = {}

local function freePost(): number
	local used: { [number]: boolean } = {}
	for _, model in models do
		used[model:GetAttribute("Post") :: number] = true
	end
	for index = 1, #Posts do
		if not used[index] then
			return index
		end
	end
	return #Posts
end

function FortGuardService:Has(guardId: string): boolean
	return records:FindFirstChild(guardId) ~= nil
end

function FortGuardService:Add(guardId: string, displayName: string, islandName: string): boolean
	if FortGuardService:Has(guardId) then
		return false
	end
	local record = Instance.new("Configuration")
	record.Name = guardId
	record:SetAttribute("DisplayName", displayName)
	record:SetAttribute("Island", islandName)
	record.Parent = records

	local post = freePost()
	local fortress = WorldService:GetFortress()
	local wanted = WorldService:GetFortressTop() * CFrame.new(Posts[post])
	local floor = Surface.find(fortress.PrimaryPart :: BasePart, wanted.Position)
	local model = PropFactory.villager(displayName, post, wanted.Rotation + floor)
	model.Name = "FortGuard"
	model:SetAttribute("Post", post)
	models[guardId] = model
	model.Parent = fortress
	return true
end

-- Quest diulang dari panel DEV: guard-nya bisa diajak lagi.
function FortGuardService:Remove(guardId: string)
	local record = records:FindFirstChild(guardId)
	if record then
		record:Destroy()
	end
	if models[guardId] then
		models[guardId]:Destroy()
		models[guardId] = nil
	end
end

function FortGuardService:Init()
	records = Instance.new("Folder")
	records.Name = "FortGuards"
	records.Parent = ReplicatedStorage
end

return FortGuardService
