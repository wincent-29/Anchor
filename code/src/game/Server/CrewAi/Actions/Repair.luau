--!strict
-- Tambal lubang kapal memakai Wood dari tas AI (bagian dari DeckWork). Semua Role bisa; ability RepairSpeed mempercepat.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HullService = require(script.Parent.Parent.Parent.Services.HullService)
local Bag = require(script.Parent.Parent.Bag)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Strength = require(script.Parent.Parent.Strength)
local Supply = require(script.Parent.Parent.Supply)
local Types = require(script.Parent.Parent.Types)

local CrewConfig = Config.AICrew
local WOOD = "Wood"
local COST = Config.Hull.Repair.WoodPerLevel

local Repair = {}

-- Urus satu lubang setingkat `minLevel` ke atas, tertinggi dulu. true bila sedang mengurusnya.
function Repair.step(crew: Types.Crew, minLevel: number): boolean
	for _, hole in HullService:GetHoles() do
		local key = `Hole{hole.Index}`
		if hole.Level >= minLevel and Crew.claim(crew, key) then
			local supply = Supply.ensure(crew, WOOD, COST)
			if supply == "Empty" then
				Crew.say(crew, "NoWood", CrewConfig.Supply.AskSeconds)
				return false
			elseif supply == "Ready" then
				Crew.show(crew, "Repairing")
				if
					Body.walkDeck(crew.Body, hole.Position, CrewConfig.Stats.WalkSpeed)
					and Crew.work(crew, key, Strength.repairSeconds(CrewConfig, crew.Ability))
					and HullService:Patch(hole.Index)
				then
					Bag.take(crew, WOOD, COST)
				end
			end
			return true
		end
	end
	return false
end

return Repair
