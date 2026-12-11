-- ARSIP (Workspace.Boat.Drive.BoatControl, Place 2 prototipe). Referensi saja, jangan di-require.
local runservice = game:GetService("RunService")
local currSpeed = script.Parent:WaitForChild("CurrSpeed")
local seat = script.Parent.Parent.Drive -- sesuaikan path ke VehicleSeat
local linearVelocity = script.Parent:WaitForChild("LinearVelocity")
local angularVelocity = script.Parent:WaitForChild("AngularVelocity")
local isOnWater = script.Parent:WaitForChild("IsOnWater") -- BoolValue

local minTurnMultiplier = 0.7
local timeToMaxTurn = 3
local currentTurn = 0
local turnAcceleration = seat.TurnSpeed / timeToMaxTurn

runservice.Heartbeat:Connect(function(dt)
	-- === CEK AIR ===
	if not isOnWater.Value then
		-- Kapal di darat: paksa berhenti
		currSpeed.Value = math.max(currSpeed.Value - dt * 20, 0)
		linearVelocity.VectorVelocity = seat.CFrame.LookVector * currSpeed.Value
		angularVelocity.AngularVelocity = Vector3.new(0, 0, 0)
		currentTurn = 0
		return
	end

	-- === KONTROL MAJU / MUNDUR ===
	if seat.ThrottleFloat > 0 then
		currSpeed.Value = math.min(currSpeed.Value + dt * 10, seat.MaxSpeed)
	elseif seat.ThrottleFloat < 0 then
		currSpeed.Value = math.max(currSpeed.Value - dt * 10, 0)
	end

	-- === KONTROL BELOK DINAMIS ===
	local maxSpeed = math.max(seat.MaxSpeed, 0.01)
	local speedRatio = currSpeed.Value / maxSpeed
	local turnModifier = 1 - (speedRatio * (1 - minTurnMultiplier))
	local dynamicTurnSpeed = seat.TurnSpeed * turnModifier

	local targetTurn = -seat.SteerFloat * dynamicTurnSpeed
	local maxChange = turnAcceleration * dt

	if currentTurn < targetTurn then
		currentTurn = math.min(currentTurn + maxChange, targetTurn)
	elseif currentTurn > targetTurn then
		currentTurn = math.max(currentTurn - maxChange, targetTurn)
	end

	-- === APPLY ===
	angularVelocity.AngularVelocity = Vector3.new(0, currentTurn, 0)
	linearVelocity.VectorVelocity = seat.CFrame.LookVector * currSpeed.Value
end)
-- Catatan: ServerScriptService.BoatControl di prototipe adalah salinan logika yang sama (workspace:WaitForChild("Boat")).
