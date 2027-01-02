--!strict
-- Lepas sandar sebelum perintah Captain's Wheel dijalankan: keluar lurus dulu, baru boleh berbelok. Tanpa ini lambung
-- menyapu jetty dermaga dan melempar penumpangnya. Ada pantai di depan haluan = mundur (dorongan "Push Ship").
-- Angka: ShipOrdersConfig.Departure.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local SeaRoute = require(script.Parent.SeaRoute)

local DepartureConfig = Config.ShipOrders.Departure
local PROBE_STEP = 6

export type Departure = { From: Vector3, Distance: number, Backward: boolean, Yaw: number, Since: number }
export type Step = "Done" | "Push" | "Wait" | "Forward"

local Departure = {}

local function clearAhead(hull: BasePart, distance: number, draft: number): boolean
	local forward = Flat.unit(hull.CFrame.LookVector)
	for ahead = hull.Size.Z / 2, hull.Size.Z / 2 + distance, PROBE_STEP do
		if ShipSimulation.isShallow(Flat.vector(hull.Position) + forward * ahead, draft) then
			return false
		end
	end
	return true
end

-- nil = kapal di laut lepas, langsung jalan.
function Departure.new(hull: BasePart, dock: Vector3, draft: number, sea: SeaRoute.Sea, now: number): Departure?
	local position = Flat.vector(hull.Position)
	local docked = Flat.distance(position, dock) <= DepartureConfig.DockRadius
	if not docked and not SeaRoute.nearLand(position, DepartureConfig.LandDistance, sea) then
		return nil
	end
	local distance = if docked then DepartureConfig.DockDistance else DepartureConfig.ShoreDistance
	local _, yaw = hull.CFrame:ToOrientation()
	return {
		From = position,
		Distance = distance,
		Backward = not clearAhead(hull, distance, draft),
		Yaw = yaw,
		Since = now,
	}
end

function Departure.step(self: Departure, hull: BasePart, now: number): Step
	local moved = Flat.distance(hull.Position, self.From)
	if moved >= self.Distance or now - self.Since >= DepartureConfig.TimeoutSeconds then
		return "Done"
	elseif not self.Backward then
		if hull:GetAttribute("Grounded") == true then
			self.Backward = true
			return "Push"
		end
		return "Forward"
	end
	return if ((hull:GetAttribute("PushTime") or 0) :: number) > 0 then "Wait" else "Push"
end

return Departure
