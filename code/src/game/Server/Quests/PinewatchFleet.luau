--!strict
-- Pinewatch Fort: dua Man o' War yang datang menolong benteng. Tiap kapal mendapat satu baterai (diundi; yang pertama memilih
-- baterai milik kru), berputar pelan di depannya, dan menembaki baterai itu atau kapal kru yang diawaki.
-- Kapalnya milik EnemyShipService (Station di Enemies/ShipBrain); modul ini hanya memilih jalur, sasaran, dan mengurus yang tersangkut.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local ShipTargets = require(script.Parent.Parent.Enemies.ShipTargets)
local CannonballService = require(script.Parent.Parent.Services.CannonballService)
local EnemyShipService = require(script.Parent.Parent.Services.EnemyShipService)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local ShipService = require(script.Parent.Parent.Services.ShipService)
local CannonTower = require(script.Parent.Parent.World.CannonTower)
local FogCannonball = require(script.Parent.Parent.World.FogCannonball)
local PinewatchBatteries = require(script.Parent.PinewatchBatteries)
local QuestContext = require(script.Parent.QuestContext)

local SeaLevel = Config.World.SeaLevel
local FogBallConfig = Config.Balancing.EnemyShips.FogCannonball

type Slot = {
	Battery: PinewatchBatteries.Battery,
	Ship: ShipBrain.Ship?,
	DueAt: number,
	Sunk: boolean,
	NextFogAt: number,
}
export type Fleet = {
	Start: () -> (),
	Stop: () -> (),
	SinkAll: () -> (),
	Sunk: () -> number,
	Marker: () -> Vector3,
}

local PinewatchFleet = {}

local function shuffled(random: Random, items: { PinewatchBatteries.Battery }): { PinewatchBatteries.Battery }
	local list = table.clone(items)
	random:Shuffle(list)
	return list
end

-- `onSunk(jumlah)` tiap kapal tenggelam; `onComing(baterai)` saat sebuah kapal muncul.
function PinewatchFleet.new(
	ctx: QuestContext.Context,
	batteries: PinewatchBatteries.Batteries,
	onComing: (battery: PinewatchBatteries.Battery) -> (),
	onSunk: (count: number) -> ()
): Fleet
	local config = ctx.Config.Fleet
	local slots: { Slot } = {}
	local running = false

	local function sunkCount(): number
		local count = 0
		for _, slot in slots do
			if slot.Sunk then
				count += 1
			end
		end
		return count
	end

	-- Lintasan putar di depan baterai: dua titik dekat, dua titik ke arah laut lepas.
	local function pathOf(battery: PinewatchBatteries.Battery): ({ Vector3 }, { Vector3 })
		local sea = battery.Info.Sea
		local along = Vector3.new(-sea.Outward.Z, 0, sea.Outward.X) * (if ctx.Random:NextNumber() < 0.5 then 1 else -1)
		local function at(side: number, out: number): Vector3
			return Flat.vector(ctx:At(sea.Center + along * side + sea.Outward * out).Position)
		end
		local points = {
			at(-config.HalfLength, 0),
			at(config.HalfLength, 0),
			at(config.HalfLength, config.Depth),
			at(-config.HalfLength, config.Depth),
		}
		local starts: { Vector3 } = {}
		for _, out in config.Spawn.Out do
			for _, side in config.Spawn.Side do
				table.insert(starts, at(side, out))
			end
		end
		return points, starts
	end

	-- Kapal kru yang boleh ditembak: kapal sekutu, atau kapal sesi yang sedang ada orangnya.
	local function crewShip(from: Vector3): BasePart?
		local session = ShipService:GetSessionShip()
		local best: BasePart?, bestDistance = nil, config.ShipRange
		for _, hull in ShipTargets.list() do
			local distance = Flat.distance(hull.Position, from)
			local manned = not (session and hull:IsDescendantOf(session))
				or #ctx:Nearby(hull.Position, config.AboardDistance) > 0
			if manned and distance <= bestDistance then
				best, bestDistance = hull, distance
			end
		end
		return best
	end

	local function goalFor(battery: PinewatchBatteries.Battery, ship: ShipBrain.Ship): Vector3?
		local from = ship.Hull.Position
		local hull = crewShip(from)
		local atBattery = #ctx:Nearby(battery.Center, config.BatteryPresence) > 0
		if hull and (not atBattery or ctx.Random:NextNumber() < config.ShipShare) then
			local lead = Flat.vector(hull.AssemblyLinearVelocity) * CannonTower.flightSeconds(from, hull.Position)
			return CannonTower.scatter(Flat.vector(hull.Position + lead), config.ShipSpread) + Vector3.yAxis * SeaLevel
		end
		local gun = if atBattery then batteries.Aim(battery) else nil
		return if gun then CannonTower.scatter(gun, config.Spread) else nil
	end

	local function fireNormal(origin: Vector3, goal: Vector3)
		CannonTower.mark(goal, config.MarkRadius, CannonTower.flightSeconds(origin, goal))
		CannonTower.flash(origin)
		-- Di Pinewatch Fort, tembakan Man o' War tidak lagi merusak/memacetkan meriam benteng.
		CannonballService:Fire({
			Origin = origin,
			Velocity = Ballistics.solve(origin, goal),
			Damage = config.ShipDamage,
			Team = "Enemy",
		})
	end

	local function fireFogSalvo(slot: Slot, origin: Vector3, goal: Vector3)
		local burstCount = ctx.Random:NextInteger(FogBallConfig.PinewatchBurst.Min, FogBallConfig.PinewatchBurst.Max)
		for index = 1, burstCount do
			local delaySeconds = (index - 1) * 0.35
			ctx:Spawn(function()
				if delaySeconds > 0 then
					task.wait(delaySeconds)
				end
				if ctx.Destroyed or slot.Sunk or not slot.Ship or slot.Ship.Dead then
					return
				end
				local targetPoint = CannonTower.scatter(goal, config.Spread * 1.15)
				CannonTower.mark(targetPoint, config.MarkRadius, CannonTower.flightSeconds(origin, targetPoint))
				CannonTower.flash(origin)
				FogCannonball.fire({
					Origin = origin,
					Velocity = Ballistics.solve(origin, targetPoint),
					Damage = 0,
					Faction = "Skeleton",
					Island = ctx.Island,
					Count = FogBallConfig.PinewatchSpawnPerBall,
				})
			end)
		end
	end

	local function fireFor(slot: Slot, origin: Vector3, goal: Vector3)
		local now = os.clock()
		local atLand = math.abs(goal.Y - SeaLevel) > 1.5
		if atLand and now >= slot.NextFogAt then
			slot.NextFogAt = now
				+ ctx.Random:NextNumber(FogBallConfig.PinewatchInterval.Min, FogBallConfig.PinewatchInterval.Max)
			fireFogSalvo(slot, origin, goal)
			return
		end
		fireNormal(origin, goal)
	end

	local function markSunk(slot: Slot)
		if slot.Sunk then
			return
		end
		slot.Sunk = true
		slot.Ship = nil
		for _, other in slots do
			if not other.Sunk and not other.Ship then
				other.DueAt = math.min(other.DueAt, os.clock() + config.NextDelay)
			end
		end
		onSunk(sunkCount())
	end

	local function launch(slot: Slot)
		local points, starts = pathOf(slot.Battery)
		local station: ShipBrain.Station = {
			Points = points,
			Index = 1,
			Arrived = false,
			Since = os.clock(),
			Reach = config.Reach,
			ArriveReach = config.ArriveReach,
			SailSpeed = config.SailSpeed,
			PatrolSpeed = config.PatrolSpeed,
			Guns = config.Guns,
			Goal = function(ship)
				return goalFor(slot.Battery, ship)
			end,
			Fire = function(origin, goal)
				fireFor(slot, origin, goal)
			end,
			OnSunk = function()
				markSunk(slot)
			end,
		}
		slot.Ship = EnemyShipService:SpawnStation(config.ShipId, starts, config.Health, station)
		if slot.Ship then
			onComing(slot.Battery)
		else
			slot.DueAt = os.clock() + config.RetryDelay
		end
	end

	-- Kapal yang lama tidak sampai ke titik berikutnya dipindah ke titik itu.
	local function unstick(ship: ShipBrain.Ship)
		local station = ship.Station
		local now = os.clock()
		if not station or now - station.Since < config.StuckSeconds then
			return
		end
		local point = station.Points[station.Index]
		local ahead = station.Points[station.Index % #station.Points + 1] - point
		if EnemyShipService:MoveShip(ship, point, math.atan2(-ahead.X, -ahead.Z)) then
			station.Since = now
		else
			station.Since = now - config.StuckSeconds + config.RetryDelay
		end
	end

	local function step()
		if not running then
			return
		end
		local present = #ctx:Nearby(ctx.Top.Position, config.PresenceDistance) > 0
		for _, slot in slots do
			local ship = slot.Ship
			if ship and (ship.Dead or not ship.Model.Parent) then
				slot.Ship = nil -- terhapus tanpa tenggelam (alat DEV): dikirim lagi
				slot.DueAt = os.clock() + config.RetryDelay
			elseif ship then
				unstick(ship)
			elseif not slot.Sunk and present and os.clock() >= slot.DueAt then
				launch(slot)
			end
		end
	end

	local fleet = {}

	function fleet.Start()
		if running then
			return
		end
		running = true
		local captured, others = {}, {}
		for _, battery in shuffled(ctx.Random, batteries.List) do
			table.insert(if battery.Captured then captured else others, battery)
		end
		local first = table.remove(if #captured > 0 then captured else others, 1) :: PinewatchBatteries.Battery
		local rest = shuffled(ctx.Random, table.move(others, 1, #others, #captured + 1, captured))
		local now = os.clock()
		local together = GameSessionService:GetCrewSize() >= config.TogetherFrom
		for index = 1, config.Ships do
			table.insert(slots, {
				Battery = if index == 1 then first else rest[(index - 2) % #rest + 1],
				Ship = nil,
				DueAt = if index == 1
					then now
					elseif together then now + (index - 1) * config.SecondDelay
					else math.huge,
				Sunk = false,
				NextFogAt = now + ctx.Random:NextNumber(6, 11),
			})
		end
		ctx:Every(config.TickInterval, step)
	end

	-- Hentikan pertempuran: kapal yang tersisa dihapus tanpa hadiah.
	function fleet.Stop()
		running = false
		for _, slot in slots do
			local ship = slot.Ship
			slot.Ship = nil
			if ship and not ship.Dead then
				EnemyShipService:Remove(ship)
			end
		end
	end

	-- Alat DEV: anggap semua kapal tenggelam.
	function fleet.SinkAll()
		fleet.Stop()
		for _, slot in slots do
			markSunk(slot)
		end
	end

	fleet.Sunk = sunkCount

	-- Kapal terdepan; belum ada kapal = baterai tujuan kapal berikutnya.
	function fleet.Marker(): Vector3
		local waiting: Vector3? = nil
		for _, slot in slots do
			if slot.Ship and slot.Ship.Hull.Parent then
				return slot.Ship.Hull.Position
			elseif not slot.Sunk then
				waiting = waiting or slot.Battery.Center
			end
		end
		return waiting or ctx.Top.Position
	end

	ctx:Add(fleet.Stop)
	return fleet
end

return PinewatchFleet
