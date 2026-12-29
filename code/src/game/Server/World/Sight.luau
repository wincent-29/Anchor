--!strict
-- Garis pandang & jalur peluru di darat: terhalang daratan, bangunan pulau, dan bangunan Fortress.
-- Penghalang tak terlihat pulau (IslandLayout "Barrier") ditembus: peluru tidak boleh berhenti di udara kosong.

local Workspace = game:GetService("Workspace")

local SOLID = { "Landmasses", "FortSites", "EnemyGallery" } -- anak Workspace.World
local INVISIBLE = "Barrier"
local MAX_SKIPS = 4
local SKIP_STEP = 0.05 -- studs

local Sight = {}

local function solids(): { Instance }
	local list: { Instance } = {}
	local world = Workspace:FindFirstChild("World")
	if world then
		for _, name in SOLID do
			local item = world:FindFirstChild(name)
			if item then
				table.insert(list, item)
			end
		end
	end
	return list
end

-- Benda padat pertama di antara kedua titik.
function Sight.cast(from: Vector3, to: Vector3): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = solids()
	params.RespectCanCollide = true
	local start = from
	for _ = 0, MAX_SKIPS do
		local direction = to - start
		if direction.Magnitude < SKIP_STEP then
			return nil
		end
		local hit = Workspace:Raycast(start, direction, params)
		if not hit or hit.Instance.Name ~= INVISIBLE then
			return hit
		end
		start = hit.Position + direction.Unit * SKIP_STEP
	end
	return nil
end

function Sight.clear(from: Vector3, to: Vector3): boolean
	return Sight.cast(from, to) == nil
end

return Sight
