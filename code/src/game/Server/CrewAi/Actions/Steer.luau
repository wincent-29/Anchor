--!strict
-- Berdiri di kemudi selama perintah Captain's Wheel berjalan (bagian dari DeckWork, lihat CrewAi/HelmDuty).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Deck = require(script.Parent.Parent.Deck)
local HelmDuty = require(script.Parent.Parent.HelmDuty)
local Types = require(script.Parent.Parent.Types)

local WALK_SPEED = Config.AICrew.Stats.WalkSpeed

local Steer = {}

-- true bila AI ini juru mudinya.
function Steer.step(crew: Types.Crew): boolean
	local seat = HelmDuty.claim(crew)
	local hull = Deck.hull()
	if not seat or not hull then
		return false
	end
	Crew.show(crew, "Steering")
	local arrived = Body.walkDeck(crew.Body, hull.CFrame:PointToObjectSpace(seat.Position), WALK_SPEED)
	HelmDuty.setAtHelm(crew, arrived)
	if arrived then
		Body.face(crew.Body, crew.Body.Root.Position + hull.CFrame.LookVector * 10)
	end
	return true
end

return Steer
