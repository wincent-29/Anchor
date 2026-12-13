--!strict
-- IslandContentService: mengisi setiap pulau saat peta siap (vault Design/Map_and_Exploration bagian 4.1).
-- 1. Titik spawn tiap prefab sudah ditentukan lebih dulu (IslandLayoutsConfig).
-- 2. Jumlah container, tool, X, dan musuh darat diundi berbobot (IslandPlanner, angka di IslandContentConfig).
-- 3. Isinya dibagi acak ke titik. Treasure Map memakai titik yang sama dengan tool; titik sisa = zonk.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local ContainerService = require(script.Parent.ContainerService)
local EnemyService = require(script.Parent.EnemyService)
local GameSessionService = require(script.Parent.GameSessionService)
local ToolPickupService = require(script.Parent.ToolPickupService)
local TreasureService = require(script.Parent.TreasureService)
local WorldService = require(script.Parent.WorldService)

local ContentConfig = Config.IslandContent

local IslandContentService = {}

local random = Random.new()
local populated = false

-- Potong jumlah sesuai titik yang tersedia.
local function fit(island: Model, kind: string, wanted: number, available: number): number
	if wanted > available then
		local prefabId = island:GetAttribute("PrefabId")
		warn(`[IslandContent] {prefabId}: butuh {wanted} titik {kind}, hanya ada {available}. Kelebihannya dibuang.`)
	end
	return math.min(wanted, available)
end

local function fill(island: Model, plan: IslandPlanner.Plan): IslandPlanner.Plan
	local content = ContentConfig.Types[island:GetAttribute("IslandType") :: string]

	local containerSpots = IslandSpots.shuffled(island, "Container")
	local containers = fit(island, "Container", plan.Containers, #containerSpots)
	for index = 1, containers do
		local kind = IslandPlanner.pick(random, ContentConfig.ContainerKinds)
		ContainerService:Spawn(kind, containerSpots[index], content.LootMultiplier)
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
	local tools = fit(island, "Tool", plan.Tools, #toolSpots)
	for index = 1, tools do
		ToolPickupService:Spawn(IslandPlanner.pick(random, content.ToolLoot), toolSpots[index])
	end
	local enemySpots = IslandSpots.shuffled(island, "Enemy")
	local enemies = fit(island, "Enemy", plan.Enemies, #enemySpots)
	for index = 1, enemies do
		EnemyService:Spawn(IslandPlanner.pick(random, content.EnemyKinds), enemySpots[index], island)
	end
	return { Containers = containers, Tools = tools, Marks = marks, Enemies = enemies }
end

-- Bagi isi seluruh pulau dari awal. Dipanggil ulang oleh panel developer untuk mencoba angka & titik baru.
function IslandContentService:Populate()
	populated = true
	ContainerService:Clear()
	ToolPickupService:Clear()
	TreasureService:Clear()
	EnemyService:Clear()

	local islands = WorldService:GetIslands()
	random:Shuffle(islands) -- penyeimbang antar pulau tidak selalu menguntungkan pulau yang sama
	local planner = IslandPlanner.new(random, GameSessionService:GetMode())
	local total: IslandPlanner.Plan = { Containers = 0, Tools = 0, Marks = 0, Enemies = 0 }
	for _, island in islands do
		local layer = island:GetAttribute("Layer") :: number
		local result = fill(island, planner.next(island:GetAttribute("IslandType") :: string, layer))
		for key, amount in result :: any do
			(total :: any)[key] += amount
		end
		print(
			`[IslandContent] L{layer} {island:GetAttribute("PrefabId")}: {result.Containers} container, `
				.. `{result.Tools} tool, {result.Marks} X, {result.Enemies} musuh`
		)
	end
	print(
		`[IslandContent] Total: {total.Containers} container, {total.Tools} tool, {total.Marks} X, {total.Enemies} musuh`
	)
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
	if WorldService:GetMapData() then
		populateOnce()
	end
end

return IslandContentService
