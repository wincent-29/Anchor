--!strict
-- Tempat melihat pulau hasil desain tanpa mencarinya di peta: satu contoh tiap Plan (IslandPlansConfig), berjajar jauh
-- di bawah dasar laut. Dibuat saat pertama kali dibuka dari panel DEV, jadi server biasa tidak pernah memuatnya.
-- Musuh & container memakai sistem asli; titik Tool dan X hanya tiang bertulisan. Beacon-nya hanya bentuk, kecuali di
-- pulau ber-quest: quest & Beacon-nya jalan penuh supaya bisa diuji tanpa berlayar (tanpa pertempuran laut).
-- Kontrak: Workspace.World.Showcase > Model prefabId (Attribute Kind = "Showcase", Layer 1). Angka: WorldConfig.Showcase.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local IslandCatalog = require(ReplicatedStorage.GameShared.IslandCatalog)
local ContainerService = require(script.Parent.ContainerService)
local EnemyService = require(script.Parent.EnemyService)
local IslandQuestService = require(script.Parent.IslandQuestService)
local IslandLayout = require(script.Parent.Parent.World.IslandLayout)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local Monolith = require(script.Parent.Parent.World.Monolith)
local Seabed = require(script.Parent.Parent.World.Seabed)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local WorldService = require(script.Parent.WorldService)

local ShowcaseConfig = Config.World.Showcase

local ShowcaseService = {}

local random = Random.new()
local islands: { [string]: Model } = {}

local function folder(): Instance
	local world = Workspace:WaitForChild("World")
	local existing = world:FindFirstChild("Showcase")
	if existing then
		return existing
	end
	local created = Instance.new("Folder")
	created.Name = "Showcase"
	created.Parent = world
	return created
end

local function seaSize(size: Vector3): number
	return math.max(ShowcaseConfig.SeaSize, math.max(size.X, size.Z) + ShowcaseConfig.SeaMargin * 2)
end

-- Letak contoh ke-`index`: laut tiap pulau berjajar tanpa bertumpuk, selebar pulaunya.
local function originOf(index: number): Vector3
	local offset, previous = 0, nil :: number?
	for order, id in IslandLayout.ids() do
		local prefab = IslandCatalog.find(id)
		local width = if prefab then seaSize(prefab.Size) else ShowcaseConfig.SeaSize
		if previous then
			offset += (previous + width) / 2 + ShowcaseConfig.Gap
		end
		if order == index then
			break
		end
		previous = width
	end
	return ShowcaseConfig.Origin + Vector3.new(offset, 0, 0)
end

-- Laut pura-pura: padat, supaya tepi air bisa dilihat dari bawah & pemain tidak jatuh.
local function addSea(model: Model, pivot: CFrame, width: number)
	local sea = Instance.new("Part")
	sea.Name = "Sea"
	sea.Anchored = true
	sea.Size = Vector3.new(width, 2, width)
	sea.CFrame = pivot * CFrame.new(0, Config.World.SeaLevel - 1, 0)
	sea.Color = ShowcaseConfig.SeaColor
	sea.Material = Enum.Material.SmoothPlastic
	sea.TopSurface = Enum.SurfaceType.Smooth
	sea.Parent = model
end

local function addPole(spot: CFrame, text: string, color: Color3, parent: Instance)
	local pole = Instance.new("Part")
	pole.Name = `{text}Spot`
	pole.Anchored = true
	pole.CanCollide = false
	pole.CastShadow = false
	pole.Material = Enum.Material.Neon
	pole.Color = color
	pole.Size = ShowcaseConfig.PoleSize
	pole.CFrame = spot * CFrame.new(0, pole.Size.Y / 2, 0)
	WorldLabel.create(pole, text, { Height = pole.Size.Y / 2 + 1, MaxDistance = 90 })
	pole.Parent = parent
end

local function fill(model: Model, prefabId: string)
	local override = IslandPlanner.override(prefabId)
	local content = Config.IslandContent.Types[model:GetAttribute("IslandType") :: string]
	local kinds = override.EnemyKinds or content.EnemyKinds
	local count = if override.EnemyOrder
		then #override.EnemyOrder
		else IslandPlanner.pick(random, override.Enemies or content.Enemies)
	local hasQuest = IslandQuestService:HasQuest(prefabId)
	for index, spot in if hasQuest then {} else IslandSpots.list(model, "Enemy") do
		if index <= count then
			EnemyService:Spawn(IslandPlanner.enemyAt(random, prefabId, kinds, index), spot, model)
		elseif not (override.EnemyOrder or override.Enemies) then
			addPole(spot, "Enemy", ShowcaseConfig.EnemyPoleColor, model)
		end
	end
	for _, spot in IslandSpots.list(model, "Container") do
		ContainerService:Spawn(IslandPlanner.pick(random, IslandSpots.containerKinds(model, spot)), spot, 1)
	end
	for kind, color in ShowcaseConfig.PoleColors do
		if hasQuest and kind == "Guard" then
			continue -- guard-nya sungguhan
		end
		for _, spot in IslandSpots.list(model, kind) do
			addPole(spot, if kind == "Mark" then "X" else kind, color, model)
		end
	end
end

-- Kapal musuh diam (tanpa AI & HP) sebagai pembanding jarak tembak.
local function addShips(model: Model, prefabId: string, pivot: CFrame)
	for _, info in ShowcaseConfig.Ships[prefabId] or {} do
		local template = ServerStorage.Assets.EnemyShips:FindFirstChild(info.Id)
		if template then
			local ship = template:Clone()
			for _, part in ship:GetDescendants() do
				if part:IsA("BasePart") then
					part.Anchored = true
				end
			end
			local at = info.Position + Vector3.yAxis * Config.World.SeaLevel
			ship:PivotTo(
				pivot
					* CFrame.new(at)
					* CFrame.Angles(0, math.rad(info.Yaw), 0)
					* CFrame.Angles(math.rad(info.Pitch or 0), 0, 0)
			)
			ship.Parent = model
		end
	end
end

local function build(prefabId: string, index: number): Model?
	local prefab = IslandCatalog.find(prefabId)
	if not prefab then
		return nil
	end
	local pivot = CFrame.new(originOf(index))
	local model = WorldService.newLand(prefabId, pivot, prefab.Size, prefab.Color)
	model:SetAttribute("Kind", "Showcase")
	model:SetAttribute("Layer", 1)
	model:SetAttribute("IslandType", prefab.Type)
	model:SetAttribute("PrefabId", prefabId)
	local ground = model.PrimaryPart :: BasePart
	local foot = (IslandLayout.beaconOffset(prefabId) or Vector3.zero) + Vector3.new(0, ground.Size.Y / 2, 0)
	local beacon = Monolith.build(model, ground.CFrame * CFrame.new(foot), {
		Scale = 1,
		Tint = Config.Beacon.StoneTint,
		IsFinal = false,
	})
	if IslandQuestService:HasQuest(prefabId) then
		beacon:SetAttribute("Showcase", true)
		beacon:SetAttribute("Layer", 1)
		beacon:SetAttribute("Lit", false)
		beacon:AddTag(WorldService.BeaconTag)
	end
	IslandLayout.build(model, prefabId, true)
	addSea(model, pivot, seaSize(prefab.Size))
	if Config.IslandPlans.Hollow[prefabId] then -- pantainya melandai lewat dasar lautnya sendiri
		Seabed.addFoot(model, pivot, prefab.Size, prefabId)
	end
	model.Parent = folder()
	fill(model, prefabId)
	IslandQuestService:Install(model)
	addShips(model, prefabId, pivot)
	return model
end

-- Titik datang di contoh pulau itu (dibuat bila belum ada); nil bila Id tidak dikenal.
function ShowcaseService:Open(prefabId: string): Vector3?
	local index = table.find(IslandLayout.ids(), prefabId)
	if not index then
		return nil
	end
	local model = islands[prefabId] or build(prefabId, index)
	if not model then
		return nil
	end
	islands[prefabId] = model
	local ground = model.PrimaryPart :: BasePart
	local arrival = IslandLayout.arrivalOffset(prefabId) or Vector3.zero
	return (ground.CFrame * CFrame.new(arrival + Vector3.new(0, ground.Size.Y / 2, 0))).Position
end

function ShowcaseService:GetIslands(): { Model }
	local list = {}
	for _, model in islands do
		table.insert(list, model)
	end
	return list
end

return ShowcaseService
