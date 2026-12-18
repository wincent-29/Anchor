--!strict
-- Kerja dek (dipakai aksi Order saat AI di kapal): tambal lubang, kalau tidak ada berkeliling ke titik-titik dek.
-- Tahap 2: menembak meriam (Cannoneer) ditaruh di sini, di antara `repair` dan berkeliling.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HullService = require(script.Parent.Parent.Parent.Services.HullService)
local StorageService = require(script.Parent.Parent.Parent.Services.StorageService)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Deck = require(script.Parent.Parent.Deck)
local Types = require(script.Parent.Parent.Types)

local DeckConfig = Config.AICrew.Deck
local WOOD = "Wood"

local random = Random.new()

local DeckWork = {}

-- true bila ada lubang yang sedang diurus.
local function repair(crew: Types.Crew): boolean
	local storage = StorageService:GetEndpoint()
	local cost = Config.Hull.Repair.WoodPerLevel
	for _, hole in HullService:GetHoles() do -- tingkat tertinggi dulu
		local key = `Hole{hole.Index}`
		if Crew.isFree(crew, key) then
			if storage.get(WOOD) - cost < DeckConfig.KeepWood then
				Crew.say(crew, "NoWood")
				return false
			end
			Crew.claim(crew, key)
			Crew.show(crew, "Repairing")
			if
				Body.walkDeck(crew.Body, hole.Position, crew.Role.WalkSpeed)
				and Crew.work(crew, key, crew.Role.RepairSeconds)
				and HullService:Patch(hole.Index)
			then
				storage.change(WOOD, -cost)
			end
			return true
		end
	end
	return false
end

-- Dipanggil saat AI sudah di dek.
function DeckWork.step(crew: Types.Crew)
	if repair(crew) then
		crew.RoamPoint = nil
		return
	end
	Crew.release(crew)
	Crew.show(crew, "OnDeck")
	local now = os.clock()
	local point = crew.RoamPoint
	if not point then
		if now >= crew.RoamAt then
			crew.RoamPoint = Deck.random()
		end
	elseif Body.walkDeck(crew.Body, point, DeckConfig.WalkSpeed) then
		crew.RoamPoint = nil
		crew.RoamAt = now + random:NextNumber(DeckConfig.RoamPause.Min, DeckConfig.RoamPause.Max)
	end
end

return DeckWork
