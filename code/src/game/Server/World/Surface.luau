--!strict
-- Mencari pijakan sungguhan di sebuah daratan (Part "Ground" + isi Folder "Layout" bila ada, mis. teras Fortress),
-- supaya benda dan NPC tidak ditaruh di dalam balok.

local Workspace = game:GetService("Workspace")

local SKY = 200 -- awal pencarian dari atas
local STEP_UP = 3 -- pijakan setinggi ini di atas titik acuan masih dianggap lantai yang sama
local BODY = Vector3.new(2, 4, 2) -- ruang kosong yang dibutuhkan di atas pijakan

local Surface = {}

local function solids(ground: BasePart): { Instance }
	local layout = ground.Parent and ground.Parent:FindFirstChild("Layout")
	return if layout then { ground, layout } else { ground }
end

local function isFree(point: Vector3, include: { Instance }): boolean
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = include
	params.RespectCanCollide = true
	local space = CFrame.new(point + Vector3.new(0, BODY.Y / 2 + 1, 0))
	return #Workspace:GetPartBoundsInBox(space, BODY, params) == 0
end

-- Titik di lantai tepat di bawah `point`; bila `point` ada di dalam balok, permukaan teratas di atasnya.
function Surface.find(ground: BasePart, point: Vector3): Vector3
	local include = solids(ground)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = include
	params.RespectCanCollide = true
	local bottom = ground.Position.Y - ground.Size.Y
	for _, height in { point.Y + STEP_UP, ground.Position.Y + SKY } do
		local origin = Vector3.new(point.X, height, point.Z)
		local hit = Workspace:Raycast(origin, Vector3.new(0, bottom - height, 0), params)
		if hit and (height > point.Y + STEP_UP or isFree(hit.Position, include)) then
			return hit.Position
		end
	end
	return Vector3.new(point.X, ground.Position.Y + ground.Size.Y / 2, point.Z)
end

return Surface
