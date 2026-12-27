--!strict
-- Autopilot kapal utama menuju satu tujuan: jelajah mengikuti rute (SeaRoute), lalu merapat pelan bila tujuannya pulau.
-- Tidak memegang kapal langsung: step() mengembalikan arah & kecepatan untuk ShipService:SetAutopilot.
-- Angka: ShipOrdersConfig.Sail & Landing.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local SeaRoute = require(script.Parent.SeaRoute)

local SailConfig = Config.ShipOrders.Sail
local LandingConfig = Config.ShipOrders.Landing

export type Goal = {
	Point: Vector3, -- tempat berhenti di laut
	Reach: number?, -- ketepatan di Point (studs); nil = Sail.ApproachReach
	Shore: Vector3?, -- tujuannya pulau: setelah tiba di Point, maju pelan ke arah ini
}
export type Navigator = {
	Goal: Goal,
	Path: { Vector3 },
	From: Vector3, -- awal rute sekarang
	Landing: boolean,
	LandingSince: number,
	BlockedSince: number?,
}
export type Result = "Sailing" | "Arrived" | "NoRoute"

local Navigator = {}

local flat = Flat.vector

local function yawOf(direction: Vector3): number
	return math.atan2(-direction.X, -direction.Z)
end

function Navigator.new(position: Vector3, goal: Goal, sea: SeaRoute.Sea): Navigator?
	local path = SeaRoute.find(position, goal.Point, sea)
	if not path then
		return nil
	end
	return {
		Goal = goal,
		Path = path,
		From = flat(position),
		Landing = false,
		LandingSince = 0,
		BlockedSince = nil,
	}
end

-- Jarak sisa sepanjang rute.
function Navigator.remaining(self: Navigator, position: Vector3): number
	local total = 0
	local last = flat(position)
	for _, point in self.Path do
		total += (point - last).Magnitude
		last = point
	end
	return total
end

-- Air di depan haluan sudah dangkal atau ada daratan.
local function shoreAhead(hull: BasePart, draft: number): boolean
	local forward = Flat.unit(hull.CFrame.LookVector)
	local right = Vector3.new(-forward.Z, 0, forward.X)
	local bow = flat(hull.Position) + forward * (hull.Size.Z / 2 + LandingConfig.StopGap)
	for side = -1, 1 do
		if ShipSimulation.isShallow(bow + right * (side * LandingConfig.HalfWidth), draft) then
			return true
		end
	end
	return false
end

local function stepLanding(self: Navigator, hull: BasePart, draft: number, now: number): (Result, number, number)
	local shore = self.Goal.Shore :: Vector3
	local offset = flat(shore - hull.Position)
	local yaw = yawOf(Flat.unit(offset, hull.CFrame.LookVector))
	if offset.Magnitude < SailConfig.SeaReach or now - self.LandingSince > LandingConfig.TimeoutSeconds then
		return "Arrived", yaw, 0
	elseif shoreAhead(hull, draft) then
		return "Arrived", yaw, 0
	end
	local cosine = math.clamp(Flat.unit(hull.CFrame.LookVector):Dot(Flat.unit(offset)), -1, 1)
	local aligned = math.deg(math.acos(cosine)) <= LandingConfig.AlignDegrees
	return "Sailing", yaw, if aligned then LandingConfig.Speed else 0
end

-- `cruise` = kecepatan jelajah. Hasil: keadaan, yaw tujuan, kecepatan tujuan.
function Navigator.step(
	self: Navigator,
	hull: BasePart,
	cruise: number,
	draft: number,
	sea: SeaRoute.Sea,
	now: number
): (Result, number, number)
	if self.Landing then
		return stepLanding(self, hull, draft, now)
	end
	local position = flat(hull.Position)
	while #self.Path > 1 and (self.Path[1] - position).Magnitude <= SailConfig.WaypointReach do
		self.From = self.Path[1]
		table.remove(self.Path, 1)
	end
	local reach = self.Goal.Reach or (if self.Goal.Shore then SailConfig.ApproachReach else SailConfig.SeaReach)
	local target = self.Path[1]
	if #self.Path == 1 and (target - position).Magnitude <= reach then
		if self.Goal.Shore then
			self.Landing = true
			self.LandingSince = now
			return stepLanding(self, hull, draft, now)
		end
		return "Arrived", yawOf(Flat.unit(hull.CFrame.LookVector)), 0
	end

	-- Terdorong keluar rute (dipindah, ombak pertempuran): cari jalan baru.
	if SeaRoute.isClear(position, target, sea, position, self.Goal.Point) then
		self.BlockedSince = nil
	else
		local since = self.BlockedSince or now
		self.BlockedSince = since
		if now - since >= SailConfig.OffCourseSeconds then
			self.BlockedSince = nil
			local path = SeaRoute.find(position, self.Goal.Point, sea)
			if not path then
				return "NoRoute", 0, 0
			end
			self.Path, self.From = path, position
			target = path[1]
		end
	end

	local direction = Flat.unit(target - position, hull.CFrame.LookVector)
	local aligned = Flat.unit(hull.CFrame.LookVector):Dot(direction)
	local speed = cruise * math.clamp(aligned, SailConfig.TurningSpeedRatio, 1)
	local left = math.max(Navigator.remaining(self, position) - reach / 2, 1)
	speed = math.min(speed, math.sqrt(2 * SailConfig.SlowdownRate * left))
	return "Sailing", yawOf(direction), speed
end

return Navigator
