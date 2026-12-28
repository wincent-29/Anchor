--!strict
-- Dunia Main Game: Fortress di pusat (dibangun saat Init) + peta hex hasil MapGenerator (dibangun saat sesi
-- terikat karena jumlah layer bergantung Game Mode). Pulau masih GREYBOX (Design Backlog GM-02 / GM-05).
-- Kontrak:
--   Workspace > Folder "World" > Folder "Landmasses" (semua daratan + beting; dipakai deteksi kandas)
--     > Model "Fortress" | "Island_<q>_<r>" (Part "Ground", Part "Shoal", Part "Beacon", "Foot*")
--       Attribute Model: Q, R, Layer, Kind ("Fortress"/"Island"), IslandType, PrefabId, ChainId, ChainIndex.
--   Attribute Workspace: MapSeed, MapLayerCount, HexRadius, UnlockedLayer (dikelola BeaconService).
-- SpawnLocation dipindah ke atas Fort agar pemain tidak jatuh ke laut sebelum naik kapal.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local MapGenerator = require(script.Parent.Parent.Map.MapGenerator)
local FortressLayout = require(script.Parent.Parent.World.FortressLayout)
local IslandLayout = require(script.Parent.Parent.World.IslandLayout)
local Monolith = require(script.Parent.Parent.World.Monolith)
local Seabed = require(script.Parent.Parent.World.Seabed)
local SwimSimulation = require(ReplicatedStorage.GameShared.SwimSimulation)
local GameSessionService = require(script.Parent.GameSessionService)

local WorldConfig = Config.World
local BeaconConfig = Config.Beacon

local WorldService = {}
WorldService.Critical = true

WorldService.BeaconTag = "Beacon"

local landmasses: Folder
local mapData: MapGenerator.MapData? = nil
local mapBuilt = false
local mapReadyEvent = Instance.new("BindableEvent")

-- (mapData) sekali setelah semua pulau dibangun.
WorldService.MapReady = mapReadyEvent.Event

local islandsChangedEvent = Instance.new("BindableEvent")
-- Setelah pulau peta diganti (SwapIsland): simpanan letak pulau di service lain harus dihitung ulang.
WorldService.IslandsChanged = islandsChangedEvent.Event

local function landmass(name: string, pivot: CFrame, size: Vector3, color: Color3): Model
	local model = Instance.new("Model")
	model.Name = name

	-- Daratan: puncak sedikit di atas laut.
	local ground = Instance.new("Part")
	ground.Name = "Ground"
	ground.Anchored = true
	ground.Size = size
	ground.CFrame = pivot * CFrame.new(0, WorldConfig.SeaLevel + WorldConfig.GroundHeight - size.Y / 2, 0)
	ground.Color = color
	ground.Material = Enum.Material.Sand
	ground.TopSurface = Enum.SurfaceType.Smooth
	ground.Parent = model

	-- Beting: batas aman yang dibaca kapal musuh. Lereng yang terlihat dibuat World/Seabed.
	local shoal = Instance.new("Part")
	shoal.Name = "Shoal"
	shoal.Anchored = true
	shoal.CanCollide = false
	local margin = WorldConfig.ShoalWidth * 2
	shoal.Size = Vector3.new(size.X + margin, WorldConfig.ShoalThickness, size.Z + margin)
	shoal.CFrame = pivot
		* CFrame.new(0, WorldConfig.SeaLevel - WorldConfig.ShoalDepth - WorldConfig.ShoalThickness / 2, 0)
	shoal.Transparency = 1
	shoal.CastShadow = false
	shoal.Parent = model

	model.PrimaryPart = ground
	return model
end

-- Daratan polos di `pivot`, juga dipakai ShowcaseService. Belum diberi Parent.
WorldService.newLand = landmass

-- Monolith Beacon (World/Monolith). Logika menyalakannya di BeaconService (Tag "Beacon").
local function addBeacon(model: Model, layer: number, isFinal: boolean, offset: Vector3?, tint: Color3?)
	local ground = model.PrimaryPart :: BasePart
	-- Agak ke pinggir agar tidak menutupi tengah pulau.
	local inset = math.min(ground.Size.X, ground.Size.Z) * 0.25
	local foot = offset or Vector3.new(inset, 0, inset)
	local beacon = Monolith.build(model, ground.CFrame * CFrame.new(foot + Vector3.new(0, ground.Size.Y / 2, 0)), {
		Scale = if isFinal then BeaconConfig.FinalScale else 1,
		Tint = tint or BeaconConfig.StoneTint,
		IsFinal = isFinal,
	})
	beacon:SetAttribute("Layer", layer)
	beacon:SetAttribute("IsFinal", isFinal)
	beacon:SetAttribute("Lit", false)
	CollectionService:AddTag(beacon, WorldService.BeaconTag)
end

local function oceanHalf(layerCount: number): number
	return HexGrid.mapExtent(layerCount, WorldConfig.Map.HexRadius) + WorldConfig.OceanMargin
end

local function newSeed(): number
	local debugSeed = WorldConfig.Map.DebugSeed
	if debugSeed then
		return debugSeed
	end
	return Random.new():NextInteger(1, 2 ^ 31 - 1)
end

local function buildIsland(cell: MapGenerator.HexCell, hexRadius: number): Model?
	local prefab = MapGenerator.prefabFor(cell)
	if not prefab then
		return nil
	end
	local center = HexGrid.toWorld(cell.Q, cell.R, hexRadius) + cell.Offset
	local pivot = CFrame.new(center.X, 0, center.Z) * CFrame.Angles(0, cell.Yaw, 0)
	local model = landmass(`Island_{cell.Q}_{cell.R}`, pivot, prefab.Size, prefab.Color)
	model:SetAttribute("Q", cell.Q)
	model:SetAttribute("R", cell.R)
	model:SetAttribute("Layer", cell.Layer)
	model:SetAttribute("Kind", cell.Kind)
	model:SetAttribute("IslandType", cell.IslandType)
	model:SetAttribute("PrefabId", cell.PrefabId)
	if cell.ChainId then
		model:SetAttribute("ChainId", cell.ChainId)
		model:SetAttribute("ChainIndex", cell.ChainIndex)
	end
	-- Untuk kabut klien: pulau jauh belum ter-streaming, tetapi Attribute model selalu ada.
	model:SetAttribute("Center", Vector3.new(center.X, WorldConfig.SeaLevel, center.Z))
	model:SetAttribute("Size", prefab.Size)
	addBeacon(model, cell.Layer, cell.IslandType == "Final", IslandLayout.beaconOffset(prefab.Id))
	IslandLayout.build(model, prefab.Id)
	Seabed.addFoot(model, pivot, prefab.Size, prefab.Id)
	model.Parent = landmasses
	return model
end

local function buildMap(mode: string)
	if mapBuilt then
		return
	end
	mapBuilt = true

	local seed = newSeed()
	local data = MapGenerator.generate(mode, seed)
	mapData = data

	local islandCount = 0
	for _, cell in data.Cells do
		if cell.Kind == "Island" then
			islandCount += 1
			buildIsland(cell, data.HexRadius)
		end
	end

	Workspace:SetAttribute("MapSeed", seed)
	Workspace:SetAttribute("MapLayerCount", data.LayerCount)
	print(`[World] Peta {mode} seed {seed}: {data.LayerCount} layer, {islandCount} pulau, rantai {data.ChainId or "-"}`)
	mapReadyEvent:Fire(data)
end

-- Alat uji (DevService): pulau `prefabId` menggantikan satu pulau biasa di peta. Dipilih yang setipe dulu, lalu layer
-- terdalam; Final Island & pulau cerita tidak diganti. nil bila tidak ada yang bisa diganti.
function WorldService:SwapIsland(prefabId: string): Model?
	local data = mapData
	local islandType = MapGenerator.typeOf(prefabId)
	if not data or not islandType then
		return nil
	end
	local best: MapGenerator.HexCell?, bestRank = nil, math.huge
	for _, cell in data.Cells do
		if cell.Kind == "Island" and cell.IslandType ~= "Final" and not cell.ChainId then
			local rank = cell.Layer + (if cell.IslandType == islandType then 0 else data.LayerCount)
			if rank < bestRank then
				best, bestRank = cell, rank
			end
		end
	end
	if not best then
		return nil
	end
	local old = landmasses:FindFirstChild(`Island_{best.Q}_{best.R}`)
	if old then
		old:Destroy()
	end
	best.PrefabId, best.IslandType = prefabId, islandType
	local model = buildIsland(best, data.HexRadius)
	islandsChangedEvent:Fire()
	return model
end

function WorldService:Init()
	Workspace:SetAttribute("WaveIntensity", Config.Waves.DefaultIntensity)
	Workspace:SetAttribute("HexRadius", WorldConfig.Map.HexRadius)

	local world = Instance.new("Folder")
	world.Name = "World"
	landmasses = Instance.new("Folder")
	landmasses.Name = "Landmasses"
	landmasses.Parent = world

	local fortress = landmass("Fortress", CFrame.identity, WorldConfig.Fortress.Size, Config.FortressLayout.Tones.Beach)
	fortress:SetAttribute("Q", 0)
	fortress:SetAttribute("R", 0)
	fortress:SetAttribute("Layer", 1)
	fortress:SetAttribute("Kind", "Fortress")
	addBeacon(fortress, 1, false, WorldConfig.Fortress.BeaconOffset, BeaconConfig.FortressTint)
	FortressLayout.build(fortress)
	local footConfig = WorldConfig.Seabed.Foot
	local footSize = Vector3.new(footConfig.FortressWidth, 0, footConfig.FortressWidth)
	Seabed.addFoot(fortress, CFrame.identity, footSize)
	fortress.Parent = landmasses
	world.Parent = Workspace

	local spawn = Workspace:FindFirstChildOfClass("SpawnLocation")
	if spawn then
		local ground = fortress.PrimaryPart :: BasePart
		local lift = Vector3.new(0, (ground.Size.Y + spawn.Size.Y) / 2, 0)
		spawn.Anchored = true
		spawn.CFrame = ground.CFrame
			* CFrame.new(WorldConfig.Fortress.SpawnOffset + lift)
			* CFrame.Angles(0, math.pi, 0)
	end

	GameSessionService.SessionReady:Connect(function(session)
		buildMap(session.Mode)
	end)
end

function WorldService:Start()
	SwimSimulation.initialize()
	-- Dasar laut dibangun sekali seluas peta mode terbesar (sesi baru terikat saat pemain pertama masuk;
	-- laut di luar peta mode kecil tertutup Boundary Fog).
	local maxLayers = 1
	for _, mode in Config.Modes.Modes do
		maxLayers = math.max(maxLayers, mode.LayerCount)
	end
	-- Tanpa Terrain Water: permukaannya pernah menembus lembah ombak dan membengkokkan siluet dasar laut.
	-- Renang & menyelam sepenuhnya dari GameShared/SwimSimulation.
	Workspace.Terrain:Clear()
	Seabed.build(oceanHalf(maxLayers), Workspace:FindFirstChild("World") :: Folder)
	local mode = GameSessionService:GetMode()
	if mode then
		buildMap(mode)
	end
end

function WorldService:GetMapData(): MapGenerator.MapData?
	return mapData
end

-- Semua Model pulau (tanpa Fortress). Kosong sebelum MapReady.
function WorldService:GetIslands(): { Model }
	local islands: { Model } = {}
	for _, child in landmasses:GetChildren() do
		if child:IsA("Model") and child:GetAttribute("Kind") == "Island" then
			table.insert(islands, child)
		end
	end
	return islands
end

function WorldService:GetFortress(): Model
	return landmasses:FindFirstChild("Fortress") :: Model
end

-- Pusat permukaan tanah Fort; acuan semua Offset Fortress di Config.
function WorldService:GetFortressTop(): CFrame
	local ground = WorldService:GetFortress().PrimaryPart :: BasePart
	return ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
end

-- Titik spawn kapal di dermaga Fort (menghadap keluar dari Fort).
function WorldService:GetDockCFrame(): CFrame
	local offset = WorldConfig.Fortress.DockOffset
	local position = Vector3.new(offset.X, WorldConfig.SeaLevel + Config.Ships.Physics.FloatOffset, offset.Z)
	return CFrame.new(position) -- haluan -Z
end

return WorldService
