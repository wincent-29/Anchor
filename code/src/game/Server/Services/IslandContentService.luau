--!strict
-- IslandContentService: mengisi setiap pulau saat peta siap (vault Design/Map_and_Exploration bagian 4.1).
-- 1. Titik spawn tiap prefab sudah ditentukan lebih dulu (IslandLayoutsConfig).
-- 2. Jumlah container, tool, X, dan musuh darat diundi berbobot (IslandPlanner, angka di IslandContentConfig).
--    Tool bertambah menurut ukuran kru (CrewScaling); jenis & tier-nya baru diundi saat pulau dikunjungi (ToolDropService).
-- 3. Isinya dibagi acak ke titik. Treasure Map memakai titik yang sama dengan tool; titik sisa = zonk.
-- Pulau ber-quest (Config.IslandQuests): musuhnya diurus IslandQuestService, dan quest-nya diulang tiap Populate.
-- 4. Musuh hanya dicatat dulu; modelnya baru dibuat saat layernya terbuka (Attribute Workspace UnlockedLayer).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local ContainerService = require(script.Parent.ContainerService)
local EnemyService = require(script.Parent.EnemyService)
local GameSessionService = require(script.Parent.GameSessionService)
local IslandQuestService = require(script.Parent.IslandQuestService)
local ToolDropService = require(script.Parent.ToolDropService)
local ToolPickupService = require(script.Parent.ToolPickupService)
local TreasureService = require(script.Parent.TreasureService)
local WorldService = require(script.Parent.WorldService)

local ContentConfig = Config.IslandContent

local IslandContentService = {}

local CELL_REACH = 0.86 -- jari-jari dalam petak hex dibanding HexRadius

local random = Random.new()
local populated = false

type Guard = { Island: Model, Layer: number, EnemyId: string, Spot: CFrame, Spawned: boolean }
local guards: { Guard } = {}
local releasing = false

local unlockedLayer = WorldProgress.unlockedLayer

local function nextGuard(): Guard?
	for _, guard in guards do
		if not guard.Spawned and guard.Layer <= unlockedLayer() then
			return guard
		end
	end
	return nil
end

-- Buat musuh semua layer terbuka yang belum muncul, dicicil. Aman dipanggil berkali-kali.
local function releaseGuards()
	if releasing then
		return
	end
	releasing = true
	local guard = nextGuard()
	while guard do
		guard.Spawned = true
		EnemyService:Spawn(guard.EnemyId, guard.Spot, guard.Island)
		task.wait(Config.Enemies.LayerRelease.Interval)
		guard = nextGuard()
	end
	releasing = false
end

local function onLayerChanged()
	-- Progres dimundurkan lewat panel developer: musuh layer yang terkunci lagi ditarik.
	local unlocked = unlockedLayer()
	EnemyService:ClearAbove(unlocked)
	for _, guard in guards do
		if guard.Layer > unlocked then
			guard.Spawned = false
		end
	end
	releaseGuards()
end

-- Potong jumlah sesuai titik yang tersedia.
local function fit(island: Model, kind: string, wanted: number, available: number): number
	if wanted > available then
		local prefabId = island:GetAttribute("PrefabId")
		warn(`[IslandContent] {prefabId}: butuh {wanted} titik {kind}, hanya ada {available}. Kelebihannya dibuang.`)
	end
	return math.min(wanted, available)
end

-- Tempat untuk `count` tool. Titik yang sudah terpakai diisi lagi dengan tool berjajar di sampingnya.
local function toolPlaces(spots: { CFrame }, count: number): { CFrame }
	local places: { CFrame } = {}
	for index = 0, count - 1 do
		local row = index // #spots
		places[index + 1] = spots[index % #spots + 1] * CFrame.new(row * Config.Tools.Drop.Spacing, 0, 0)
	end
	return places
end

local function fill(island: Model, plan: IslandPlanner.Plan): IslandPlanner.Plan
	local content = ContentConfig.Types[island:GetAttribute("IslandType") :: string]

	local containerSpots = IslandSpots.shuffled(island, "Container")
	local containers = fit(island, "Container", plan.Containers, #containerSpots)
	for index = 1, containers do
		local spot = containerSpots[index]
		local kind = IslandPlanner.pick(random, IslandSpots.containerKinds(island, spot))
		ContainerService:Spawn(kind, spot, content.LootMultiplier)
	end

	-- Satu titik tool dipakai Treasure Map, sisanya untuk tool.
	local toolSpots = IslandSpots.shuffled(island, "Tool")
	local markSpots = IslandSpots.shuffled(island, "Mark")
	local marks = fit(island, "Mark", plan.Marks, #markSpots)
	local mapSpot = table.remove(toolSpots)
	if mapSpot and marks > 0 then
		TreasureService:HideMap(island, mapSpot, table.move(markSpots, 1, marks, 1, {}))
	else
		warn(`[IslandContent] {island:GetAttribute("PrefabId")}: tidak ada titik Tool / Mark, jadi tanpa Treasure Map`)
	end
	local tools = fit(island, "Tool", plan.Tools, IslandPlanner.toolRoom(#toolSpots))
	ToolDropService:Plan(island, toolPlaces(toolSpots, tools))
	local layer = island:GetAttribute("Layer") :: number
	local prefabId = island:GetAttribute("PrefabId") :: string
	local override = IslandPlanner.override(prefabId)
	local enemySpots = if override.EnemyOrder
		then IslandSpots.list(island, "Enemy")
		else IslandSpots.shuffled(island, "Enemy")
	local enemies = if IslandQuestService:HasQuest(prefabId) then 0 else fit(island, "Enemy", plan.Enemies, #enemySpots)
	for index = 1, enemies do
		table.insert(guards, {
			Island = island,
			Layer = layer,
			EnemyId = IslandPlanner.enemyAt(random, prefabId, override.EnemyKinds or content.EnemyKinds, index),
			Spot = enemySpots[index],
			Spawned = false,
		})
	end
	return { Containers = containers, Tools = tools, Marks = marks, Enemies = enemies }
end

-- Bagi isi seluruh pulau dari awal. Dipanggil ulang oleh panel developer untuk mencoba angka & titik baru.
function IslandContentService:Populate()
	populated = true
	ContainerService:Clear()
	ToolDropService:Clear()
	ToolPickupService:Clear()
	TreasureService:Clear()
	EnemyService:Clear()
	table.clear(guards)

	local islands = WorldService:GetIslands()
	random:Shuffle(islands) -- penyeimbang antar pulau tidak selalu menguntungkan pulau yang sama
	local planner = IslandPlanner.new(random, GameSessionService:GetMode(), GameSessionService:GetCrewSize())
	local total: IslandPlanner.Plan = { Containers = 0, Tools = 0, Marks = 0, Enemies = 0 }
	for _, island in islands do
		local layer = island:GetAttribute("Layer") :: number
		local islandType = island:GetAttribute("IslandType") :: string
		local prefabId = island:GetAttribute("PrefabId") :: string
		local result = fill(island, planner.next(islandType, layer, prefabId))
		for key, amount in result :: any do
			(total :: any)[key] += amount
		end
		print(
			`[IslandContent] L{layer} {island:GetAttribute("PrefabId")}: {result.Containers} container, `
				.. `{result.Tools} tool, {result.Marks} X, {result.Enemies} musuh`
		)
	end
	print(
		`[IslandContent] Kru {GameSessionService:GetCrewSize()}, total: {total.Containers} container, {total.Tools} tool, {total.Marks} X, {total.Enemies} musuh`
	)
	IslandQuestService:Restart(islands)
	task.spawn(releaseGuards)
end

-- Alat DEV: isi satu pulau yang baru menggantikan pulau lain; isi & quest pulau lainnya tidak disentuh.
function IslandContentService:Refill(island: Model)
	local center = island:GetPivot().Position
	local reach = (Workspace:GetAttribute("HexRadius") :: number) * CELL_REACH
	local function inside(position: Vector3): boolean
		return ((position - center) * Vector3.new(1, 0, 1)).Magnitude <= reach
	end
	IslandQuestService:Prune()
	ContainerService:Clear(inside)
	ToolPickupService:Clear(inside)
	TreasureService:Clear(inside)
	ToolDropService:Prune()
	for index = #guards, 1, -1 do
		if not guards[index].Island.Parent then
			table.remove(guards, index)
		end
	end
	EnemyService:ClearAbove(unlockedLayer())
	local planner = IslandPlanner.new(random, GameSessionService:GetMode(), GameSessionService:GetCrewSize())
	fill(
		island,
		planner.next(
			island:GetAttribute("IslandType") :: string,
			island:GetAttribute("Layer") :: number,
			island:GetAttribute("PrefabId") :: string
		)
	)
	task.spawn(releaseGuards)
end

local function populateOnce()
	if not populated then
		IslandContentService:Populate()
	end
end

function IslandContentService:Init()
	WorldService.MapReady:Connect(populateOnce)
end

function IslandContentService:Start()
	Workspace:GetAttributeChangedSignal("UnlockedLayer"):Connect(onLayerChanged)
	if WorldService:GetMapData() then
		populateOnce()
	end
end

return IslandContentService
