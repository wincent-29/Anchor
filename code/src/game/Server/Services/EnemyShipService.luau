--!strict
-- EnemyShipService: kapal musuh di laut (kelas per layer: ShipSpawn.ClassWeights). Satu loop Heartbeat untuk semua kapal; keputusan & gerak ada
-- di Enemies/ShipBrain. Muncul di sel laut kosong begitu layernya terbuka (layer >= MinLayer; peluang & batas per
-- layer di Config.Enemies.ShipSpawn) dan tidak pernah masuk layer terkunci. API: SpawnNear(position, shipId?): boolean (alat uji, aktif di layer mana pun), Clear().
-- Kapal Aggressive Wave: IsOpenSea, SpawnRaider, CountChasing, Remove (dipakai AggressiveWaveService).
-- Kontrak: Model di Workspace.World.Enemies, Tag "EnemyShip", PrimaryPart "Hull", Attribute EnemyId/DisplayName/
-- Health/MaxHealth. Terdaftar di CombatService (Team "Enemy", DamageStat "ShipDamage"). Mati -> Gold, tenggelam
-- ±SinkSeconds, puing "Wreckage", lalu muncul lagi di titik asal bila kapal pemain jauh.
-- Peluru lewat CannonballService:Fire({ Origin, Velocity, Damage, Team = "Enemy" }).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local ShipPhysics = require(script.Parent.Parent.World.ShipPhysics)
local ShipPlanner = require(script.Parent.Parent.World.ShipPlanner)
local CannonballService = require(script.Parent.CannonballService)
local CombatService = require(script.Parent.CombatService)
local ContainerService = require(script.Parent.ContainerService)
local EnemyRewardService = require(script.Parent.EnemyRewardService)
local GameSessionService = require(script.Parent.GameSessionService)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local EnemiesConfig = Config.Enemies
local ShipSpawn = EnemiesConfig.ShipSpawn
local TestSpawn = ShipSpawn.TestSpawn
local WorldConfig = Config.World
local HexRadius = WorldConfig.Map.HexRadius

type Pending = { At: number, Home: Vector3, ShipId: string }

local EnemyShipService = {}

local random = Random.new()
local ships: { [Model]: ShipBrain.Ship } = {}
local sinking: { [Model]: boolean } = {}
local pending: { Pending } = {}
local rects: { ShipBrain.Rect }? = nil
local generation = 0
local populated: { [number]: boolean } = {} -- layer yang kapalnya sudah dibagi
local populateBatch = 0 -- naik tiap kali kapal Roaming dibagi ulang
local serial = 0
local respawnClock = 0

local flat = Flat.vector

local function getRects(): { ShipBrain.Rect }
	if rects then
		return rects
	end
	local list: { ShipBrain.Rect } = {}
	local fortress = WorldService:GetFortress()
	local models: { Model } = WorldService:GetIslands()
	table.insert(models, fortress)
	for _, model in models do
		local rect = ShipBrain.rectOf(model)
		if rect then
			table.insert(list, rect)
		end
	end
	if WorldService:GetMapData() then
		rects = list -- peta statis: simpan setelah pulau selesai dibangun
	end
	return list
end

-- Layer terluar yang boleh dilayari: yang sudah terbuka.
local function maxLayer(): number
	return WorldProgress.unlockedLayer()
end

local function playerHull(): BasePart?
	local model = ShipService:GetSessionShip()
	local hull = model and model.PrimaryPart
	return if hull and hull.Parent then hull else nil
end

local function seaPointFree(point: Vector3, minLayer: number, shipId: string?): boolean
	local layer = HexGrid.layerAt(point.X, point.Z, HexRadius)
	if layer < minLayer or layer > maxLayer() then
		return false
	end
	local definition = shipId and EnemiesConfig.Ships[shipId]
	local extra = definition and definition.ExtraClearance or 0
	return not ShipBrain.onLand(getRects(), point, ShipSpawn.LandClearance + extra)
end

-- Kelas kapal untuk satu layer, diundi menurut bobot.
local function pickClass(layer: number): string
	local weights = ShipSpawn.ClassWeights[layer]
	if not weights then
		return ShipSpawn.ShipId
	end
	local total = 0
	for _, weight in weights do
		total += weight
	end
	local roll = random:NextNumber() * total
	for shipId, weight in weights do
		roll -= weight
		if roll <= 0 then
			return shipId
		end
	end
	return ShipSpawn.ShipId
end

local function fire(origin: Vector3, velocity: Vector3, damage: number)
	CannonballService:Fire({ Origin = origin, Velocity = velocity, Damage = damage, Team = "Enemy" })
end

local function sink(ship: ShipBrain.Ship, gen: number)
	local hull = ship.Hull
	local model = ship.Model
	sinking[model] = true
	for _, constraint in { ship.Constraints.Velocity, ship.Constraints.Orientation, ship.Constraints.Float } do
		constraint:Destroy()
	end
	hull.Anchored = true
	hull.AssemblyLinearVelocity = Vector3.zero
	model:RemoveTag(EnemyFactory.ShipTag)
	local position = hull.Position
	local tilt = math.rad(ShipSpawn.SinkTiltDegrees) * (if random:NextInteger(0, 1) == 0 then 1 else -1)
	local depth = ship.Definition.SinkDepth or ShipSpawn.SinkDepth
	local goal = CFrame.new(position - Vector3.new(0, depth, 0)) * hull.CFrame.Rotation * CFrame.Angles(0, 0, tilt)
	local tween = TweenService:Create(
		hull,
		TweenInfo.new(
			ship.Definition.SinkSeconds or ShipSpawn.SinkSeconds,
			Enum.EasingStyle.Sine,
			Enum.EasingDirection.In
		),
		{
			CFrame = goal,
		}
	)
	tween.Completed:Once(function()
		sinking[model] = nil
		model:Destroy()
		if gen == generation then
			if ShipSpawn.WreckageLinger > 0 then
				task.wait(ShipSpawn.WreckageLinger)
			end
			ContainerService:Spawn("Wreckage", CFrame.new(position.X, WorldConfig.SeaLevel, position.Z), 1, true)
		end
	end)
	tween:Play()
end

local function die(ship: ShipBrain.Ship, attacker: Player?, byCrewAi: boolean?)
	if ship.Dead then
		return
	end
	ship.Dead = true
	CombatService:Unregister(ship.Model)
	ships[ship.Model] = nil
	ship.Model:SetAttribute("Health", 0)
	EnemyRewardService:Defeated(ship.Definition.DisplayName, ship.Definition.Gold, attacker, byCrewAi)
	if not ship.Test and not ship.Wave then
		table.insert(pending, { At = os.clock() + ShipSpawn.RespawnSeconds, Home = ship.Home, ShipId = ship.Id })
	end
	sink(ship, generation)
end

type SpawnOptions = { Test: boolean?, Wave: boolean?, ShipId: string?, MaxHealth: number? }

local function spawnShip(position: Vector3, yaw: number, options: SpawnOptions): ShipBrain.Ship
	local shipId = options.ShipId or ShipSpawn.ShipId
	local definition = EnemiesConfig.Ships[shipId]
	local layer = HexGrid.layerAt(position.X, position.Z, HexRadius)
	local crewMultiplier = CrewScaling.enemyHealth(GameSessionService:GetCrewSize(), Config.CrewScaling)
	local layerHealth: { [number]: number }? = if definition.Level then {} else nil -- kelas sudah membawa HP-nya sendiri
	local maxHealth = options.MaxHealth
		or EnemyFactory.scaledHealth(definition.Health, layer, crewMultiplier, layerHealth)
	local cframe = CFrame.new(position.X, WorldConfig.SeaLevel + Config.Ships.Physics.FloatOffset, position.Z)
		* CFrame.Angles(0, yaw, 0)
	local model, hull = EnemyFactory.ship(shipId, definition, cframe, maxHealth, layer)
	local constraints = ShipPhysics.attach(hull, cframe)

	serial += 1
	local ship: ShipBrain.Ship = {
		Id = shipId,
		Definition = definition,
		Model = model,
		Hull = hull,
		Constraints = constraints,
		MaxHealth = maxHealth,
		Health = maxHealth,
		Dead = false,
		Test = options.Test == true,
		Wave = options.Wave == true,
		TargetFortress = false,
		Retreating = false,
		Home = Vector3.new(position.X, 0, position.Z),
		Yaw = yaw,
		Speed = 0,
		TargetYaw = yaw,
		TargetSpeed = 0,
		Chasing = false,
		Orbit = 1,
		Lane = 1,
		Serial = serial,
		Waypoint = nil,
		WaypointTime = 0,
		NextThink = 0,
		ReloadAt = 0,
		Muzzles = ShipBrain.muzzlesOf(hull),
		Shot = 0,
		Asleep = true,
	}
	ships[model] = ship

	CombatService:Register(model, {
		Team = "Enemy",
		Kind = "Ship",
		DamageStat = "ShipDamage",
		Damage = function(amount, hit)
			if ship.Dead then
				return false, 0
			end
			local dealt = math.min(amount, ship.Health)
			ship.Health -= dealt
			model:SetAttribute("Health", ship.Health)
			if ship.Health <= 0 then
				die(ship, hit.Attacker, hit.ByCrewAi)
				return true, dealt
			end
			return false, dealt
		end,
	})

	model.Parent = EnemyFactory.folder()
	pcall(function()
		hull:SetNetworkOwner(nil)
	end)
	return ship
end

-- Titik muncul di sekitar pusat sel (bebas daratan & layer valid). nil bila tidak ketemu.
local function pointInCell(cell: any, layer: number, shipId: string): Vector3?
	local center = HexGrid.toWorld(cell.Q, cell.R, HexRadius)
	local radius = HexGrid.innerRadius(HexRadius) * ShipSpawn.PlacementCellRatio
	for _ = 1, ShipSpawn.PlacementTries do
		local angle = random:NextNumber(0, 2 * math.pi)
		local point = center
			+ Vector3.new(math.cos(angle), 0, math.sin(angle)) * radius * math.sqrt(random:NextNumber())
		if seaPointFree(point, layer, shipId) then
			return point
		end
	end
	return nil
end

local function populate(layer: number)
	local data = WorldService:GetMapData()
	if not data then
		return
	end
	populated[layer] = true
	local batch = populateBatch
	local cells: { any } = {}
	for _, cell in data.Cells do
		if cell.Kind == "Empty" and cell.Layer == layer then
			table.insert(cells, cell)
		end
	end
	local spawnRules = CrewScaling.shipSpawn(random, ShipSpawn, GameSessionService:GetCrewSize(), Config.CrewScaling)
	local count = ShipPlanner.populate(random, cells, layer, spawnRules, function(cell)
		-- Layer terkunci lagi atau dibagi ulang selagi kapal dicicil (panel developer): sisanya batal.
		local shipId = pickClass(layer)
		local point = if populated[layer] and batch == populateBatch then pointInCell(cell, layer, shipId) else nil
		if not point then
			return false
		end
		spawnShip(point, random:NextNumber(0, 2 * math.pi), { ShipId = shipId })
		task.wait(EnemiesConfig.LayerRelease.Interval)
		return true
	end)
	print(`[EnemyShip] Layer {layer}: {count} kapal musuh dimunculkan`)
end

local function layerOf(point: Vector3): number
	return HexGrid.layerAt(point.X, point.Z, HexRadius)
end

-- Samakan kapal musuh dengan layer yang terbuka. Progres bisa mundur lewat panel developer.
local function syncLayers()
	local unlocked = maxLayer()
	for model, ship in ships do
		if layerOf(ship.Home) > unlocked then
			ships[model] = nil
			CombatService:Unregister(model)
			model:Destroy()
		end
	end
	for index = #pending, 1, -1 do
		if layerOf(pending[index].Home) > unlocked then
			table.remove(pending, index)
		end
	end
	for layer in populated do
		if layer > unlocked then
			populated[layer] = nil
		end
	end
	for layer = ShipSpawn.MinLayer, unlocked do
		if not populated[layer] then
			task.spawn(populate, layer)
		end
	end
end

-- Tidak menindih kapal musuh lain.
local function roomyAt(point: Vector3, shipId: string?): boolean
	local definition = shipId and EnemiesConfig.Ships[shipId]
	local reach = ShipSpawn.AvoidShipRadius + (definition and definition.ExtraClearance or 0)
	for _, ship in ships do
		local distance = flat(ship.Hull.Position - point).Magnitude
		if distance < reach + (ship.Definition.ExtraClearance or 0) then
			return false
		end
	end
	return true
end

-- Alat uji: kapal musuh di laut kosong ±100-140 stud dari `position`. false bila tidak ada tempat.
function EnemyShipService:SpawnNear(position: Vector3, shipId: string?): boolean
	local start = random:NextNumber(0, 2 * math.pi)
	local count = TestSpawn.Tries
	for index = 0, count - 1 do
		local angle = start + 2 * math.pi * index / count
		local distance = random:NextNumber(TestSpawn.MinDistance, TestSpawn.MaxDistance)
			+ (if shipId then EnemiesConfig.Ships[shipId].ExtraClearance or 0 else 0)
		local offset = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local point = Vector3.new(position.X, 0, position.Z) + offset * distance
		if seaPointFree(point, 1, shipId) and roomyAt(point, shipId) then
			spawnShip(point, math.atan2(offset.X, offset.Z), { Test = true, ShipId = shipId }) -- haluan menghadap pemain
			return true
		end
	end
	return false
end

-- ===== Kapal Aggressive Wave =====

-- Laut terbuka di layer mana pun yang sudah terbuka, termasuk Layer 1.
function EnemyShipService:IsOpenSea(point: Vector3): boolean
	return seaPointFree(point, 1)
end

-- Kapal wave menghadap `lookAt`. Tidak pernah muncul lagi setelah mati.
function EnemyShipService:SpawnRaider(
	shipId: string,
	position: Vector3,
	lookAt: Vector3,
	maxHealth: number
): ShipBrain.Ship
	local away = position - lookAt
	return spawnShip(position, math.atan2(away.X, away.Z), { Wave = true, ShipId = shipId, MaxHealth = maxHealth })
end

-- Kapal Roaming yang sedang mengejar kru.
function EnemyShipService:CountChasing(): number
	local count = 0
	for _, ship in ships do
		if ship.Chasing and not ship.Wave then
			count += 1
		end
	end
	return count
end

-- Hapus tanpa hadiah dan tanpa puing.
function EnemyShipService:Remove(ship: ShipBrain.Ship)
	ship.Dead = true
	ships[ship.Model] = nil
	CombatService:Unregister(ship.Model)
	ship.Model:Destroy()
end

-- Alat uji (DevService): bagi ulang kapal Roaming semua layer terbuka. Kapal wave tidak disentuh.
function EnemyShipService:Repopulate()
	populateBatch += 1
	for _, ship in table.clone(ships) do
		if not ship.Wave then
			EnemyShipService:Remove(ship)
		end
	end
	table.clear(pending)
	table.clear(populated)
	syncLayers()
end

-- Hull kapal musuh yang sedang menyerang: kapal wave, yang mengejar, atau yang sudah rusak. Kapal lain dibiarkan
-- kru AI supaya mereka tidak memulai pertarungan sendiri.
function EnemyShipService:GetHostile(): { BasePart }
	local list: { BasePart } = {}
	for _, ship in ships do
		if not ship.Retreating and (ship.Wave or ship.Chasing or ship.Health < ship.MaxHealth) then
			table.insert(list, ship.Hull)
		end
	end
	return list
end

function EnemyShipService:Clear()
	generation += 1
	for model in ships do
		CombatService:Unregister(model)
		model:Destroy()
	end
	for model in sinking do
		model:Destroy()
	end
	table.clear(ships)
	table.clear(sinking)
	table.clear(pending)
end

local function processRespawns(hull: BasePart?, now: number)
	for index = #pending, 1, -1 do
		local entry = pending[index]
		if now >= entry.At then
			local far = hull == nil or flat(hull.Position - entry.Home).Magnitude >= ShipSpawn.RespawnClearDistance
			if far then
				table.remove(pending, index)
				spawnShip(entry.Home, random:NextNumber(0, 2 * math.pi), { ShipId = entry.ShipId })
			end
		end
	end
end

local function stepShip(ship: ShipBrain.Ship, context: ShipBrain.Context, frozen: boolean, now: number, dt: number)
	if now >= ship.NextThink then
		ship.NextThink = now + ShipSpawn.ThinkInterval
		local hull = context.PlayerHull
		local far = hull == nil or flat(hull.Position - ship.Hull.Position).Magnitude > ShipSpawn.ActiveDistance
		if frozen or (far and not ship.Wave) then
			ShipBrain.sleep(ship)
		else
			ShipBrain.think(ship, context, now)
		end
	end
	ShipBrain.move(ship, dt)
end

local function step(dt: number)
	local now = os.clock()
	local hull = playerHull()
	local frozen = Workspace:GetAttribute("DevEnemiesFrozen") == true

	local list: { ShipBrain.Ship } = {}
	for model, ship in ships do
		if model.Parent and ship.Hull.Parent then
			table.insert(list, ship)
		else
			ships[model] = nil
			CombatService:Unregister(model)
		end
	end

	local context: ShipBrain.Context = {
		Rects = getRects(),
		MaxLayer = maxLayer(),
		PlayerHull = hull,
		PlayerLayer = if hull then HexGrid.layerAt(hull.Position.X, hull.Position.Z, HexRadius) else 0,
		Fortress = WorldService:GetFortress().PrimaryPart,
		Ships = list,
		Fire = fire,
	}
	for _, ship in list do
		Safe.call("EnemyShip", stepShip, ship, context, frozen, now, dt)
	end

	respawnClock += dt
	if respawnClock >= 1 then
		respawnClock = 0
		Safe.call("EnemyShip", processRespawns, hull, now)
	end
end

function EnemyShipService:Init()
	WorldService.MapReady:Connect(syncLayers)
end

function EnemyShipService:Start()
	RunService.Heartbeat:Connect(step)
	Workspace:GetAttributeChangedSignal("UnlockedLayer"):Connect(syncLayers)
	if WorldService:GetMapData() then
		syncLayers()
	end
end

return EnemyShipService
