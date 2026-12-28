--!strict
-- FleetService: armada kru. Kapal utama (kapal sesi) + kapal sekutu yang dikemudikan awaknya sendiri.
-- * Escort (bawaan): sekutu mengawal di samping belakang kapal utama dan hanya membalas musuh yang menyerang di dekatnya.
-- * Hunt (perintah Combat): semua kapal, termasuk kapal utama, dibagi ke musuh yang berbeda (Fleet/TargetPicker).
-- Kapal utama tidak digerakkan di sini: ShipOrderService membaca SteerFlagship(). Rancangan: Distress_Signal 3.4.
-- Sekutu yang tenggelam tidak kembali sampai ditambahkan lagi (Add). Kontrak model: Fleet/AllyFactory.
-- Jumlah kapal: Attribute "Ships" di ReplicatedStorage.ShipOrders (dibuat ShipOrderService) lewat sinyal Changed.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local ShipTargets = require(script.Parent.Parent.Enemies.ShipTargets)
local AllyFactory = require(script.Parent.Parent.Fleet.AllyFactory)
local TargetPicker = require(script.Parent.Parent.Fleet.TargetPicker)
local ShipHullDamage = require(script.Parent.Parent.World.ShipHullDamage)
local ShipPhysics = require(script.Parent.Parent.World.ShipPhysics)
local ShipSink = require(script.Parent.Parent.World.ShipSink)
local CannonballService = require(script.Parent.CannonballService)
local CombatService = require(script.Parent.CombatService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local ShipService = require(script.Parent.ShipService)

local OrdersConfig = Config.ShipOrders
local CombatConfig = OrdersConfig.Combat
local FleetConfig = OrdersConfig.Fleet
local LandClearance = Config.Enemies.ShipSpawn.LandClearance
local FLOAT_Y = Config.World.SeaLevel + Config.Ships.Physics.FloatOffset

type Ally = { CaptainId: string, Ship: ShipBrain.Ship, Slot: number, HurtAt: number, FightAt: number, Fleeing: boolean }

export type Status = {
	CaptainId: string,
	DisplayName: string,
	Health: number,
	MaxHealth: number,
	Near: boolean, -- cukup dekat dari dermaga
	Busy: boolean, -- baru saja bertarung
}

local FleetService = {}

local changedEvent = Instance.new("BindableEvent")
FleetService.Changed = changedEvent.Event -- (jumlah kapal sekutu)

local allies: { Ally } = {}
local flagship: ShipBrain.Ship? = nil
local huntOrigin: Vector3? = nil -- titik perintah Combat diberikan; nil = mengawal
local flagshipFights = false
local clock = 0

local flat = Flat.vector

local function forwardOf(yaw: number): Vector3
	return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
end

-- Kapal sesi dalam bentuk ShipBrain, supaya manuvernya memakai mesin yang sama. Tidak pernah menembak sendiri.
local function readFlagship(): ShipBrain.Ship?
	local model = ShipService:GetSessionShip()
	local hull = model and model.PrimaryPart
	if not model or not hull or not hull.Parent then
		flagship = nil
		return nil
	end
	local ship = flagship
	if not ship or ship.Hull ~= hull then
		local constraints = {
			Velocity = hull:WaitForChild("ShipVelocity"),
			Orientation = hull:WaitForChild("ShipOrientation"),
			Float = hull:WaitForChild("ShipFloat"),
		}
		ship = ShipBrain.new("Flagship", CombatConfig.Flagship, model, hull, constraints :: any, 1, 0)
		ship.Ally = true
		ship.ReloadAt = math.huge
		flagship = ship
	end
	local current = ship :: ShipBrain.Ship
	local _, yaw = hull.CFrame:ToOrientation()
	current.Yaw = yaw
	current.Speed = (hull:GetAttribute("Speed") or 0) :: number
	current.Health, current.MaxHealth = ShipService:GetHealth()
	return current
end

local function fire(origin: Vector3, velocity: Vector3, damage: number)
	CannonballService:Fire({ Origin = origin, Velocity = velocity, Damage = damage, Team = "Crew", ByCrewAi = true })
end

local function contextNow(ships: { ShipBrain.Ship }): ShipBrain.Context
	local opponents: { BasePart } = {}
	for _, enemy in EnemyShipService:GetShips() do
		table.insert(opponents, enemy.Hull)
	end
	return {
		Rects = EnemyShipService:GetRects(),
		MaxLayer = WorldProgress.unlockedLayer(),
		Fortress = nil,
		Ships = ships,
		Opponents = opponents,
		Fire = fire,
	}
end

-- Musuh yang boleh dilawan sekarang.
local function enemiesFor(center: Vector3): { ShipBrain.Ship }
	local list: { ShipBrain.Ship } = {}
	for _, enemy in EnemyShipService:GetShips() do
		local distance = Flat.distance(enemy.Hull.Position, center)
		enemy.Hunted = false -- ditandai ulang oleh TargetPicker
		local allowed: boolean
		if enemy.Retreating then
			allowed = false
		elseif huntOrigin then
			allowed = distance <= CombatConfig.SearchRadius
				and Flat.distance(enemy.Hull.Position, huntOrigin) <= CombatConfig.Leash
		else
			allowed = distance <= FleetConfig.DefendRadius and EnemyShipService:IsHostile(enemy)
		end
		if allowed then
			table.insert(list, enemy)
		end
	end
	return list
end

-- ===== Kapal sekutu =====

local function isOpen(point: Vector3): boolean
	return EnemyShipService:IsOpenSea(point)
end

local function slotPoint(slot: number, leader: ShipBrain.Ship): Vector3
	local frame = CFrame.new(flat(leader.Hull.Position)) * CFrame.Angles(0, leader.Yaw, 0)
	return frame * FleetConfig.EscortSlots[slot]
end

-- Tempat mengawal: slot terdekat yang bebas daratan & belum dipakai, supaya sekutu tidak menyilang di depan kapal utama.
-- Slot sendiri diutamakan. nil = kapal utama di tempat sempit.
local function escortPoint(ally: Ally, leader: ShipBrain.Ship): Vector3?
	local best: Vector3? = nil
	local bestScore = math.huge
	local bestSlot = ally.Slot
	for slot = 1, #FleetConfig.EscortSlots do
		local busy = false
		for _, other in allies do
			busy = busy or (other ~= ally and other.Slot == slot)
		end
		local point = slotPoint(slot, leader)
		local score = Flat.distance(point, ally.Ship.Hull.Position)
			+ slot * FleetConfig.EscortSlotOrder
			- (if slot == ally.Slot then FleetConfig.EscortSlotKeep else 0)
		if not busy and score < bestScore and isOpen(point) then
			best, bestScore, bestSlot = point, score, slot
		end
	end
	ally.Slot = bestSlot
	return best
end

-- Berada di jalur laju (atau kurva belok) kapal utama: arah untuk menyingkir ke samping; nil = tidak menghalangi.
local function yieldLane(ship: ShipBrain.Ship, leader: ShipBrain.Ship): Vector3?
	if leader.Speed < 2 then
		return nil
	end
	local turn = (leader.Hull:GetAttribute("Turn") or 0) :: number
	local predictedYaw = leader.Yaw + turn * 1.1
	local forward = forwardOf(predictedYaw)
	local right = Vector3.new(-forward.Z, 0, forward.X)
	local offset = flat(ship.Hull.Position - leader.Hull.Position)
	local ahead, side = offset:Dot(forward), offset:Dot(right)
	if ahead < -10 or ahead > FleetConfig.LaneLength or math.abs(side) > FleetConfig.EscortSeparation then
		return nil
	end
	return right * (if side < 0 then -1 else 1) + forward * 0.45
end

-- Dorongan menjauh dari kapal kru lain yang terlalu dekat (kapal sekutu tidak bertabrakan, jadi bisa saling menembus).
local function separation(ship: ShipBrain.Ship, ships: { ShipBrain.Ship }): Vector3
	local push = Vector3.zero
	for _, other in ships do
		if other ~= ship then
			local away = flat(ship.Hull.Position - other.Hull.Position)
			local gap = FleetConfig.EscortSeparation - away.Magnitude
			if gap > 0 then
				push += Flat.unit(away, forwardOf(ship.Yaw)) * gap
			end
		end
	end
	return push
end

local function escort(ally: Ally, leader: ShipBrain.Ship, context: ShipBrain.Context)
	local ship = ally.Ship
	local position = flat(ship.Hull.Position)
	local goal = escortPoint(ally, leader)
	if not goal then
		ship.TargetSpeed = 0
		return
	end
	local offset = goal - position
	local distance = offset.Magnitude
	local lane = yieldLane(ship, leader)
	if lane then
		ShipBrain.steer(ship, context, lane * 100, FleetConfig.EscortMaxSpeed)
		return
	end
	local push = separation(ship, context.Ships)
	if push.Magnitude > 0 then
		-- Menyingkir ke samping sambil tetap menuju slotnya.
		local desired = Flat.unit(offset) + push / FleetConfig.EscortSeparation * 3
		ShipBrain.steer(ship, context, desired * 100, math.max(leader.Speed, FleetConfig.Ship.ChaseSpeed / 2))
		return
	end
	if distance <= FleetConfig.EscortReach and leader.Speed < 2 then
		ship.TargetSpeed = 0
		ship.TargetYaw = leader.Yaw
		return
	end
	-- Membidik sedikit di depan slot supaya berlayar sejajar, bukan berputar mengejar titik.
	local ahead = forwardOf(leader.Yaw) * (leader.Speed * 1.5)
	local speed = math.min(leader.Speed + distance * FleetConfig.EscortCatchUp, FleetConfig.EscortMaxSpeed)
	if distance <= FleetConfig.EscortReach then
		speed = leader.Speed
	elseif offset:Dot(forwardOf(leader.Yaw)) < 0 and leader.Speed > 2 and distance < 120 then
		speed = leader.Speed * 0.6 -- kebablasan di depan slot: biarkan kapal utama menyusul
		ahead = forwardOf(leader.Yaw) * 100
	end
	ShipBrain.steer(ship, context, offset + ahead, speed)
end

local function catchUp(ally: Ally, leader: ShipBrain.Ship): boolean
	local ship = ally.Ship
	if Flat.distance(ship.Hull.Position, leader.Hull.Position) <= FleetConfig.TeleportDistance then
		return false
	end
	local enemies = EnemyShipService:GetShips()
	for _, distance in FleetConfig.TeleportBehind do
		local point = flat(leader.Hull.Position) - forwardOf(leader.Yaw) * (distance + ally.Slot * 60)
		local crowded = false
		for _, other in allies do
			crowded = crowded or (other ~= ally and Flat.distance(other.Ship.Hull.Position, point) < LandClearance * 2)
		end
		for _, enemy in enemies do
			crowded = crowded
				or Flat.distance(enemy.Hull.Position, point)
					< LandClearance * 2 + (enemy.Definition.ExtraClearance or 0)
		end
		if isOpen(point) and not crowded then
			ship.Hull.CFrame = CFrame.new(point.X, FLOAT_Y, point.Z) * CFrame.Angles(0, leader.Yaw, 0)
			ship.Yaw, ship.TargetYaw = leader.Yaw, leader.Yaw
			ship.Speed = leader.Speed
			ship.BumpVelocity, ship.SepVelocity = Vector3.zero, Vector3.zero
			ship.Target, ship.Chasing = nil, false
			return true
		end
	end
	return false
end

-- Rusak berat: berhenti bertarung dan hanya mengawal sampai diperbaiki di Fortress (FleetRepairService).
local function checkDamage(ally: Ally)
	local ratio = ally.Ship.Health / ally.Ship.MaxHealth
	ally.Fleeing = ratio < (if ally.Fleeing then FleetConfig.ReturnHealthRatio else FleetConfig.RetreatHealthRatio)
end

local function thinkAlly(ally: Ally, leader: ShipBrain.Ship, context: ShipBrain.Context, now: number)
	local ship = ally.Ship
	if catchUp(ally, leader) then
		return
	end
	local target = ship.Target
	if target and target.Parent then
		ally.FightAt = now
		local desired, speed = ShipBrain.engage(ship, context, target, now)
		ShipBrain.steer(ship, context, desired, speed)
	else
		escort(ally, leader, context)
	end
end

local function think(now: number)
	local leader = readFlagship()
	if not leader then
		return
	end
	local ships = { leader }
	local fighters: { ShipBrain.Ship } = {}
	leader.Dead = false
	if flagshipFights then
		table.insert(fighters, leader)
	else
		leader.Target, leader.Chasing = nil, false
	end
	for _, ally in allies do
		checkDamage(ally)
		table.insert(ships, ally.Ship)
		local near = Flat.distance(ally.Ship.Hull.Position, leader.Hull.Position) <= FleetConfig.FightLeash
		if near and not ally.Fleeing then
			table.insert(fighters, ally.Ship)
		else
			ally.Ship.Target, ally.Ship.Chasing = nil, false
		end
	end
	TargetPicker.assign(fighters, enemiesFor(leader.Hull.Position), leader.Hull)
	if #allies == 0 then
		return
	end
	local context = contextNow(ships)
	for _, ally in allies do
		Safe.call("Fleet", thinkAlly, ally, leader, context, now)
	end
end

local function remove(ally: Ally)
	local index = table.find(allies, ally)
	if index then
		table.remove(allies, index)
	end
	CombatService:Unregister(ally.Ship.Model)
	changedEvent:Fire(#allies)
end

local function sink(ally: Ally)
	local ship = ally.Ship
	ship.Dead = true
	ship.Model:SetAttribute("Health", 0)
	ship.Model:RemoveTag(AllyFactory.Tag)
	remove(ally)
	ShipSink.play(ship, function() end)
	Net.event("GameNotify"):FireAllClients({
		Type = "ShipOrder",
		Event = "AllyLost",
		Name = FleetConfig.Captains[ally.CaptainId].DisplayName,
	})
end

local function freeSlot(): number
	for slot = 1, #FleetConfig.EscortSlots do
		local used = false
		for _, ally in allies do
			used = used or ally.Slot == slot
		end
		if not used then
			return slot
		end
	end
	return 1
end

local function spawnPoint(leader: ShipBrain.Ship): Vector3?
	local center = flat(leader.Hull.Position)
	local enemies = EnemyShipService:GetShips()
	for _, distance in FleetConfig.SpawnDistances do
		for step = 0, 11 do
			local angle = leader.Yaw + math.pi + (if step % 2 == 0 then 1 else -1) * math.ceil(step / 2) * math.pi / 6
			local point = center + forwardOf(angle) * distance
			local crowded = false
			for _, ally in allies do
				crowded = crowded or Flat.distance(ally.Ship.Hull.Position, point) < LandClearance * 2
			end
			for _, enemy in enemies do
				crowded = crowded
					or Flat.distance(enemy.Hull.Position, point)
						< LandClearance * 2 + (enemy.Definition.ExtraClearance or 0)
			end
			if isOpen(point) and not crowded then
				return point
			end
		end
	end
	return nil
end

-- ===== API Publik (server) =====

-- Kapal sekutu bergabung di dekat kapal utama. `captainId` nil = kapten berikutnya yang belum ikut.
function FleetService:Add(captainId: string?): (boolean, string?)
	if #allies >= FleetConfig.MaxShips then
		return false, "FleetFull"
	end
	local chosen = captainId
	for _, id in FleetConfig.CaptainOrder do
		local joined = false
		for _, ally in allies do
			joined = joined or ally.CaptainId == id
		end
		if joined and id == captainId then
			return false, "FleetFull"
		elseif not joined and not chosen then
			chosen = id
		end
	end
	local captain = if chosen then FleetConfig.Captains[chosen] else nil
	local leader = readFlagship()
	if not chosen or not captain then
		return false, "Invalid"
	elseif not leader then
		return false, "NoShip"
	end
	local point = spawnPoint(leader)
	if not point then
		return false, "NoSea"
	end

	local cframe = CFrame.new(point.X, FLOAT_Y, point.Z) * CFrame.Angles(0, leader.Yaw, 0)
	local model, hull = AllyFactory.build(chosen, captain, cframe)
	local constraints = ShipPhysics.attach(hull, cframe)
	local definition = FleetConfig.Ship
	local ship = ShipBrain.new(chosen, definition, model, hull, constraints, definition.Health, leader.Yaw)
	ship.Ally = true
	ship.HullDamage = ShipHullDamage.new(model, hull, definition.Health)
	local ally: Ally = {
		CaptainId = chosen,
		Ship = ship,
		Slot = freeSlot(),
		HurtAt = -math.huge,
		FightAt = -math.huge,
		Fleeing = false,
	}
	CombatService:Register(model, {
		Team = "Crew",
		Damage = function(amount, hit)
			if ship.Dead then
				return false, 0
			end
			local dealt = math.min(amount, ship.Health)
			ship.Health -= dealt
			ally.HurtAt = os.clock()
			model:SetAttribute("Health", math.ceil(ship.Health))
			if ship.HullDamage and dealt > 0 then
				ship.HullDamage:damageAt(hit.Position, dealt)
			end
			if ship.Health <= 0 then
				sink(ally)
				return true, dealt
			end
			return false, dealt
		end,
	})
	table.insert(allies, ally)
	model.Parent = AllyFactory.folder()
	pcall(function()
		hull:SetNetworkOwner(nil)
	end)
	changedEvent:Fire(#allies)
	return true, nil
end

function FleetService:Clear()
	for _, ally in table.clone(allies) do
		ally.Ship.Dead = true
		remove(ally)
		ally.Ship.Model:Destroy()
	end
end

-- Alat uji: tenggelamkan satu sekutu.
function FleetService:SinkOne(): boolean
	local ally = allies[1]
	if ally then
		sink(ally)
	end
	return ally ~= nil
end

-- Keadaan tiap kapal sekutu untuk perbaikan di `center`.
function FleetService:GetStatus(center: Vector3, radius: number): { Status }
	local list: { Status } = {}
	local calm = OrdersConfig.FleetRepair.CalmSeconds
	for _, ally in allies do
		table.insert(list, {
			CaptainId = ally.CaptainId,
			DisplayName = FleetConfig.Captains[ally.CaptainId].DisplayName,
			Health = ally.Ship.Health,
			MaxHealth = ally.Ship.MaxHealth,
			Near = Flat.distance(ally.Ship.Hull.Position, center) <= radius,
			Busy = os.clock() - math.max(ally.HurtAt, ally.FightAt) < calm,
		})
	end
	return list
end

function FleetService:Repair(captainId: string, amount: number)
	for _, ally in allies do
		if ally.CaptainId == captainId then
			local ship = ally.Ship
			ship.Health = math.min(ship.Health + amount, ship.MaxHealth)
			ship.Model:SetAttribute("Health", math.ceil(ship.Health))
			if ship.HullDamage then
				ship.HullDamage:syncHealth(ship.Health)
			end
		end
	end
end

-- Alat uji: HP semua sekutu jadi sekian bagian.
function FleetService:SetHealthRatio(ratio: number)
	for _, ally in allies do
		ally.Ship.Health = ally.Ship.MaxHealth * ratio
		ally.Ship.Model:SetAttribute("Health", math.ceil(ally.Ship.Health))
		if ally.Ship.HullDamage then
			ally.Ship.HullDamage:syncHealth(ally.Ship.Health)
		end
	end
end

-- Semua kapal sekutu yang masih mengapung (dipakai ShipCollisionService).
function FleetService:GetShips(): { ShipBrain.Ship }
	local list: { ShipBrain.Ship } = {}
	for _, ally in allies do
		if not ally.Ship.Dead and ally.Ship.Hull.Parent then
			table.insert(list, ally.Ship)
		end
	end
	return list
end

-- Penghindar tabrakan untuk autopilot Sail to Mark kapal utama bila ada kapal sekutu/musuh di dekat jalur.
function FleetService:AvoidShips(desiredYaw: number, speed: number): (number, number)
	local leader = readFlagship()
	if not leader or speed <= 0 then
		return desiredYaw, speed
	end
	local range = OrdersConfig.Sail.AvoidShipRange
	local pos = leader.Hull.Position
	local nearAny = false
	for _, ally in allies do
		if not ally.Ship.Dead and Flat.distance(ally.Ship.Hull.Position, pos) <= range then
			nearAny = true
			break
		end
	end
	if not nearAny then
		for _, enemy in EnemyShipService:GetShips() do
			if Flat.distance(enemy.Hull.Position, pos) <= range + (enemy.Definition.ExtraClearance or 0) then
				nearAny = true
				break
			end
		end
	end
	if not nearAny then
		return desiredYaw, speed
	end
	local ships = { leader }
	for _, ally in allies do
		table.insert(ships, ally.Ship)
	end
	ShipBrain.steer(leader, contextNow(ships), forwardOf(desiredYaw), speed)
	return leader.TargetYaw, leader.TargetSpeed
end

function FleetService:Count(): number
	return #allies
end

-- Combat: buru musuh di sekitar kapal utama. `origin` = titik perintah diberikan; nil = kembali mengawal.
function FleetService:SetHunt(origin: Vector3?)
	huntOrigin = origin
	if not origin then
		flagshipFights = false
	end
end

-- Kapal utama ikut memilih sasaran (false saat sedang mundur).
function FleetService:SetFlagshipFights(on: boolean)
	flagshipFights = on
end

-- Sasaran kapal utama sekarang.
function FleetService:GetFlagshipTarget(): BasePart?
	local target = flagship and flagship.Target
	return if target and target.Parent then target else nil
end

-- Musuh yang sedang diburu & jarak yang terdekat dari kapal utama.
function FleetService:GetThreats(radius: number): (number, BasePart?)
	local leader = readFlagship()
	if not leader then
		return 0, nil
	end
	local count = 0
	local nearest: BasePart? = nil
	local best = radius
	for _, enemy in EnemyShipService:GetShips() do
		local distance = Flat.distance(enemy.Hull.Position, leader.Hull.Position)
		if distance <= radius and not enemy.Retreating then
			count += 1
			if distance <= best then
				nearest, best = enemy.Hull, distance
			end
		end
	end
	return count, nearest
end

-- Arah & kecepatan kapal utama: memutari `target`, atau menjauh darinya bila `retreat`.
function FleetService:SteerFlagship(target: BasePart, retreat: boolean): (number, number)
	local leader = readFlagship()
	if not leader then
		return 0, 0
	end
	local ships = { leader }
	for _, ally in allies do
		table.insert(ships, ally.Ship)
	end
	local context = contextNow(ships)
	if retreat then
		local away = flat(leader.Hull.Position - target.Position)
		ShipBrain.steer(leader, context, away, CombatConfig.Flagship.ChaseSpeed)
	else
		local desired, speed = ShipBrain.engage(leader, context, target, os.clock())
		ShipBrain.steer(leader, context, desired, speed)
	end
	return leader.TargetYaw, leader.TargetSpeed
end

function FleetService:Init()
	ShipTargets.addSource(function()
		local hulls: { BasePart } = {}
		for _, ally in allies do
			table.insert(hulls, ally.Ship.Hull)
		end
		return hulls
	end)
end

function FleetService:Start()
	ShipService:WaitForShip()
	RunService.Heartbeat:Connect(function(dt)
		for _, ally in allies do
			Safe.call("Fleet", ShipBrain.move, ally.Ship, dt)
		end
		clock += dt
		if clock >= OrdersConfig.ThinkInterval then
			clock = 0
			Safe.call("Fleet", think, os.clock())
		end
	end)
	for _, captainId in FleetConfig.StartingFleet do
		FleetService:Add(captainId)
	end
end

return FleetService
