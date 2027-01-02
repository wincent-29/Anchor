--!strict
-- LandBrain: keputusan & gerak satu musuh darat (dipanggil EnemyService tiap ThinkInterval).
-- Sasaran = pemain & kru AI (Enemies/Targets).
-- Alur: berkeliaran dekat titik asal -> sasaran di pulau yang sama dalam DetectRange (sense) -> otak kelompok (Squad)
-- memilih sasaran & state -> maju memukul, mengitari, mundur, atau menutup teman (think). Pulang bila lewat LeashRange.
-- Pukulan: ancang-ancang (Attribute Model "Windup" lalu "Attacking") -> kena bila sasaran masih dalam jangkauan -> cooldown.
-- Musuh bersenjata jarak jauh (enemy.Gun): menembak dari jaraknya lewat Shooter; didekati = memukul dengan popor.
-- Di medan bertingkat (enemy.Route terisi) musuh mengejar & pulang lewat jalur Enemies/Route.
-- Di Fortress (enemy.Siege) musuh menyerbu: tanpa batas jarak pulang, dan menghancurkan gerbang tertutup yang menghalangi (Enemies/Barriers). Tanpa sasaran, ia menjebol gerbang terdekat.
-- Semua tujuan gerak dijepit di dalam Part "Ground" pulau dikurangi EdgeMargin (tidak jatuh ke laut).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemiesTypes = require(ReplicatedStorage.Shared.Config.EnemiesConfig)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local Squad = require(script.Parent.Parent.Squad)
local Facing = require(script.Parent.Parent.Squad.Facing)
local Sight = require(script.Parent.Parent.World.Sight)
local Barriers = require(script.Parent.Barriers)
local Knock = require(script.Parent.Knock)
local Route = require(script.Parent.Route)
local Shooter = require(script.Parent.Shooter)
local Targets = require(script.Parent.Targets)

local LandSpawn = Config.Enemies.LandSpawn
local SquadConfig = Config.Squad
local GOAL_REACH = 1.5 -- sedekat ini dari tempat berdirinya = sampai (studs)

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
	Mind: Squad.Member, -- diisi otak kelompok
	Options: { Candidate }, -- yang boleh dikejar, hasil sense terakhir
	Target: Instance?, -- Candidate.Key
	Returning: boolean,
	AttackStart: number?,
	Windup: number, -- lama ancang-ancang ayunan yang sedang berjalan
	NextAttack: number,
	Gun: Shooter.Gun?, -- terisi = bersenjata jarak jauh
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
	DamageScale: number, -- pengali damage pukulan (mode + Final Beacon)
	AttackSpeed: number, -- pengali kecepatan serang per mode (>1 lebih cepat)
	ChaseSpeed: number, -- pengali kecepatan jalan/mengejar per mode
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
		enemy.Mind.Busy = false
	end
end

local function startSwing(enemy: Enemy, windup: number, now: number)
	enemy.AttackStart = now
	enemy.Windup = windup
	enemy.Model:SetAttribute("Windup", windup)
	enemy.Model:SetAttribute("Attacking", true)
end

-- Pukulan & bidikan yang sedang berjalan batal.
local function interrupt(enemy: Enemy)
	setAttacking(enemy, false)
	Shooter.cancel(enemy, os.clock())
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
	enemy.Options = {}
	Squad.leave(enemy.Mind)
	Facing.release(enemy.Root, enemy.Humanoid)
	interrupt(enemy)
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
	interrupt(enemy)
end

-- Yang diincar lebih dulu (benda misi), selama belum ada yang menyerang musuh ini.
local function findPrey(enemy: Enemy, candidates: { Candidate }, now: number): Candidate?
	if enemy.Prey and now < enemy.AlertUntil then
		enemy.Prey = nil -- diserang: beralih ke penyerangnya
	end
	local prey: Candidate?, preyDistance = nil, math.huge
	if enemy.Prey then
		for _, candidate in candidates do
			local distance = flatDistance(candidate.Root.Position, enemy.Root.Position)
			if candidate.Key == enemy.Prey and distance < preyDistance then
				prey, preyDistance = candidate, distance
			end
		end
	end
	return prey
end

-- Semua yang boleh dikejar musuh ini sekarang. Benda misi (Prey) selalu sendirian di daftar.
-- Kosong = pulang, jatuh, atau tidak melihat siapa pun.
function LandBrain.sense(enemy: Enemy, candidates: { Candidate }, now: number): { Candidate }
	local options: { Candidate } = {}
	enemy.Options = options
	local position = enemy.Root.Position
	local free = enemy.Siege or enemy.Hunt
	if enemy.Returning or (not free and flatDistance(position, enemy.Home) > leashOf(enemy)) then
		return options
	end
	local prey = findPrey(enemy, candidates, now)
	if prey then
		table.insert(options, prey)
		return options
	end
	local alert = now < enemy.AlertUntil
	local detectRange = if free or alert then math.huge else enemy.Definition.DetectRange
	for _, candidate in candidates do
		if candidate.Bait then
			continue
		end
		local point = candidate.Root.Position
		local distance = flatDistance(point, position)
		-- Sasaran lama dilepas lebih jauh; yang memakai jalur bisa harus memutar menjauh dulu, jadi hanya lewat LeashRange.
		local kept = candidate.Key == enemy.Target
		local range = if not kept
			then detectRange
			elseif enemy.Route then math.huge
			else detectRange * LandSpawn.LeashKeepRatio
		local level = kept or enemy.Hunt or alert or math.abs(point.Y - position.Y) <= enemy.SightHeight
		if
			distance <= range
			and level
			and (free or flatDistance(point, enemy.Home) <= leashOf(enemy))
			and onIsland(enemy, candidate)
		then
			table.insert(options, candidate)
		end
	end
	return options
end

-- Tempat berdiri yang tidak membuatnya langsung pulang.
function LandBrain.allows(enemy: Enemy, point: Vector3): boolean
	return enemy.Siege or enemy.Hunt or flatDistance(point, enemy.Home) < leashOf(enemy) - LandSpawn.EdgeMargin
end

-- Sasaran pilihan otak kelompok, atau benda misi.
local function chosenTarget(enemy: Enemy): Candidate?
	local options = enemy.Options
	local foe = enemy.Mind.Target
	if not foe then
		return if enemy.Prey then options[1] else nil
	end
	for _, candidate in options do
		if candidate.Key == foe.Key then
			return candidate
		end
	end
	return nil
end

local function walkSpeedOf(enemy: Enemy): number
	return enemy.Definition.WalkSpeed * enemy.ChaseSpeed
end

local function wander(enemy: Enemy, now: number)
	local baseSpeed = walkSpeedOf(enemy)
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
			moveTo(enemy, Route.follow(route, position, home, now) or home, baseSpeed, now)
			return
		end
	end
	if point and flatDistance(point, enemy.Root.Position) > 1.5 then
		moveTo(enemy, point, baseSpeed * LandSpawn.WanderSpeedRatio, now)
	else
		enemy.Humanoid.WalkSpeed = baseSpeed
		enemy.MoveGoal = nil
	end
end

type Strike = { Position: Vector3, Damage: (amount: number, attacker: Model?) -> ...any, Barrier: boolean }

-- Yang bisa dipukul sekarang: gerbang tertutup di depan, atau sasaran dalam jangkauan.
local function findStrike(enemy: Enemy, target: Candidate?, heading: Vector3?, reach: number): Strike?
	local position = enemy.Root.Position
	if enemy.Siege and heading then
		local barrier = Barriers.ahead(position, heading, reach)
		if barrier then
			return { Position = barrier.Part.Position, Damage = barrier.Damage, Barrier = true }
		end
	end
	if target then
		local point = target.Root.Position
		if flatDistance(point, position) <= reach and math.abs(point.Y - position.Y) <= LandSpawn.AttackHeight then
			return { Position = point, Damage = target.Damage, Barrier = false }
		end
	end
	return nil
end

-- Bergerak menurut otak kelompok sambil tetap menghadap sasaran: mengepung, mengitari, mundur, atau menutup teman.
-- false = masih jauh atau tempatnya tidak bisa dipijak: mendekat lewat jalur biasa.
local function holdPlace(enemy: Enemy, target: Candidate, inReach: boolean, now: number): boolean
	local mind = enemy.Mind
	local state, goal = mind.State, mind.Goal
	local position, point = enemy.Root.Position, target.Root.Position
	local near = flatDistance(point, position) <= SquadConfig.NearRange
	-- Yang mengitari tetap di lantainya sendiri walau sasaran di atas tebing; penyerang & penutup naik mendekat.
	local level = state == "Circle" or math.abs(point.Y - position.Y) <= LandSpawn.AttackHeight
	if state ~= "Recover" and not (near and level) then
		return false
	end
	-- Di pulau ber-layout / bangunan: bila terhalang dinding (mis. kabin kapal), jangan jalan lurus menabrak dinding — ikuti Route.
	if enemy.Route and state ~= "Recover" and not Sight.clear(position, point) then
		return false
	end
	if state == "Attack" and not goal and not inReach then
		return false
	end
	Facing.toward(enemy.Root, enemy.Humanoid, point)
	if goal and flatDistance(goal, position) > GOAL_REACH then
		moveTo(enemy, goal, walkSpeedOf(enemy) * Squad.pace(mind, now), now)
	elseif enemy.MoveGoal then
		LandBrain.stop(enemy)
	end
	return true
end

-- Penembak: diam membidik, berpindah tempat, atau mundur sambil tetap menghadap sasaran.
-- false = belum melihat sasaran: mendekat lewat jalur biasa.
local function handleGun(enemy: Enemy, target: Candidate, now: number): boolean
	local order = Shooter.think(enemy, target, now)
	if order.Kind == "Approach" then
		return false
	end
	local mind = enemy.Mind
	local goal = mind.Goal
	Facing.toward(enemy.Root, enemy.Humanoid, order.Face)
	if order.Kind == "Move" and goal and flatDistance(goal, enemy.Root.Position) > GOAL_REACH then
		moveTo(enemy, goal, walkSpeedOf(enemy) * Squad.pace(mind, now), now)
	elseif enemy.MoveGoal then
		LandBrain.stop(enemy)
	end
	return true
end

-- Satu keputusan AI. Sebelumnya: LandBrain.sense, lalu squad:Step.
function LandBrain.think(enemy: Enemy, squad: Squad.Squad, now: number)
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
		interrupt(enemy)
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
		interrupt(enemy)
	end
	if enemy.Returning then
		Facing.release(root, enemy.Humanoid)
		if flatDistance(position, enemy.Home) <= 3 then
			enemy.Returning = false
			enemy.MoveGoal = nil
		else
			local step = if route then Route.follow(route, position, enemy.Home, now) else nil
			moveTo(enemy, step or enemy.Home, walkSpeedOf(enemy), now)
			checkStuck(enemy, now)
			return
		end
	end

	local mind = enemy.Mind
	local target = chosenTarget(enemy)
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
		if target then
			Facing.toward(root, enemy.Humanoid, target.Root.Position)
		end
		if not heading then
			setAttacking(enemy, false)
		elseif now - attackStart >= enemy.Windup then
			local strike = findStrike(enemy, target, heading, definition.AttackRange + LandSpawn.AttackReachBonus)
			if strike then
				strike.Damage(math.max(1, math.round(definition.Damage * enemy.DamageScale)), enemy.Model)
			end
			setAttacking(enemy, false)
			enemy.NextAttack = squad:Finished(mind, definition.AttackCooldown / enemy.AttackSpeed, now)
		end
		return
	end

	if not target or mind.State == "Free" then
		Shooter.cancel(enemy, now)
	end
	if not heading then
		Facing.release(root, enemy.Humanoid)
		wander(enemy, now)
		checkStuck(enemy, now)
		return
	end

	local strike = if Shooter.busy(enemy) then nil else findStrike(enemy, target, heading, definition.AttackRange)
	-- Gerbang & benda misi boleh dipukul siapa saja; sasaran hidup hanya oleh pemegang giliran,
	-- atau penembak yang didekati (popor senjatanya).
	local gun = enemy.Gun
	local free = strike ~= nil and (strike.Barrier or mind.State == "Free" or gun ~= nil)
	if strike and (free or mind.Token) then
		mind.InReachAt = now
		local wait = if now < mind.AmbushUntil then SquadConfig.Ambush.CooldownSkip else 0
		if now >= enemy.NextAttack - wait then
			local baseWindup = definition.AttackWindup / enemy.AttackSpeed
			local windup = if free then baseWindup else Squad.strike(mind, position, baseWindup)
			if windup then
				LandBrain.stop(enemy)
				Facing.toward(root, enemy.Humanoid, strike.Position)
				startSwing(enemy, windup, now)
				return
			end
		end
		if free and (strike.Barrier or not gun) then
			LandBrain.stop(enemy)
			Facing.toward(root, enemy.Humanoid, strike.Position)
			return
		end
	end
	if gun and target and mind.State ~= "Free" then
		if handleGun(enemy, target, now) then
			checkStuck(enemy, now)
			return
		end
	elseif target and mind.State ~= "Free" and holdPlace(enemy, target, strike ~= nil, now) then
		checkStuck(enemy, now)
		return
	end
	Facing.release(root, enemy.Humanoid)
	moveTo(enemy, heading, walkSpeedOf(enemy), now)
	checkStuck(enemy, now)
end

return LandBrain
