--!strict
-- Tugas memegang kemudi selama perintah Captain's Wheel berjalan (dinyalakan ShipOrderService). Satu kru AI berdiri di
-- kemudi dan tidak menembak atau menambal; arah kapalnya sendiri dihitung ShipOrderService. Kru AI lain bekerja biasa.

local ShipService = require(script.Parent.Parent.Services.ShipService)
local Crew = require(script.Parent.Crew)
local Types = require(script.Parent.Types)

local KEY = "Helm"

local HelmDuty = {}

local active = false

function HelmDuty.set(on: boolean)
	active = on
end

-- true bila AI ini (akan) memegang kemudi, jadi ia tidak ikut turun ke darat.
function HelmDuty.isFor(crew: Types.Crew): boolean
	return active and crew.Body.Mode == "Ship" and Crew.isFree(crew, KEY)
end

-- Klaim kemudi dan berikan letaknya (dunia); nil = bukan tugasnya.
function HelmDuty.claim(crew: Types.Crew): BasePart?
	if not HelmDuty.isFor(crew) then
		return nil
	end
	local ship = ShipService:GetSessionShip()
	local seat = ship and ship:FindFirstChild("HelmSeat")
	if not seat or not seat:IsA("BasePart") or not Crew.claim(crew, KEY) then
		return nil
	end
	return seat
end

return HelmDuty
