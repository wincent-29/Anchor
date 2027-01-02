--!strict
-- Tugas Crew AI mengangkut benda bawaan (Treasure Chest -> bawa & taruh di dek kapal;
-- Quest Key Item -> ikuti pemain & otomatis taruh saat dekat titik tujuan quest).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Deck = require(script.Parent.Parent.Deck)
local Places = require(script.Parent.Parent.Places)
local Types = require(script.Parent.Parent.Types)
local CharacterCheck = require(script.Parent.Parent.Parent.World.CharacterCheck)
local CarryService = require(script.Parent.Parent.Parent.Services.CarryService)
local ShipService = require(script.Parent.Parent.Parent.Services.ShipService)

local FollowConfig = Config.AICrew.Follow
local PICKUP_REACH = 6
local DELIVER_REACH = 10
local GOLDEN_ANGLE = math.rad(137.5)

local HaulCarry = {}

function HaulCarry.cancel(crew: Types.Crew)
	local task = crew.CarryTask
	if not task then
		return
	end
	crew.CarryTask = nil
	if task.Holding then
		CarryService:DropNpc(task.Item)
	end
end

-- true bila AI sedang mengerjakan tugas mengangkut benda.
function HaulCarry.step(crew: Types.Crew, _view: Types.View): boolean
	local task = crew.CarryTask
	if not task then
		return false
	end
	local item: CarryService.Item = task.Item
	if not item.Model or not item.Model.Parent then
		crew.CarryTask = nil
		return false
	end

	-- Tahap 1: datangi benda & angkat.
	if not task.Holding then
		if item.Holder or item.NpcHolder or not item.Options.Prompt.Enabled then
			crew.CarryTask = nil
			return false
		end
		Crew.show(crew, "Looting")
		local targetPos = item.Model:GetPivot().Position
		local dist = Flat.distance(crew.Body.Root.Position, targetPos)
		if dist <= PICKUP_REACH and math.abs(crew.Body.Root.Position.Y - targetPos.Y) <= 8 then
			if CarryService:PickUpNpc(crew.Body.Root, item, task.Leader) then
				task.Holding = true
			else
				crew.CarryTask = nil
				return false
			end
		else
			Crew.travel(crew, targetPos, PICKUP_REACH - 1.5)
		end
		return true
	end

	-- Pastikan masih benar-benar dipegang NPC ini.
	if item.NpcHolder ~= crew.Body.Root then
		crew.CarryTask = nil
		return false
	end

	-- Tahap 2A: Treasure -> bawa ke kapal lalu taruh di dek.
	if task.Kind == "Treasure" then
		Crew.show(crew, "Returning")
		if not Crew.board(crew) then
			return true
		end
		local hull = Deck.hull()
		local deckSpot = ShipService:GetDeckSpot()
		if hull and deckSpot then
			CarryService:PlaceNpcOnShip(item, hull, deckSpot)
			crew.CarryTask = nil
		else
			HaulCarry.cancel(crew)
		end
		return true
	end

	-- Tahap 2B: Quest Key Item -> ikuti pemain, dan auto-taruh begitu dekat titik tujuan quest.
	local leaderRoot = CharacterCheck.aliveRoot(task.Leader)
	local npcPos = crew.Body.Root.Position
	local leaderPos = if leaderRoot then leaderRoot.Position else nil

	for _, dropoff in item.Dropoffs do
		local npcDist = Flat.distance(npcPos, dropoff.Point)
		local leaderDist = if leaderPos then Flat.distance(leaderPos, dropoff.Point) else math.huge
		if npcDist <= DELIVER_REACH then
			if dropoff.Deliver(task.Leader) then
				crew.CarryTask = nil
				return true
			end
		elseif npcDist <= dropoff.Radius or leaderDist <= dropoff.Radius then
			Crew.show(crew, "Following")
			Crew.travel(crew, dropoff.Point, DELIVER_REACH - 2)
			return true
		end
	end

	-- Ikuti pemain di darat.
	if leaderPos then
		local place = Places.at(leaderPos)
		local ground = if place then place.Ground else nil
		if ground then
			Crew.show(crew, "Following")
			if crew.Body.Mode == "Land" and (leaderPos - npcPos).Magnitude > FollowConfig.TeleportDistance then
				Body.placeOnLand(crew.Body, ground, leaderPos)
				return true
			end
			local angle = crew.Index * GOLDEN_ANGLE
			local side = Vector3.new(math.cos(angle), 0, math.sin(angle)) * FollowConfig.Distance
			Crew.travel(crew, Places.beside(ground, leaderPos, side), FollowConfig.Spacing)
			return true
		end
	end
	Body.stop(crew.Body)
	return true
end

return HaulCarry
