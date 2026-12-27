--!strict
-- Kapal tempat pemain lokal berdiri / duduk. nil, nil = tidak di kapal.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)

local ShipAboard = {}

function ShipAboard.find(): (Model?, BasePart?)
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return nil, nil
	end
	local found: Model?, foundHull: BasePart? = nil, nil
	ShipSimulation.forEachShip(function(model, hull)
		if ShipSimulation.isAboard(model, hull, root.Position) then
			found, foundHull = model, hull
		end
	end)
	return found, foundHull
end

return ShipAboard
