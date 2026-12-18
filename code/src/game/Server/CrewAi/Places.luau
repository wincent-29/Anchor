--!strict
-- Letak sesuatu di dunia menurut kru AI: di dek kapal, di daratan (Part "Ground"), atau di laut (nil).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local WorldService = require(script.Parent.Parent.Services.WorldService)
local Deck = require(script.Parent.Deck)

local Move = Config.AICrew.Move

export type Place = { Ground: BasePart? } -- Ground kosong = di dek kapal

local Places = {}

function Places.top(ground: BasePart): number
	return ground.Position.Y + ground.Size.Y / 2
end

local function isOver(ground: BasePart, position: Vector3): boolean
	local point = ground.CFrame:PointToObjectSpace(position)
	return math.abs(point.X) <= ground.Size.X / 2
		and math.abs(point.Z) <= ground.Size.Z / 2
		and position.Y >= Places.top(ground) - Move.FallBelow
end

function Places.ground(position: Vector3): BasePart?
	local lands = WorldService:GetIslands()
	table.insert(lands, WorldService:GetFortress())
	for _, land in lands do
		local ground = land.PrimaryPart
		if ground and isOver(ground, position) then
			return ground
		end
	end
	return nil
end

-- nil = di laut.
function Places.at(position: Vector3): Place?
	if Deck.contains(position) then
		return { Ground = nil }
	end
	local ground = Places.ground(position)
	return if ground then { Ground = ground } else nil
end

-- Titik di permukaan `ground` yang paling dekat dengan `point`, dikurangi EdgeMargin.
function Places.clamp(ground: BasePart, point: Vector3): Vector3
	local localPoint = ground.CFrame:PointToObjectSpace(point)
	local halfX = math.max(ground.Size.X / 2 - Move.EdgeMargin, 0)
	local halfZ = math.max(ground.Size.Z / 2 - Move.EdgeMargin, 0)
	local world = ground.CFrame:PointToWorldSpace(
		Vector3.new(math.clamp(localPoint.X, -halfX, halfX), 0, math.clamp(localPoint.Z, -halfZ, halfZ))
	)
	return Vector3.new(world.X, Places.top(ground), world.Z)
end

return Places
