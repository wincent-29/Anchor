--!strict
-- LandBrain: keputusan & gerak satu musuh darat (dipanggil EnemyService tiap ThinkInterval).
-- Alur: berkeliaran dekat titik asal -> pemain di pulau yang sama dalam DetectRange -> kejar -> ancang-ancang
-- (Attribute Model "Attacking") -> pukul bila pemain masih dalam jangkauan -> cooldown. Pulang bila lewat LeashRange.
-- Semua tujuan gerak dijepit di dalam Part "Ground" pulau dikurangi EdgeMargin (tidak jatuh ke laut).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemiesTypes = require(ReplicatedStorage.Shared.Config.EnemiesConfig)

local LifeService = require(script.Parent.Parent.Services.LifeService)

local LandSpawn = Config.Enemies.LandSpawn

local random = Random.new()

local LandBrain = {}

export type Candidate = { Player: Player, Root: BasePart, Humanoid: Humanoid }

export type Enemy = {
	Id: string,
	Definition: EnemiesTypes.LandEnemy,
	Model: Model,
	Root: BasePart,
	Humanoid: Humanoid,
	Ground: BasePart,
	Top: number, -- Y permukaan pulau
	Home: Vector3,
	Health: number,
	MaxHealth: number,
	Dead: boolean,
	Target: Player?,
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
	AlertUntil: number, -- baru diserang: mengejar walau di luar DetectRange (tetap dibatasi LeashRange)
}

local function flat(vector: Vector3): Vector3
	return Vector3.new(vector.X, 0, vector.Z)
end

local function flatDistance(a: Vector3, b: Vector3): number
	return flat(a - b).Magnitude
end

-- Jepit titik ke dalam Ground (dikurangi EdgeMargin); Y = permukaan pulau.
local function clampToGround(enemy: Enemy, point: Vector3): Vector3
	local ground = enemy.Ground
	local localPoint = ground.CFrame:PointToObjectSpace(point)
	local halfX = math.max(ground.Size.X / 2 - LandSpawn.EdgeMargin, 0)
	local halfZ = math.max(ground.Size.Z / 2 - LandSpawn.EdgeMargin, 0)
	local clamped = Vector3.new(math.clamp(localPoint.X, -halfX, halfX), 0, math.clamp(localPoint.Z, -halfZ, halfZ))
	local world = ground.CFrame:PointToWorldSpace(clamped)
	return Vector3.new(world.X, enemy.Top, world.Z)
end

-- Pemain berdiri di atas pulau ini (bukan berenang / duduk di kapal / di bawah permukaan).
local function onIsland(enemy: Enemy, candidate: Candidate): boolean
	local position = candidate.Root.Position
	local localPoint = enemy.Ground.CFrame:PointToObjectSpace(position)
	local size = enemy.Ground.Size
	if math.abs(localPoint.X) > size.X / 2 or math.abs(localPoint.Z) > size.Z / 2 then
		return false
	end
	if position.Y < enemy.Top - LandSpawn.FallBelow / 2 then
		return false
	end
	local humanoid = candidate.Humanoid
	return humanoid.SeatPart == nil and humanoid:GetState() ~= Enum.HumanoidStateType.Swimming
end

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
	enemy.Model:PivotTo(
		CFrame.new(enemy.Home + Vector3.new(0, enemy.Definition.BodySize.Y / 2 + LandSpawn.SpawnLift, 0))
	)
	enemy.Target = nil
	enemy.Returning = false
	enemy.MoveGoal = nil
	setAttacking(enemy, false)
end

local function pickTarget(enemy: Enemy, candidates: { Candidate }, now: number): Candidate?
	local definition = enemy.Definition
	local detectRange = if now < enemy.AlertUntil then math.huge else definition.DetectRange
	local position = enemy.Root.Position
	local keep: Candidate? = nil
	local best: Candidate? = nil
	local bestDistance = detectRange
	for _, candidate in candidates do
		local distance = flatDistance(candidate.Root.Position, position)
		if
			distance <= detectRange * LandSpawn.LeashKeepRatio
			and flatDistance(candidate.Root.Position, enemy.Home) <= definition.LeashRange
			and onIsland(enemy, candidate)
		then
			if candidate.Player == enemy.Target then
				keep = candidate
			end
			if distance <= bestDistance then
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
	if point and flatDistance(point, enemy.Root.Position) > 1.5 then
		moveTo(enemy, point, definition.WalkSpeed * LandSpawn.WanderSpeedRatio, now)
	else
		enemy.Humanoid.WalkSpeed = definition.WalkSpeed
		enemy.MoveGoal = nil
	end
end

-- Satu keputusan AI.
function LandBrain.think(enemy: Enemy, candidates: { Candidate }, now: number)
	enemy.Asleep = false

	local definition = enemy.Definition
	local root = enemy.Root
	local position = root.Position

	if position.Y < enemy.Top - LandSpawn.FallBelow then
		resetToHome(enemy)
		return
	end

	-- Pulang: lewat LeashRange dari titik asal.
	if not enemy.Returning and flatDistance(position, enemy.Home) > definition.LeashRange then
		enemy.Returning = true
		enemy.Target = nil
		setAttacking(enemy, false)
	end
	if enemy.Returning then
		if flatDistance(position, enemy.Home) <= 3 then
			enemy.Returning = false
			enemy.MoveGoal = nil
		else
			moveTo(enemy, enemy.Home, definition.WalkSpeed, now)
			checkStuck(enemy, now)
			return
		end
	end

	local target = pickTarget(enemy, candidates, now)
	enemy.Target = if target then target.Player else nil

	-- Ancang-ancang sedang berjalan.
	local attackStart = enemy.AttackStart
	if attackStart then
		LandBrain.stop(enemy)
		if not target then
			setAttacking(enemy, false)
		elseif now - attackStart >= definition.AttackWindup then
			if flatDistance(target.Root.Position, position) <= definition.AttackRange + LandSpawn.AttackReachBonus then
				LifeService:Damage(target.Player, definition.Damage)
			end
			setAttacking(enemy, false)
			enemy.NextAttack = now + definition.AttackCooldown
		end
		return
	end

	if not target then
		wander(enemy, now)
		checkStuck(enemy, now)
		return
	end

	local targetPosition = target.Root.Position
	local distance = flatDistance(targetPosition, position)
	if distance <= definition.AttackRange then
		LandBrain.stop(enemy)
		root.CFrame = CFrame.lookAt(position, Vector3.new(targetPosition.X, position.Y, targetPosition.Z))
		if now >= enemy.NextAttack then
			enemy.AttackStart = now
			enemy.Model:SetAttribute("Attacking", true)
		end
		return
	end
	moveTo(enemy, targetPosition, definition.WalkSpeed, now)
	checkStuck(enemy, now)
end

return LandBrain
