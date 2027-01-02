--!strict
-- Aksi "Order": jalankan perintah pemain saat tidak ada yang lebih mendesak.
--   Follow = ikut pemain di darat; pemain di kapal (atau tidak ada) = kerja dek atas inisiatif sendiri.
--   Juru mudi (HelmDuty) tidak ikut turun selama kapal dikemudikan AI.
--   Guard  = tetap di kapal. Loot = modul Loot.
--   Return = pulang, setor hasil loot, tunggu di kapal; kembali menjadi Follow begitu pemain juga naik (tidak perlu
--   memberi perintah lagi sesudah All Aboard).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Bag = require(script.Parent.Parent.Bag)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local HelmDuty = require(script.Parent.Parent.HelmDuty)
local Places = require(script.Parent.Parent.Places)
local Types = require(script.Parent.Parent.Types)
local DeckWork = require(script.Parent.DeckWork)
local HaulCarry = require(script.Parent.HaulCarry)
local Loot = require(script.Parent.Loot)

local FollowConfig = Config.AICrew.Follow
local GOLDEN_ANGLE = math.rad(137.5) -- tiap Index berdiri di sisi berbeda di sekeliling pemain, tidak menumpuk

local function workOnShip(crew: Types.Crew): boolean
	if not Crew.board(crew) then
		Crew.show(crew, "Returning")
		return false
	end
	Bag.depositHaul(crew)
	DeckWork.step(crew)
	return true
end

local function isAboard(position: Vector3?): boolean
	local place = if position then Places.at(position) else nil
	return place ~= nil and place.Ground == nil
end

local function follow(crew: Types.Crew, leader: Vector3?)
	local body = crew.Body
	local place = if leader then Places.at(leader) else nil
	local ground = if place then place.Ground else nil
	if leader and ground then
		Crew.show(crew, "Following")
		if body.Mode == "Land" and (leader - body.Root.Position).Magnitude > FollowConfig.TeleportDistance then
			Body.placeOnLand(body, ground, leader)
			return
		end
		local angle = crew.Index * GOLDEN_ANGLE
		local side = Vector3.new(math.cos(angle), 0, math.sin(angle)) * FollowConfig.Distance
		Crew.travel(crew, Places.beside(ground, leader, side), FollowConfig.Spacing)
	elseif leader and not place and body.Mode == "Land" then
		Body.stop(body) -- pemain sedang berenang: tunggu di pantai sampai ia naik ke kapal atau pulau
	else
		workOnShip(crew)
	end
end

local function step(crew: Types.Crew, view: Types.View)
	if HaulCarry.step(crew, view) then
		return
	elseif crew.Order == "Loot" then
		Loot.step(crew)
	elseif crew.Order == "Follow" and not HelmDuty.isFor(crew) then
		follow(crew, view.LeaderPosition)
	elseif workOnShip(crew) and crew.Order == "Return" and isAboard(view.LeaderPosition) then
		Crew.setOrder(crew, "Follow")
	end
end

return { step = step } :: Types.Action
