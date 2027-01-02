--!strict
-- Letak sesuatu di dunia menurut kru AI: di dek kapal, di daratan (Part "Ground"), atau di laut (nil).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local WorldService = require(script.Parent.Parent.Services.WorldService)
local Surface = require(script.Parent.Parent.World.Surface)
local Deck = require(script.Parent.Deck)

local Move = Config.AICrew.Move
local LandSpawn = Config.Enemies.LandSpawn

export type Place = { Ground: BasePart? } -- Ground kosong = di dek kapal

local TEST_CEILING = 60 -- studs; daratan uji ada di bawah laut, jadi yang jauh di atasnya bukan miliknya

local Places = {}

local testGrounds: { BasePart } = {}

-- Daratan di luar peta tempat kru AI juga boleh berdiri (galeri musuh).
function Places.addTestGround(ground: BasePart)
	table.insert(testGrounds, ground)
end

function Places.top(ground: BasePart): number
	return ground.Position.Y + ground.Size.Y / 2
end

-- Pulau ber-layout: dermaga / batu tepi air menjorok melewati Ground (sama seperti LandBrain.coastOf).
local function coastOf(ground: BasePart): number
	local parent = ground.Parent
	if parent and parent:FindFirstChild("Layout") and parent:GetAttribute("Kind") ~= "Fortress" then
		return LandSpawn.CoastMargin
	end
	return 0
end

local function isOver(ground: BasePart, position: Vector3): boolean
	local point = ground.CFrame:PointToObjectSpace(position)
	local coast = coastOf(ground)
	return math.abs(point.X) <= ground.Size.X / 2 + coast
		and math.abs(point.Z) <= ground.Size.Z / 2 + coast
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
	for _, ground in testGrounds do
		if position.Y <= Places.top(ground) + TEST_CEILING and isOver(ground, position) then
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

-- Pijakan di daratan `ground` yang paling dekat dengan `point`, dikurangi EdgeMargin. Di Fortress: lantai teras itu.
function Places.clamp(ground: BasePart, point: Vector3): Vector3
	local localPoint = ground.CFrame:PointToObjectSpace(point)
	local margin = Move.EdgeMargin - coastOf(ground)
	local halfX = math.max(ground.Size.X / 2 - margin, 0)
	local halfZ = math.max(ground.Size.Z / 2 - margin, 0)
	local world = ground.CFrame:PointToWorldSpace(
		Vector3.new(math.clamp(localPoint.X, -halfX, halfX), 0, math.clamp(localPoint.Z, -halfZ, halfZ))
	)
	return Surface.find(ground, Vector3.new(world.X, point.Y, world.Z))
end

-- Titik di samping `point`; bila sisi itu lantai lain (atas tembok, bawah teras), di tempat `point` sendiri.
function Places.beside(ground: BasePart, point: Vector3, side: Vector3): Vector3
	local here = Places.clamp(ground, point)
	local spot = Places.clamp(ground, point + side)
	return if math.abs(spot.Y - here.Y) <= Move.LevelHeight then spot else here
end

return Places
