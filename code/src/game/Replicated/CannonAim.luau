--!strict
-- Menjepit titik bidik meriam ke jarak MinRange..maxRange dan sudut ConeDegrees dari arah laras, di bidang datar.
-- Dipakai server (validasi) dan klien (penanda bidik) agar sama persis.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local CannonConfig = Config.Combat.Cannon
local SeaLevel = Config.World.SeaLevel

local CannonAim = {}

-- `muzzle` = posisi moncong, `forward` = arah laras (boleh miring; hanya komponen datar dipakai).
function CannonAim.clamp(muzzle: Vector3, forward: Vector3, target: Vector3, maxRange: number): Vector3
	local flatForward = Vector3.new(forward.X, 0, forward.Z)
	flatForward = if flatForward.Magnitude > 1e-3 then flatForward.Unit else Vector3.new(0, 0, -1)
	local offset = Vector3.new(target.X - muzzle.X, 0, target.Z - muzzle.Z)
	local distance = offset.Magnitude
	local angle = 0
	if distance > 1e-3 then
		angle = math.atan2(flatForward:Cross(offset).Y, flatForward:Dot(offset))
	end
	local cone = math.rad(CannonConfig.ConeDegrees)
	angle = math.clamp(angle, -cone, cone)
	distance = math.clamp(distance, CannonConfig.MinRange, maxRange)
	local direction = CFrame.fromAxisAngle(Vector3.yAxis, angle):VectorToWorldSpace(flatForward)
	local point = muzzle + direction * distance
	return Vector3.new(point.X, SeaLevel, point.Z)
end

return CannonAim
