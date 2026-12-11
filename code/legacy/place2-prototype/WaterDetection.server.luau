-- ARSIP (Workspace.Boat.Drive.WaterDetection, Place 2 prototipe). Referensi saja, jangan di-require.
local runservice = game:GetService("RunService")
local boat = script.Parent.Parent -- Model Boat
local basePart = boat:WaitForChild("BasePart")
local isOnWater = boat:WaitForChild("Drive"):WaitForChild("IsOnWater") -- BoolValue, buat dulu

local raycastParams = RaycastParams.new()
raycastParams.FilterDescendantsInstances = { boat }
raycastParams.FilterType = Enum.RaycastFilterType.Exclude

runservice.Heartbeat:Connect(function()
	-- Tembak raycast ke bawah dari BasePart
	local rayOrigin = basePart.Position
	local rayDirection = Vector3.new(0, -10, 0)
	local result = workspace:Raycast(rayOrigin, rayDirection, raycastParams)

	if result then
		-- Cek apakah yang kena adalah Terrain dengan material Water
		local isWater = result.Instance == workspace.Terrain and result.Material == Enum.Material.Water
		isOnWater.Value = isWater
	else
		isOnWater.Value = false
	end
end)
