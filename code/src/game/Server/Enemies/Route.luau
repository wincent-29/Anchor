--!strict
-- Jalur musuh darat di medan bertingkat (Fortress). Gerbang tertutup tetap dilewati jalur ini (PathfindingModifier
-- PassThrough) dengan biaya ClosedPathCost, jadi musuh berjalan ke gerbang lalu menghancurkannya.
--   local route = Route.new(); local point = Route.follow(route, root.Position, goal, now)

local PathfindingService = game:GetService("PathfindingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local Siege = Config.Enemies.Siege

export type Route = { Points: { Vector3 }, Goal: Vector3?, Time: number, Busy: boolean, Radius: number, Height: number }

local NUDGES = {
	Vector3.zero,
	Vector3.new(1, 0, 0),
	Vector3.new(-1, 0, 0),
	Vector3.new(0, 0, 1),
	Vector3.new(0, 0, -1),
}

local Route = {}

-- Label PathfindingModifier untuk gerbang yang tertutup.
Route.ClosedLabel = "ClosedGate"

function Route.new(radius: number?, height: number?): Route
	return {
		Points = {},
		Goal = nil,
		Time = 0,
		Busy = false,
		Radius = math.max(radius or Siege.AgentRadius, Siege.AgentRadius),
		Height = math.max(height or Siege.AgentHeight, Siege.AgentHeight),
	}
end

-- Cari ulang jalur secepatnya (mis. karena macet).
function Route.reset(route: Route)
	route.Goal = nil
end

local function request(route: Route, from: Vector3, goal: Vector3, now: number)
	route.Busy = true
	route.Time = now
	route.Goal = goal
	task.spawn(function()
		local path: Path = PathfindingService:CreatePath({
			AgentRadius = route.Radius,
			AgentHeight = route.Height,
			AgentCanJump = false,
			Costs = { [Route.ClosedLabel] = Config.FortGates.ClosedPathCost },
		})
		-- Sasaran yang menempel dinding tidak punya jalur persis ke sana: coba titik di sekelilingnya.
		local found = false
		for _, nudge in NUDGES do
			local ok = pcall(function()
				path:ComputeAsync(from, goal + nudge * Siege.NudgeDistance)
			end)
			found = ok and path.Status == Enum.PathStatus.Success
			if found then
				break
			end
		end
		route.Busy = false
		if not found then
			return -- tetap memakai jalur lama
		end
		local points: { Vector3 } = {}
		for index, waypoint in path:GetWaypoints() do
			if index > 1 then
				table.insert(points, waypoint.Position)
			end
		end
		route.Points = points
	end)
end

-- Titik berikutnya menuju `goal`; nil bila belum ada jalur.
function Route.follow(route: Route, position: Vector3, goal: Vector3, now: number): Vector3?
	local previous = route.Goal
	local moved = previous == nil or (previous - goal).Magnitude > Siege.RepathDistance
	local wait = if moved then Siege.RepathSeconds else Siege.RefreshSeconds
	if not route.Busy and now - route.Time >= wait then
		request(route, position, goal, now)
	end
	while route.Points[1] and Flat.reached(route.Points[1], position, Siege.WaypointReach, Siege.WaypointHeight) do
		table.remove(route.Points, 1)
	end
	return route.Points[1]
end

return Route
