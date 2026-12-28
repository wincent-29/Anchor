--!strict
-- LandBrain: keputusan & gerak satu musuh darat (dipanggil EnemyService tiap ThinkInterval).
-- Sasaran = pemain & kru AI (Enemies/Targets).
-- Alur: berkeliaran dekat titik asal -> sasaran di pulau yang sama dalam DetectRange -> kejar -> ancang-ancang
-- (Attribute Model "Attacking") -> pukul bila pemain masih dalam jangkauan -> cooldown. Pulang bila lewat LeashRange.
-- Di medan bertingkat (enemy.Route terisi) musuh mengejar & pulang lewat jalur Enemies/Route.
-- Di Fortress (enemy.Siege) musuh menyerbu: tanpa batas jarak pulang, dan menghancurkan gerbang tertutup yang menghalangi (Enemies/Barriers). Tanpa sasaran, ia menjebol gerbang terdekat.
-- Semua tujuan gerak dijepit di dalam Part "Ground" pulau dikurangi EdgeMargin (tidak jatuh ke laut).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemiesTypes = require(ReplicatedStorage.Shared.Config.EnemiesConfig)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local Barriers = require(script.Parent.Barriers)
local Knock = require(script.Parent.Knock)
local Route = require(script.Parent.Route)
local Targets = require(script.Parent.Targets)

local LandSpawn = Config.Enemies.LandSpawn

local random = Random.new()

local LandBrain = {}

export type Candidate = Targets.Candidate

export type Enemy = {
	Id: string,
	Definition: EnemiesTypes.LandEnemy,
	Model: Model,
	Root: BasePart,
	Humanoid: Humanoid,
	Ground: BasePart,
	Top: number, -- Y permukaan pulau
	Home: Vector3,
	RootHeight: number, -- tinggi pusat Root dari tanah
	Health: number,
	MaxHealth: number,
	Dead: boolean,
	Target: Instance?, -- Candidate.Key
	Returning: boolean,
	AttackStart: number?,
	NextAttack: number,
	WanderUntil: number,
	WanderPoint: Vector3?,
	MoveGoal: Vector3?,
	MoveTime: number,
	StuckPos: Vector3,
	StuckTime: number,
	Asleep: boolean,
	Route: Route.Route?, -- hanya di medan bertingkat (Fortress, pulau ber-layout)
	SightHeight: number, -- beda tinggi terjauh untuk melihat sasaran baru (bangunan berlantai banyak)
	Siege: boolean, -- di Fortress: menyerbu tanpa pulang & menjebol gerbang
	Hunt: boolean, -- mengejar siapa pun di pulau ini tanpa DetectRange & tanpa pulang (bala bantuan quest)
	Prey: Instance?, -- Candidate.Key yang diincar lebih dulu (benda misi) sampai ada yang menyerangnya
	AlertUntil: number, -- baru diserang: mengejar walau di luar DetectRange (tetap dibatasi LeashRange)
	StaggerUntil: number, -- tersentak: diam & serangannya batal
	Knock: Knock.Active?, -- sedang terdorong
}

local flat = Flat.vector
local flatDistance = Flat.distance

-- Pulau ber-layout: balok batu tepi air menjorok sejauh ini melewati Ground.
local function coastOf(enemy: Enemy): number
	return if enemy.Route and not enemy.Siege then LandSpawn.CoastMargin else 0
end

-- Jarak pulang. Di pulau ber-layout jalurnya memutar, jadi batasnya lebih jauh.
local function leashOf(enemy: Enemy): number
	local range = enemy.Definition.LeashRange
	return if enemy.Route then math.max(range, LandSpawn.LayoutLeash) else range
end

-- Jepit titik ke dalam Ground (dikurangi EdgeMargin); Y = permukaan pulau.
local function clampToGround(enemy: Enemy, point: Vector3): Vector3
	local ground = enemy.Ground
	local localPoint = ground.CFrame:PointToObjectSpace(point)
	local margin = LandSpawn.EdgeMargin - coastOf(enemy)
	local halfX = math.max(ground.Size.X / 2 - margin, 0)
	local halfZ = math.max(ground.Size.Z / 2 - margin, 0)
	local clamped = Vector3.new(math.clamp(localPoint.X, -halfX, halfX), 0, math.clamp(localPoint.Z, -halfZ, halfZ))
	local world = ground.CFrame:PointToWorldSpace(clamped)
	return Vector3.new(world.X, enemy.Top, world.Z)
end

-- Pemain berdiri di atas pulau ini (bukan berenang / di kapal, termasuk kapal di dalam laguna / di bawah permukaan).
local function onIsland(enemy: Enemy, candidate: Candidate): boolean
	if (candidate.Root:GetAttribute("DeckShip") or "") ~= "" then
		return false
	end
	local position = candidate.Root.Position
	local localPoint = enemy.Ground.CFrame:PointToObjectSpace(position)
	local size = enemy.Ground.Size
	local coast = coastOf(enemy)
	if math.abs(localPoint.X) > size.X / 2 + coast or math.abs(localPoint.Z) > size.Z / 2 + coast then
		return false
	end
	if position.Y < enemy.Top - LandSpawn.FallBelow / 2 or position.Y > enemy.Top + LandSpawn.CeilingHeight then
		return false
	end
	local humanoid = candidate.Humanoid
	if not humanoid then
		return true
	end
	return humanoid.SeatPart == nil and humanoid:GetState() ~= Enum.HumanoidStateType.Swimming
end

LandBrain.clamp = clampToGround

local function setAttacking(enemy: Enemy, value: boolean)
	enemy.Model:SetAttribute("Attacking", value)
	if not value then
		enemy.AttackStart = nil
	end
end

function LandBrain.stop(enemy: Enemy)
	enemy.Humanoid:MoveTo(enemy.Root.Position)
	enemy.MoveGoal = nil
end

-- Berhenti total (frozen / jauh dari pemain).
function LandBrain.sleep(enemy: Enemy)
	if enemy.Asleep then
		return
	end
	enemy.Asleep = true
	enemy.Target = nil
	setAttacking(enemy, false)
	LandBrain.stop(enemy)
end

local function moveTo(enemy: Enemy, point: Vector3, speed: number, now: number)
	local goal = clampToGround(enemy, point)
	enemy.Humanoid.WalkSpeed = speed
	local previous = enemy.MoveGoal
	if
		not previous
		or (previous - goal).Magnitude > LandSpawn.StopReissueDistance
		or now - enemy.MoveTime > LandSpawn.MoveReissueSeconds
	then
		enemy.Humanoid:MoveTo(goal)
		enemy.MoveGoal = goal
		enemy.MoveTime = now
	end
end

-- Macet: lompat dan geser ke samping.
local function checkStuck(enemy: Enemy, now: number)
	local goal = enemy.MoveGoal
	local position = enemy.Root.Position
	if not goal then
		enemy.StuckPos = position
		enemy.StuckTime = now
		return
	end
	if now - enemy.StuckTime < LandSpawn.StuckSeconds then
		return
	end
	if flatDistance(position, enemy.StuckPos) < LandSpawn.StuckDistance and flatDistance(position, goal) > 2 then
		enemy.Humanoid.Jump = true
		if enemy.Route then
			Route.reset(enemy.Route)
		end
		local direction = flat(goal - position)
		if direction.Magnitude > 0.1 then
			direction = direction.Unit
			local side = Vector3.new(-direction.Z, 0, direction.X) * (if random:NextInteger(0, 1) == 0 then 6 else -6)
			enemy.MoveGoal = nil
			enemy.Humanoid:MoveTo(clampToGround(enemy, position + direction * 3 + side))
		end
	end
	enemy.StuckPos = position
	enemy.StuckTime = now
end

local function resetToHome(enemy: Enemy)
	enemy.Root.AssemblyLinearVelocity = Vector3.zero
	enemy.Model:PivotTo(CFrame.new(enemy.Home + Vector3.new(0, enemy.RootHeight + LandSpawn.SpawnLift, 0)))
	enemy.Target = nil
	enemy.Returning = false
	enemy.MoveGoal = nil
	setAttacking(enemy, false)
end

local function pickTarget(enemy: Enemy, candidates: { Candidate }, now: number): Candidate?
	local definition = enemy.Definition
	local sieging = enemy.Siege
	local detectRange = if sieging or enemy.Hunt or now < enemy.AlertUntil then math.huge else definition.DetectRange
	local position = enemy.Root.Position
	if enemy.Prey and now < enemy.AlertUntil then
		enemy.Prey = nil -- diserang: beralih ke penyerangnya
	end
	if enemy.Prey then
		local prey: Candidate?, preyDistance = nil, math.huge
		for _, candidate in candidates do
			local distance = flatDistance(candidate.Root.Position, position)
			if candidate.Key == enemy.Prey and distance < preyDistance then
				prey, preyDistance = candidate, distance
			end
		end
		if prey then
			return prey
		end
	end
	local keep: Candidate? = nil
	local best: Candidate? = nil
	local bestDistance = detectRange
	-- Yang memakai jalur bisa harus memutar menjauh dulu: sasaran lamanya hanya dilepas lewat LeashRange.
	for _, candidate in candidates do
		if candidate.Bait then
			continue
		end
		local distance = flatDistance(candidate.Root.Position, position)
		if
			distance
				<= (if enemy.Route and candidate.Key == enemy.Target
					then math.huge
					else detectRange * LandSpawn.LeashKeepRatio)
			and (sieging or enemy.Hunt or flatDistance(candidate.Root.Position, enemy.Home) <= leashOf(enemy))
			and onIsland(enemy, candidate)
		then
			if candidate.Key == enemy.Target then
				keep = candidate
			end
			local level = math.abs(candidate.Root.Position.Y - position.Y) <= enemy.SightHeight
				or enemy.Hunt
				or now < enemy.AlertUntil
			if level and distance <= bestDistance then
				best = candidate
				bestDistance = distance
			end
		end
	end
	return keep or best
end

local function wander(enemy: Enemy, now: number)
	local definition = enemy.Definition
	if now >= enemy.WanderUntil then
		local angle = random:NextNumber(0, 2 * math.pi)
		local radius = random:NextNumber(0, LandSpawn.WanderRadius)
		enemy.WanderPoint = enemy.Home + Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
		enemy.WanderUntil = now + random:NextNumber(LandSpawn.WanderPause.Min, LandSpawn.WanderPause.Max)
	end
	local point = enemy.WanderPoint
	-- Terpisah dari tempat asalnya (habis mengejar / jatuh dari teras): pulang lewat jalur, bukan lurus ke dinding.
	local route, position = enemy.Route, enemy.Root.Position
	if route and not enemy.Siege then
		local home = enemy.Home
		local drop = math.abs(position.Y - enemy.RootHeight - home.Y)
		if flatDistance(position, home) > LandSpawn.WanderRadius * 1.5 or drop > LandSpawn.HomeHeight then
			moveTo(enemy, Route.follow(route, position, home, now) or home, definition.WalkSpeed, now)
			return
		end
	end
	if point and flatDistance(point, enemy.Root.Position) > 1.5 then
		moveTo(enemy, point, definition.WalkSpeed * LandSpawn.WanderSpeedRatio, now)
	else
		enemy.Humanoid.WalkSpeed = definition.WalkSpeed
		enemy.MoveGoal = nil
	end
end

type Strike = { Position: Vector3, Damage: (amount: number) -> () }

-- Yang bisa dipukul sekarang: gerbang tertutup di depan, atau sasaran dalam jangkauan.
local function findStrike(enemy: Enemy, target: Candidate?, heading: Vector3?, reach: number): Strike?
	local position = enemy.Root.Position
	if enemy.Siege and heading then
		local barrier = Barriers.ahead(position, heading, reach)
		if barrier then
			return { Position = barrier.Part.Position, Damage = barrier.Damage }
		end
	end
	if target then
		local point = target.Root.Position
		if flatDistance(point, position) <= reach and math.abs(point.Y - position.Y) <= LandSpawn.AttackHeight then
			return { Position = point, Damage = target.Damage }
		end
	end
	return nil
end

-- Satu keputusan AI.
function LandBrain.think(enemy: Enemy, candidates: { Candidate }, now: number)
	enemy.Asleep = false

	local definition = enemy.Definition
	local root = enemy.Root
	local position = root.Position

	local fall = if coastOf(enemy) > 0 then LandSpawn.CoastFall else LandSpawn.FallBelow
	if position.Y < enemy.Top - fall then
		resetToHome(enemy)
		return
	end

	if now < enemy.StaggerUntil then
		setAttacking(enemy, false)
		if enemy.MoveGoal then
			LandBrain.stop(enemy)
		end
		return
	end

	-- Pulang: lewat LeashRange dari titik asal.
	local route = enemy.Route
	local bound = not enemy.Siege and not enemy.Hunt
	if bound and not enemy.Returning and flatDistance(position, enemy.Home) > leashOf(enemy) then
		enemy.Returning = true
		enemy.Target = nil
		setAttacking(enemy, false)
	end
	if enemy.Returning then
		if flatDistance(position, enemy.Home) <= 3 then
			enemy.Returning = false
			enemy.MoveGoal = nil
		else
			local step = if route then Route.follow(route, position, enemy.Home, now) else nil
			moveTo(enemy, step or enemy.Home, definition.WalkSpeed, now)
			checkStuck(enemy, now)
			return
		end
	end

	local target = pickTarget(enemy, candidates, now)
	enemy.Target = if target then target.Key else nil

	-- Arah yang dituju: sasaran, atau titik jalur berikutnya di medan bertingkat.
	local heading: Vector3? = if target then target.Root.Position else nil
	if route then
		local nearest = if heading or not enemy.Siege then nil else Barriers.nearest(position)
		local goal = heading or (nearest and nearest.Part.Position)
		heading = if goal then Route.follow(route, position, goal, now) or goal else nil
	end

	-- Ancang-ancang sedang berjalan.
	local attackStart = enemy.AttackStart
	if attackStart then
		LandBrain.stop(enemy)
		if not heading then
			setAttacking(enemy, false)
		elseif now - attackStart >= definition.AttackWindup then
			local strike = findStrike(enemy, target, heading, definition.AttackRange + LandSpawn.AttackReachBonus)
			if strike then
				strike.Damage(definition.Damage)
			end
			setAttacking(enemy, false)
			enemy.NextAttack = now + definition.AttackCooldown
		end
		return
	end

	if not heading then
		wander(enemy, now)
		checkStuck(enemy, now)
		return
	end

	local strike = findStrike(enemy, target, heading, definition.AttackRange)
	if strike then
		LandBrain.stop(enemy)
		local look = flat(strike.Position - position)
		if look.Magnitude > 0.1 then
			root.CFrame = CFrame.lookAlong(position, look.Unit)
		end
		if now >= enemy.NextAttack then
			enemy.AttackStart = now
			enemy.Model:SetAttribute("Attacking", true)
		end
		return
	end
	moveTo(enemy, heading, definition.WalkSpeed, now)
	checkStuck(enemy, now)
end

return LandBrain
