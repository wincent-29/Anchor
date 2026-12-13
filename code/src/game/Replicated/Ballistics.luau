--!strict
-- Lintasan peluru meriam yang sama persis di server (kena/tidak) & klien (gambar, penanda bidik).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local BallConfig = Config.Combat.Cannonball

local Ballistics = {}

-- Kecepatan awal supaya peluru dari `origin` jatuh tepat di `target`.
function Ballistics.solve(origin: Vector3, target: Vector3): Vector3
	local offset = target - origin
	local flat = Vector3.new(offset.X, 0, offset.Z)
	local flightTime = math.max(flat.Magnitude / BallConfig.Speed, 0.05)
	local rise = offset.Y / flightTime + 0.5 * BallConfig.Gravity * flightTime
	return flat / flightTime + Vector3.new(0, rise, 0)
end

function Ballistics.positionAt(origin: Vector3, velocity: Vector3, elapsed: number): Vector3
	return origin + velocity * elapsed - Vector3.new(0, 0.5 * BallConfig.Gravity * elapsed * elapsed, 0)
end

return Ballistics
