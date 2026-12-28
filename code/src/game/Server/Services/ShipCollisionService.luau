--!strict
-- ShipCollisionService (server): mendeteksi & menyelesaikan tabrakan antar semua jenis kapal (pemain, sekutu, musuh).
-- * Kapal pemain <-> AI: memakai kontak pra-pantulan yang dicatat ShipSimulation (agar kecepatan benturan asli akurat),
--   lalu meneruskan pantulan sisi lawan ke AI dan menerapkan damage + lubang ke kedua kapal.
-- * AI <-> AI (sesama sekutu, sekutu <-> musuh, sesama musuh): diuji langsung lewat ShipHullCollision.test.
-- * Kerusakan & lubang:
--   - Kapal pemain: HullService:DamageAt (lubang air + bocor + tambal Wood).
--   - Kapal sekutu & musuh: CombatService:Damage -> HP + lubang visual di lambung (ShipHullDamage, tanpa DOT).
-- * Umpan balik visual: Remote "CombatEvent" { Type = "ShipCollision", Position, Severity }.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local ShipHullCollision = require(ReplicatedStorage.GameShared.ShipHullCollision)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local CombatService = require(script.Parent.CombatService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local FleetService = require(script.Parent.FleetService)
local HullService = require(script.Parent.HullService)
local ShipService = require(script.Parent.ShipService)

local CollisionConfig = Config.Ships.Collision

type Kind = "Player" | "Ally" | "Enemy"
type Actor = {
	Kind: Kind,
	Model: Model,
	Hull: BasePart,
	Ship: ShipBrain.Ship?,
	Body: ShipHullCollision.Body,
}

local ShipCollisionService = {}

-- Cooldown kerusakan per pasangan kapal agar gesekan sisi tidak memicu damage tiap frame.
local pairCooldowns: { [Model]: { [Model]: number } } = {}
local pruneClock = 0

local function forwardOf(yaw: number): Vector3
	return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
end

local function readCooldown(a: Model, b: Model): number
	local rowA = pairCooldowns[a]
	if rowA and rowA[b] then
		return rowA[b]
	end
	local rowB = pairCooldowns[b]
	if rowB and rowB[a] then
		return rowB[a]
	end
	return 0
end

local function writeCooldown(a: Model, b: Model, untilTime: number)
	local row = pairCooldowns[a]
	if not row then
		row = {}
		pairCooldowns[a] = row
	end
	row[b] = untilTime
end

local function pruneCooldowns(now: number)
	for modelA, row in pairCooldowns do
		if not modelA.Parent then
			pairCooldowns[modelA] = nil
		else
			local empty = true
			for modelB, untilTime in row do
				if not modelB.Parent or untilTime < now then
					row[modelB] = nil
				else
					empty = false
				end
			end
			if empty then
				pairCooldowns[modelA] = nil
			end
		end
	end
end

local function collectAiActors(): ({ Actor }, { [Model]: Actor })
	local actors: { Actor } = {}
	local byModel: { [Model]: Actor } = {}

	local function addShip(kind: Kind, ship: ShipBrain.Ship)
		if ship.Dead or not ship.Model.Parent or not ship.Hull.Parent then
			return
		end
		local vel = forwardOf(ship.Yaw) * ship.Speed + ship.BumpVelocity
		local actor: Actor = {
			Kind = kind,
			Model = ship.Model,
			Hull = ship.Hull,
			Ship = ship,
			Body = ShipHullCollision.bodyFromHull(ship.Hull, ship.Yaw, vel),
		}
		table.insert(actors, actor)
		byModel[ship.Model] = actor
	end

	for _, ally in FleetService:GetShips() do
		addShip("Ally", ally)
	end
	for _, enemy in EnemyShipService:GetShips() do
		addShip("Enemy", enemy)
	end
	return actors, byModel
end

local function playerActor(): Actor?
	local sessionShip = ShipService:GetSessionShip()
	local sessionHull = sessionShip and sessionShip.PrimaryPart
	if not sessionShip or not sessionShip.Parent or not sessionHull or not sessionHull.Parent then
		return nil
	end
	return {
		Kind = "Player",
		Model = sessionShip,
		Hull = sessionHull,
		Ship = nil,
		Body = ShipHullCollision.bodyFromHull(sessionHull),
	}
end

-- Hadiah Gold bila kapal musuh tenggelam karena ditabrak kapal pemain atau kapal sekutu.
local function creditFor(victim: Actor, other: Actor): (Player?, boolean?)
	if victim.Kind ~= "Enemy" then
		return nil, nil
	end
	if other.Kind == "Player" then
		local helmsman = ShipService:GetHelmsman()
		return helmsman, helmsman == nil
	elseif other.Kind == "Ally" then
		return nil, true
	end
	return nil, nil
end

local function applyDamage(victim: Actor, other: Actor, amount: number, contactPoint: Vector3)
	if amount <= 0 then
		return
	end
	if victim.Kind == "Player" then
		HullService:DamageAt(contactPoint, amount)
		return
	end
	local attacker, byCrewAi = creditFor(victim, other)
	CombatService:Damage(victim.Model, amount, {
		Position = contactPoint,
		Attacker = attacker,
		ByCrewAi = byCrewAi,
	})
end

local function handleImpact(
	a: Actor,
	b: Actor,
	contact: ShipHullCollision.Contact,
	impact: ShipHullCollision.Impact,
	now: number
)
	local bounce = if impact.ClosingSpeed > 0 then impact.BounceSpeed else 0

	if a.Ship then
		ShipBrain.applyCollision(
			a.Ship,
			contact.Point,
			contact.Normal,
			bounce * impact.ShareA,
			impact.SeparationSpeed * impact.ShareA
		)
	end
	if b.Ship then
		ShipBrain.applyCollision(
			b.Ship,
			contact.Point,
			-contact.Normal,
			bounce * impact.ShareB,
			impact.SeparationSpeed * impact.ShareB
		)
	end

	if impact.ClosingSpeed < CollisionConfig.MinImpactSpeed or now < readCooldown(a.Model, b.Model) then
		return
	end
	writeCooldown(a.Model, b.Model, now + CollisionConfig.PairCooldown)

	applyDamage(a, b, impact.DamageA, contact.Point)
	applyDamage(b, a, impact.DamageB, contact.Point)

	local span = math.max(CollisionConfig.MaxImpactSpeed - CollisionConfig.MinImpactSpeed, 1)
	local severity = math.clamp((impact.ClosingSpeed - CollisionConfig.MinImpactSpeed) / span, 0.1, 1)
	Net.event("CombatEvent"):FireAllClients({
		Type = "ShipCollision",
		Position = contact.Point,
		Severity = severity,
	})
end

local function resolveAiPair(a: Actor, b: Actor, now: number)
	local contact = ShipHullCollision.test(a.Body, b.Body)
	if not contact then
		return
	end
	handleImpact(a, b, contact, ShipHullCollision.computeImpact(a.Body, b.Body, contact), now)
end

local function step(dt: number)
	local now = os.clock()
	local aiActors, byModel = collectAiActors()

	-- 1) Tabrakan kapal pemain <-> kapal AI (memakai kecepatan pra-pantulan dari ShipSimulation).
	local player = playerActor()
	if player then
		local contacts = ShipSimulation.drainContacts(player.Model)
		local bestPerOther: { [Model]: ShipSimulation.RecordedContact } = {}
		for _, entry in contacts do
			local prev = bestPerOther[entry.Other]
			if not prev or entry.Impact.ClosingSpeed > prev.Impact.ClosingSpeed then
				bestPerOther[entry.Other] = entry
			end
		end
		for otherModel, entry in bestPerOther do
			local otherActor = byModel[otherModel]
			if otherActor then
				Safe.call("ShipCollision", handleImpact, player, otherActor, entry.Contact, entry.Impact, now)
			end
		end
	end

	-- 2) Tabrakan sesama kapal AI (sekutu <-> sekutu, sekutu <-> musuh, musuh <-> musuh).
	local count = #aiActors
	for i = 1, count - 1 do
		local a = aiActors[i]
		for j = i + 1, count do
			local b = aiActors[j]
			Safe.call("ShipCollision", resolveAiPair, a, b, now)
		end
	end

	pruneClock += dt
	if pruneClock >= 5 then
		pruneClock = 0
		pruneCooldowns(now)
	end
end

function ShipCollisionService:Start()
	RunService.PostSimulation:Connect(step)
end

return ShipCollisionService
