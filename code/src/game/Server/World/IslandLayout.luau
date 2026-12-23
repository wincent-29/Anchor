--!strict
-- Layout polos sebuah pulau dari Config/Plans (daftarnya: IslandPlansConfig). Pulau tanpa Plan tetap balok polos.
-- Hasilnya Folder "Layout" di Model pulau: dibaca World/Surface (pijakan) dan membuat musuh memakai jalur Enemies/Route.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local PlanBlocks = require(script.Parent.PlanBlocks)

local PlansConfig = Config.IslandPlans

local IslandLayout = {}

local function placeOf(prefabId: string, name: string): Vector3?
	local plan = PlansConfig.Plans[prefabId]
	local place = plan and plan.Places[name]
	return if place then place.Position else nil
end

-- Id semua pulau yang sudah punya Plan, urut nama.
function IslandLayout.ids(): { string }
	local ids = {}
	for id in PlansConfig.Plans do
		table.insert(ids, id)
	end
	table.sort(ids)
	return ids
end

-- Balok rumput tebal = batu + pelat rumput yang menjorok, seperti pulau Lobby.
local function addCap(part: BasePart, parent: Instance)
	local cap = PlansConfig.Cap
	local grass = part:Clone()
	grass:ClearAllChildren()
	grass.Name = "Cap"
	grass.Size = Vector3.new(part.Size.X + cap.Overhang * 2, cap.Thickness, part.Size.Z + cap.Overhang * 2)
	grass.CFrame = part.CFrame * CFrame.new(0, (part.Size.Y - cap.Thickness) / 2, 0)
	grass.Parent = parent
	part.CFrame *= CFrame.new(0, -cap.Thickness / 2, 0)
	part.Size -= Vector3.new(0, cap.Thickness, 0)
	part.Color = PlansConfig.Tones.Rock
end

-- Letak Beacon relatif pusat permukaan tanah; nil bila pulau ini belum punya Plan.
function IslandLayout.beaconOffset(prefabId: string): Vector3?
	return placeOf(prefabId, "Beacon")
end

-- Tempat datang dari panel DEV (hanya alat uji; kapal pemain boleh bersandar di mana saja).
function IslandLayout.arrivalOffset(prefabId: string): Vector3?
	return placeOf(prefabId, "Arrival")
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
	ground.Color = PlansConfig.Tones.Rock
	ground.Material = Enum.Material.SmoothPlastic
	for _, block in plan.Blocks do
		local part = PlanBlocks.create(block, top, PlansConfig.Tones)
		if PlansConfig.NoCollide[block.Name] then
			part.CanCollide = false
		end
		if block.Tone == "Grass" and block.Size.Y > PlansConfig.Cap.MinHeight then
			addCap(part, folder)
		end
		part.Parent = folder
	end
	folder.Parent = island
end

return IslandLayout
