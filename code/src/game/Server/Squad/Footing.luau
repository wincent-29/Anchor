--!strict
-- Memeriksa tempat berdiri di dunia: ada lantai setinggi kaki AI, tidak curam, dan tidak ada dinding di antaranya.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Types = require(script.Parent.Types)

local Settings = Config.Squad.Footing

local BARRIER = "Barrier" -- penghalang tak terlihat pulau (IslandLayout): bukan lantai

local Footing = {}

-- Titik itu di lantai, atau nil bila tidak aman. `entry.Position` = pusat badan.
function Footing.check(entry: Types.Entry, point: Vector3): Vector3?
	local ground = entry.Ground
	local layout = ground.Parent and ground.Parent:FindFirstChild("Layout")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = if layout then { ground, layout } else { ground }
	params.RespectCanCollide = true

	local from = entry.Position
	local below = Workspace:Raycast(from, Vector3.new(0, -Settings.LevelHeight * 3, 0), params)
	if not below then
		return nil
	end
	local feet = below.Position.Y
	local top = Vector3.new(point.X, feet + Settings.LevelHeight, point.Z)
	local floor = Workspace:Raycast(top, Vector3.new(0, -Settings.LevelHeight * 2, 0), params)
	if not floor or floor.Normal.Y < Settings.MinNormalY or floor.Instance.Name == BARRIER then
		return nil
	end
	if entry.Allows and not entry.Allows(floor.Position) then
		return nil
	end
	local eye = from + Vector3.new(0, Settings.SightHeight, 0)
	local goal = Vector3.new(point.X, floor.Position.Y + eye.Y - feet, point.Z)
	if Workspace:Raycast(eye, goal - eye, params) then
		return nil
	end
	return floor.Position
end

return Footing
