--!strict
-- Timing bar meriam (fungsi murni, dipakai server untuk menilai & klien untuk menggambar).
-- position: penanda bolak-balik 0..1 sejak ReadyAt. evaluate: zona + pengali damage (Balancing.CannonZones).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Timing = Config.Combat.Cannon.Timing
local Zones = Config.Balancing.CannonZones

export type Zone = "Miss" | "Normal" | "Perfect"

local CannonTiming = {}

-- Gelombang segitiga: 0 -> 1 -> 0 dalam satu Period.
function CannonTiming.position(elapsed: number): number
	local phase = (elapsed % Timing.Period) / Timing.Period
	return if phase < 0.5 then phase * 2 else 2 - phase * 2
end

-- Makin dekat pusat (0.5) makin tinggi pengalinya. Meleset memakai NormalMin.
function CannonTiming.evaluate(position: number): (Zone, number)
	local distance = math.abs(position - 0.5)
	local perfectHalf = Timing.PerfectWidth / 2
	local normalHalf = math.max(Timing.NormalWidth / 2, perfectHalf)
	if distance <= perfectHalf then
		local t = 1 - distance / math.max(perfectHalf, 1e-4)
		return "Perfect", Zones.PerfectMin + (Zones.PerfectMax - Zones.PerfectMin) * t
	elseif distance <= normalHalf then
		local t = 1 - (distance - perfectHalf) / math.max(normalHalf - perfectHalf, 1e-4)
		return "Normal", Zones.NormalMin + (Zones.NormalMax - Zones.NormalMin) * t
	end
	return "Miss", Zones.NormalMin
end

return CannonTiming
