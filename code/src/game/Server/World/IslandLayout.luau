--!strict
-- Layout polos sebuah pulau dari Config/Plans (daftarnya: IslandPlansConfig). Pulau tanpa Plan tetap balok polos.
-- Hasilnya Folder "Layout" di Model pulau: dibaca World/Surface (pijakan) dan membuat musuh memakai jalur Enemies/Route.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local PlanBlocks = require(script.Parent.PlanBlocks)

local PlansConfig = Config.IslandPlans

local IslandLayout = {}

-- Letak Beacon relatif pusat permukaan tanah; nil bila pulau ini belum punya Plan.
function IslandLayout.beaconOffset(prefabId: string): Vector3?
	local plan = PlansConfig.Plans[prefabId]
	return if plan then plan.Places.Beacon.Position else nil
end

function IslandLayout.build(island: Model, prefabId: string)
	local plan = PlansConfig.Plans[prefabId]
	if not plan then
		return
	end
	local ground = island.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	local folder = Instance.new("Folder")
	folder.Name = "Layout"
	for _, block in plan.Blocks do
		local part = PlanBlocks.create(block, top, PlansConfig.Tones)
		if PlansConfig.NoCollide[block.Name] then
			part.CanCollide = false
		end
		part.Parent = folder
	end
	folder.Parent = island
end

return IslandLayout
