-- ARSIP (StarterPlayerScripts.RayPos, Place 2 prototipe). Referensi saja, jangan di-require.
-- Catatan: di prototipe script.Parent dianggap karakter (seharusnya di StarterCharacterScripts).
local RunService = game:GetService("RunService")

local character = script.Parent
local humanoidRootPart = character:WaitForChild("HumanoidRootPart")
local humanoid = character:WaitForChild("Humanoid")

local raycastParams = RaycastParams.new()
raycastParams.FilterDescendantsInstances = { character }
raycastParams.FilterType = Enum.RaycastFilterType.Exclude

local lastPart = nil
local lastPartCFrame = nil

local MAX_DELTA = 50 -- threshold sanity check (stud per frame)

RunService.Heartbeat:Connect(function()
	if humanoid.Sit then
		lastPart = nil
		lastPartCFrame = nil
		return
	end

	local rayOrigin = humanoidRootPart.Position
	local rayDirection = Vector3.new(0, -5, 0)
	local raycastResult = workspace:Raycast(rayOrigin, rayDirection, raycastParams)

	if raycastResult then
		local hitPart = raycastResult.Instance
		local currentPartCFrame = hitPart.CFrame

		if lastPart == hitPart and lastPartCFrame then
			-- Sanity check: kalau kapal tiba-tiba teleport, skip frame ini
			local delta = (currentPartCFrame.Position - lastPartCFrame.Position).Magnitude
			if delta < MAX_DELTA then
				-- Hitung posisi karakter relatif terhadap lantai di frame sebelumnya
				local relativePosition = lastPartCFrame:ToObjectSpace(humanoidRootPart.CFrame)
				-- Apply ke posisi lantai yang baru
				humanoidRootPart.CFrame = currentPartCFrame * relativePosition
			end
		end

		-- Simpan state untuk frame berikutnya
		lastPart = hitPart
		lastPartCFrame = currentPartCFrame
	else
		lastPart = nil
		lastPartCFrame = nil
	end
end)
