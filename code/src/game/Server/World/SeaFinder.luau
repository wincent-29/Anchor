--!strict
-- Mencari laut kosong yang muat kapal di dekat suatu titik (dipakai panel developer).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)

local SearchConfig = Config.Dev.ShipSearch
local WorldConfig = Config.World

local PROBE_HEIGHT = 30 -- tinggi kotak pengecekan di sekitar permukaan laut (studs)

local SeaFinder = {}

-- CFrame kapal terdekat dari `near` di layer yang sudah terbuka, haluan menjauhi `near`, atau ke
-- `facing` bila diisi. nil = tidak ada.
function SeaFinder.find(near: Vector3, shipSize: Vector3, facing: Vector3?): CFrame?
	local lands: { Instance } = {}
	for _, part in (Workspace :: any).World.Landmasses:GetDescendants() do
		if part:IsA("BasePart") and part.Name == "Ground" then
			table.insert(lands, part)
		end
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = lands

	local unlocked = WorldProgress.unlockedLayer()
	local clearance = SearchConfig.Clearance * 2
	local box = Vector3.new(shipSize.X + clearance, PROBE_HEIGHT, shipSize.Z + clearance)
	local y = WorldConfig.SeaLevel + Config.Ships.Physics.FloatOffset

	for distance = 0, SearchConfig.MaxDistance, SearchConfig.Step do
		for index = 1, if distance == 0 then 1 else SearchConfig.Directions do
			local angle = 2 * math.pi * index / SearchConfig.Directions
			local outward = Vector3.new(math.cos(angle), 0, math.sin(angle))
			local position = Vector3.new(near.X, y, near.Z) + outward * distance
			local heading = if facing then ((facing - position) * Vector3.new(1, 0, 1)).Unit else outward
			local cframe = CFrame.lookAlong(position, heading)
			-- Haluan juga harus di layer terbuka; kalau tidak kapal langsung didorong kabut.
			local bow = position + heading * (shipSize.Z / 2 + WorldConfig.Fog.BoundaryProbeAhead)
			local layer = math.max(
				HexGrid.layerAt(position.X, position.Z, WorldConfig.Map.HexRadius),
				HexGrid.layerAt(bow.X, bow.Z, WorldConfig.Map.HexRadius)
			)
			if layer <= unlocked and #Workspace:GetPartBoundsInBox(cframe, box, params) == 0 then
				return cframe
			end
		end
	end
	return nil
end

return SeaFinder
