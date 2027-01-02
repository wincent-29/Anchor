--!strict
-- Dasar laut + kaki pulau, supaya daratan tidak mengapung. Mesh kaki: ServerStorage.Assets.IslandFoot
-- (assets/generators/IslandFoot.luau); tanpa aset itu, balok pasir polos menyambung pulau ke dasar laut.
-- Kontrak: Part "Foot" (pasir), "FootRock", "FootCoral" di Model daratannya. Kapal kandas di atas Foot/FootRock yang
-- lebih tinggi dari ShipsConfig.Grounding.BeachDepth; peluru meriam mengabaikan bagiannya yang di bawah air.

local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local WorldConfig = Config.World
local SeabedConfig = WorldConfig.Seabed
local FootConfig = SeabedConfig.Foot

local SEABED_GROUP = "Seabed"
local SHIP_GROUP = "Ship"

local Seabed = {}

local groupsReady = false

-- Lambung tidak tersangkut di lereng: berhentinya kapal diatur ShipSimulation, bukan tabrakan fisika.
local function ensureCollisionGroups()
	if groupsReady then
		return
	end
	groupsReady = true
	PhysicsService:RegisterCollisionGroup(SEABED_GROUP)
	PhysicsService:RegisterCollisionGroup(SHIP_GROUP)
	PhysicsService:CollisionGroupSetCollidable(SEABED_GROUP, SHIP_GROUP, false)
end

function Seabed.ignoreShip(ship: Model)
	ensureCollisionGroups()
	for _, part in ship:GetDescendants() do
		if part:IsA("BasePart") and part.CanCollide then
			part.CollisionGroup = SHIP_GROUP
		end
	end
end

local function block(name: string, size: Vector3, cframe: CFrame, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanTouch = false
	part.CastShadow = false
	part.Size = size
	part.CFrame = cframe
	part.Color = SeabedConfig.Color
	part.Material = Enum.Material.Sand
	part.TopSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

-- Lantai laut persegi, `half` stud ke tiap arah dari pusat peta.
function Seabed.build(half: number, parent: Instance)
	ensureCollisionGroups()
	local folder = Instance.new("Folder")
	folder.Name = "Seabed"
	local count = math.ceil(half * 2 / SeabedConfig.TileSize)
	local size = half * 2 / count
	local y = WorldConfig.SeaLevel - SeabedConfig.Depth - SeabedConfig.Thickness / 2
	for ix = 1, count do
		for iz = 1, count do
			local position = Vector3.new((ix - 0.5) * size - half, y, (iz - 0.5) * size - half)
			local part =
				block("SeabedTile", Vector3.new(size, SeabedConfig.Thickness, size), CFrame.new(position), folder)
			part.CollisionGroup = SEABED_GROUP
			part.Material = Enum.Material.SmoothPlastic -- Material.Sand memucatkan warna, tidak menyatu dengan kaki pulau
			local grain = Instance.new("Texture")
			grain.Face = Enum.NormalId.Top
			grain.Texture = SeabedConfig.Texture.Id
			grain.StudsPerTileU, grain.StudsPerTileV = SeabedConfig.Texture.Size, SeabedConfig.Texture.Size
			grain.Transparency = SeabedConfig.Texture.Transparency
			grain.Color3 = SeabedConfig.Texture.Tint
			grain.Parent = part
		end
	end
	folder.Parent = parent
end

-- `size` = lebar daratan yang disambung. `prefabId`: pulau berlubang memakai cetakannya sendiri ("IslandFoot_<Id>",
-- generators/IslandFootHollow.luau), sudah seukuran aslinya, karena laguna & celahnya punya dasar sendiri.
function Seabed.addFoot(land: Model, pivot: CFrame, size: Vector3, prefabId: string?)
	ensureCollisionGroups()
	local base = pivot * CFrame.new(0, WorldConfig.SeaLevel, 0)
	if prefabId and Config.IslandPlans.Hollow[prefabId] then
		local own = AssetStore.find(`IslandFoot_{prefabId}`)
		if own then
			local drop = CFrame.new(0, -(FootConfig.HollowDrop or 0), 0)
			for _, source in own:GetChildren() do
				if source:IsA("MeshPart") then
					local part = source:Clone()
					part.CFrame = base * drop * source.CFrame
					part.CollisionGroup = SEABED_GROUP
					part.Parent = land
				end
			end
		end
		return
	end
	local footSize = if prefabId then size * (FootConfig.IslandScale or 1) else size
	local template = AssetStore.find("IslandFoot")
	if not template then
		local height = SeabedConfig.Depth - FootConfig.GreyboxTop
		local foot = block(
			"Foot",
			Vector3.new(footSize.X, height, footSize.Z),
			pivot * CFrame.new(0, WorldConfig.SeaLevel - FootConfig.GreyboxTop - height / 2, 0),
			land
		)
		foot.CollisionGroup = SEABED_GROUP
		return
	end
	-- Putaran seperempat supaya batu & karang tiap pulau tidak berada di tempat yang sama.
	local quarter = math.floor(math.abs(pivot.X) + math.abs(pivot.Z)) % 4
	local turned = base * CFrame.Angles(0, quarter * math.pi / 2, 0)
	local swap = quarter % 2 == 1
	local scale = Vector3.new(
		(if swap then footSize.Z else footSize.X) / FootConfig.MeshWidth,
		1,
		(if swap then footSize.X else footSize.Z) / FootConfig.MeshWidth
	)
	for _, source in template:GetChildren() do
		if source:IsA("MeshPart") then
			local part = source:Clone()
			part.Size = source.Size * scale
			-- Mesh diputar 180 derajat di cetakannya, jadi skala sumbunya tetap searah.
			part.CFrame = turned * CFrame.new(source.Position * scale) * source.CFrame.Rotation
			part.CollisionGroup = SEABED_GROUP
			part.Parent = land
		end
	end
end

return Seabed
