--!strict
-- Mencari pijakan sungguhan di sebuah daratan (Part "Ground" + isi Folder "Layout" bila ada, mis. teras Fortress),
-- supaya benda dan NPC tidak ditaruh di dalam balok.

local Workspace = game:GetService("Workspace")

local SKY = 200 -- awal pencarian dari atas
local STEP_UP = 3 -- pijakan setinggi ini di atas titik acuan masih dianggap lantai yang sama
local PROBE = Vector3.one * 0.1 -- ukuran pemeriksa "di dalam balok"
local MAX_BARRIERS = 8 -- penghalang bertumpuk yang ditembus satu pencarian

local Surface = {}

local function solids(ground: BasePart): { Instance }
	local layout = ground.Parent and ground.Parent:FindFirstChild("Layout")
	return if layout then { ground, layout } else { ground }
end

-- true bila titik ini ada di dalam balok (mis. acuan setinggi tanah di bawah teras tinggi).
local function isBuried(point: Vector3, include: { Instance }): boolean
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = include
	params.RespectCanCollide = true
	return #Workspace:GetPartBoundsInBox(CFrame.new(point), PROBE, params) > 0
end

-- Raycast yang menembus penghalang tak terlihat di atas batu & atap (IslandLayout "Barrier"): puncaknya bukan pijakan.
local function castPastBarriers(origin: Vector3, bottom: number, include: { Instance }): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = include
	params.RespectCanCollide = true
	local from = origin
	for _ = 1, MAX_BARRIERS do
		local hit = Workspace:Raycast(from, Vector3.new(0, bottom - from.Y, 0), params)
		if not hit or hit.Instance.Name ~= "Barrier" then
			return hit
		end
		from = hit.Position - Vector3.new(0, 0.05, 0) -- dari dalam penghalang: Part itu tidak terkena lagi
	end
	return nil
end

-- Titik di lantai tepat di bawah `point`; bila `point` ada di dalam balok, permukaan teratas di atasnya.
-- Beri `point` setinggi lantainya bila diketahui: di dalam bangunan hasilnya tetap lantai, bukan atap.
function Surface.find(ground: BasePart, point: Vector3): Vector3
	local include = solids(ground)
	local bottom = ground.Position.Y - ground.Size.Y
	local origin = point + Vector3.new(0, STEP_UP, 0)
	if isBuried(origin, include) then
		origin = Vector3.new(point.X, ground.Position.Y + SKY, point.Z)
	end
	local hit = castPastBarriers(origin, bottom, include)
	return if hit then hit.Position else Vector3.new(point.X, ground.Position.Y + ground.Size.Y / 2, point.Z)
end

return Surface
