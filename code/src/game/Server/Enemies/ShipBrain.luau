--!strict
-- ShipBrain: keputusan, navigasi, tembakan, dan gerak satu kapal yang dikemudikan AI. Kapal musuh memakai think();
-- armada kru (FleetService) memakai engage() & steer() langsung, sasarannya dipilih Fleet/TargetPicker.
-- Penghindar tabrakan prediktif: mensimulasikan kurva belok + posisi masa depan semua kapal (pemain, sekutu, musuh)
-- dan CPA (Closest Point of Approach) berbasis ukuran asli lambung, bias kanan (COLREGs), histeresis belok, dan
-- rem darurat bila jalur depan terpotong mendadak.
-- Haluan -Z; yaw 0 = menghadap -Z (kanan/starboard = yaw berkurang; sama dengan ShipSimulation).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemiesTypes = require(ReplicatedStorage.Shared.Config.EnemiesConfig)
local WaveMath = require(ReplicatedStorage.Shared.Ocean.WaveMath)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipHullCollision = require(ReplicatedStorage.GameShared.ShipHullCollision)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ShipHullDamage = require(script.Parent.Parent.World.ShipHullDamage)
local ShipPhysics = require(script.Parent.Parent.World.ShipPhysics)

local ShipSpawn = Config.Enemies.ShipSpawn
local CollisionConfig = Config.Ships.Collision
local WaveConfig = Config.Waves
local FortressAim = Config.Fortress.Aim
local HexRadius = Config.World.Map.HexRadius
local FloatOffset = Config.Ships.Physics.FloatOffset
local BallSpeed = Config.Combat.Cannonball.Speed

local random = Random.new()

local ShipBrain = {}

export type Rect = { Inverse: CFrame, HalfX: number, HalfZ: number, CenterX: number, CenterZ: number, Reach: number }

-- Kapal yang jalurnya diatur quest (EnemyShipService:SpawnStation): berlayar ke Points[1], lalu
-- berputar mengelilingi Points sambil menembaki titik yang dipilih Goal. Tidak pernah mengejar, tidur, atau muncul lagi.
export type Station = {
	Points: { Vector3 },
	Index: number, -- titik yang sedang dituju
	Arrived: boolean, -- sudah mencapai titik pertamanya
	Since: number, -- os.clock() saat mulai menuju titik itu
	Reach: number, -- titik dianggap tercapai sedekat ini (studs)
	ArriveReach: number, -- sama, untuk titik pertama: wajib lebih besar dari radius belok di SailSpeed
	SailSpeed: number, -- sebelum sampai di titik pertama
	PatrolSpeed: number,
	Guns: { Range: number, ArcDegrees: number, Reload: number, ShotInterval: number, Shots: number },
	Goal: (ship: Ship) -> Vector3?, -- sasaran peluru berikutnya; nil = tahan tembakan
	Fire: (origin: Vector3, goal: Vector3) -> (),
	OnSunk: () -> (),
}

export type Ship = {
	Id: string,
	Definition: EnemiesTypes.ShipEnemy,
	Model: Model,
	Hull: BasePart,
	Constraints: ShipPhysics.Constraints,
	HullDamage: ShipHullDamage.ShipHullDamage?, -- lubang visual di lambung kapal AI (tanpa DOT)
	MaxHealth: number,
	Health: number,
	Dead: boolean,
	Ally: boolean, -- kapal kru: boleh di semua layer yang terbuka
	Target: BasePart?, -- Hull yang dilawan; dipilih pemanggil sebelum think()
	Hunted: boolean, -- kapal musuh yang sedang diburu armada kru (kru AI boleh menembak lebih dulu)
	Test: boolean, -- kapal alat uji: boleh di layer mana pun, tidak muncul lagi
	Wave: boolean, -- kapal Aggressive Wave / Final Siege
	DamageScale: number, -- pengali damage peluru (mis. 0.8 bila Final Beacon menyala)
	TargetFortress: boolean,
	Retreating: boolean,
	Home: Vector3,
	Yaw: number,
	Speed: number,
	TargetYaw: number,
	TargetSpeed: number,
	BumpVelocity: Vector3, -- pantulan sesaat akibat tabrakan kapal (meluruh tiap frame)
	SepVelocity: Vector3, -- pemisah satu langkah agar tidak saling menembus
	AvoidSide: number, -- arah belok hindar terakhir (-1 kanan/starboard, +1 kiri/port, 0 lurus)
	Chasing: boolean,
	Orbit: number, -- arah memutari target (+1 / -1)
	Lane: number, -- indeks ChaseLanes selama mengejar
	Serial: number, -- pembeda bila dua kapal tepat bertumpuk
	Waypoint: Vector3?,
	WaypointTime: number,
	NextThink: number,
	ReloadAt: number,
	Muzzles: { [number]: { Vector3 } }, -- [1] kanan, [-1] kiri; posisi lokal Hull, haluan dulu
	Shot: number, -- peluru yang sudah lepas di salvo ini
	Asleep: boolean,
	Station: Station?,
}

export type Context = {
	Rects: { Rect },
	MaxLayer: number,
	Fortress: BasePart?,
	Ships: { Ship }, -- sekubu; saling menjauh & berbagi jalur
	Opponents: { BasePart }, -- Hull kapal lawan; dihindari dengan ukuran & kecepatan aslinya
	Fire: (origin: Vector3, velocity: Vector3, damage: number, shipId: string?) -> (),
}

type OtherShip = {
	Pos: Vector3,
	Vel: Vector3,
	Fwd: Vector3,
	Right: Vector3,
	HalfX: number,
	HalfZ: number,
	Radius: number,
}

local flat = Flat.vector
local serial = 0

local function forwardOf(yaw: number): Vector3
	return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
end

local function rightOf(forward: Vector3): Vector3
	return Vector3.new(-forward.Z, 0, forward.X)
end

local function yawOf(direction: Vector3): number
	return math.atan2(-direction.X, -direction.Z)
end

local function wrapAngle(angle: number): number
	return (angle + math.pi) % (2 * math.pi) - math.pi
end

local function moveToward(current: number, target: number, maxDelta: number): number
	if current < target then
		return math.min(current + maxDelta, target)
	end
	return math.max(current - maxDelta, target)
end

-- Moncong tiap sisi dari Attachment "Muzzle"; greybox: satu moncong di tengah lambung.
function ShipBrain.muzzlesOf(hull: BasePart): { [number]: { Vector3 } }
	local muzzles: { [number]: { Vector3 } } = { [1] = {}, [-1] = {} }
	for _, child in hull:GetChildren() do
		if child:IsA("Attachment") and child.Name == "Muzzle" then
			table.insert(muzzles[if child.Position.X >= 0 then 1 else -1], child.Position)
		end
	end
	for side, list in muzzles do
		if #list == 0 then
			table.insert(
				list,
				Vector3.new(side * (hull.Size.X / 2 + ShipSpawn.MuzzleOutset), ShipSpawn.MuzzleHeight, 0)
			)
		end
		table.sort(list, function(a, b)
			return a.Z < b.Z
		end)
	end
	return muzzles
end

-- Kapal diam dengan nilai awal; pemanggil mengubah yang perlu (Test, Wave, Ally, HullDamage, ...).
function ShipBrain.new(
	id: string,
	definition: EnemiesTypes.ShipEnemy,
	model: Model,
	hull: BasePart,
	constraints: ShipPhysics.Constraints,
	maxHealth: number,
	yaw: number
): Ship
	serial += 1
	return {
		Id = id,
		Definition = definition,
		Model = model,
		Hull = hull,
		Constraints = constraints,
		HullDamage = nil,
		MaxHealth = maxHealth,
		Health = maxHealth,
		Dead = false,
		Ally = false,
		Target = nil,
		Hunted = false,
		Test = false,
		Wave = false,
		DamageScale = 1,
		TargetFortress = false,
		Retreating = false,
		Home = flat(hull.Position),
		Yaw = yaw,
		Speed = 0,
		TargetYaw = yaw,
		TargetSpeed = 0,
		BumpVelocity = Vector3.zero,
		SepVelocity = Vector3.zero,
		AvoidSide = 0,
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
		Station = nil,
	}
end

-- Terapkan dorongan & pantulan hasil tabrakan dari ShipCollisionService ke kapal AI.
function ShipBrain.applyCollision(
	ship: Ship,
	contactPoint: Vector3,
	pushDir: Vector3,
	bounceSpeed: number,
	sepSpeed: number
)
	local sep = ship.SepVelocity + pushDir * sepSpeed
	if sep.Magnitude > CollisionConfig.MaxSeparationSpeed then
		sep = sep.Unit * CollisionConfig.MaxSeparationSpeed
	end
	ship.SepVelocity = sep

	if bounceSpeed > 0 then
		local body =
			ShipHullCollision.bodyFromHull(ship.Hull, ship.Yaw, forwardOf(ship.Yaw) * ship.Speed + ship.BumpVelocity)
		local speedLoss, yawKick = ShipHullCollision.impulseEffect(body, contactPoint, pushDir, bounceSpeed)
		ship.Speed = math.max(ship.Speed - speedLoss, 0)
		ship.Yaw = wrapAngle(ship.Yaw + yawKick * 0.25)
		local bump = ship.BumpVelocity + pushDir * bounceSpeed
		if bump.Magnitude > CollisionConfig.MaxBounceSpeed then
			bump = bump.Unit * CollisionConfig.MaxBounceSpeed
		end
		ship.BumpVelocity = bump
	end
end

local function extraClearance(ship: Ship): number
	return ship.Definition.ExtraClearance or 0
end

local function minLayerOf(ship: Ship): number
	return if ship.Test or ship.Wave or ship.Ally or ship.Station then 1 else ShipSpawn.MinLayer
end

-- Persegi daratan (beting bila ada) untuk pemeriksaan titik murah tanpa query fisika.
function ShipBrain.rectOf(landmass: Model): Rect?
	local part = landmass:FindFirstChild("Shoal") or landmass:FindFirstChild("Ground")
	if not part or not part:IsA("BasePart") then
		return nil
	end
	return {
		Inverse = part.CFrame:Inverse(),
		HalfX = part.Size.X / 2,
		HalfZ = part.Size.Z / 2,
		CenterX = part.Position.X,
		CenterZ = part.Position.Z,
		Reach = math.sqrt(part.Size.X ^ 2 + part.Size.Z ^ 2) / 2,
	}
end

function ShipBrain.onLand(rects: { Rect }, point: Vector3, clearance: number): boolean
	for _, rect in rects do
		local reach = rect.Reach + clearance
		if math.abs(point.X - rect.CenterX) <= reach and math.abs(point.Z - rect.CenterZ) <= reach then
			local localPoint = rect.Inverse * point
			if
				math.abs(localPoint.X) <= rect.HalfX + clearance
				and math.abs(localPoint.Z) <= rect.HalfZ + clearance
			then
				return true
			end
		end
	end
	return false
end

-- ===== Penghindar Tabrakan Prediktif (CPA + Kurva Belok + COLREGs) =====

local function collectOthers(context: Context, ship: Ship, position: Vector3, maxRange: number): { OtherShip }
	local seen: { [BasePart]: boolean } = { [ship.Hull] = true }
	local list: { OtherShip } = {}

	local function add(hull: BasePart, yawOverride: number?, velOverride: Vector3?)
		if seen[hull] or not hull.Parent then
			return
		end
		seen[hull] = true
		local pos = flat(hull.Position)
		local halfX, halfZ, radius = ShipHullCollision.dimensions(hull)
		if (pos - position).Magnitude > maxRange + radius then
			return
		end
		local fwd: Vector3
		if yawOverride ~= nil then
			fwd = forwardOf(yawOverride)
		else
			fwd = Flat.unit(hull.CFrame.LookVector)
		end
		local vel = if velOverride then flat(velOverride) else flat(hull.AssemblyLinearVelocity)
		table.insert(list, {
			Pos = pos,
			Vel = vel,
			Fwd = fwd,
			Right = rightOf(fwd),
			HalfX = halfX,
			HalfZ = halfZ,
			Radius = radius,
		})
	end

	for _, other in context.Ships do
		if other ~= ship and not other.Dead then
			add(other.Hull, other.Yaw, forwardOf(other.Yaw) * other.Speed + other.BumpVelocity)
		end
	end
	for _, otherHull in context.Opponents do
		add(otherHull)
	end
	return list
end

-- Celah bersih antara tepi lambung kita dan kapal lain sepanjang garis hubung pusat keduanya (< 0 = tumpang tindih).
local function hullGap(
	posA: Vector3,
	fwdA: Vector3,
	rightA: Vector3,
	halfXA: number,
	halfZA: number,
	posB: Vector3,
	other: OtherShip
): number
	local dx = posA.X - posB.X
	local dz = posA.Z - posB.Z
	local dist = math.sqrt(dx * dx + dz * dz)
	if dist < 1e-3 then
		return -(halfXA + other.HalfX)
	end
	local ux, uz = dx / dist, dz / dist
	local extA = math.abs(ux * rightA.X + uz * rightA.Z) * halfXA + math.abs(ux * fwdA.X + uz * fwdA.Z) * halfZA
	local extB = math.abs(ux * other.Right.X + uz * other.Right.Z) * other.HalfX
		+ math.abs(ux * other.Fwd.X + uz * other.Fwd.Z) * other.HalfZ
	return dist - (extA + extB)
end

local function landClear(context: Context, ship: Ship, point: Vector3, clearance: number): boolean
	local layer = HexGrid.layerAt(point.X, point.Z, HexRadius)
	if layer < minLayerOf(ship) or (layer > context.MaxLayer and not ship.Retreating and not ship.Station) then
		return false
	end
	return not ShipBrain.onLand(context.Rects, point, clearance + extraClearance(ship))
end

-- Nilai ongkos satu kandidat (arah tujuan + kecepatan) dengan mensimulasikan kurva belok & CPA terhadap semua kapal.
local function scoreCandidate(
	context: Context,
	ship: Ship,
	others: { OtherShip },
	ourHalfX: number,
	ourHalfZ: number,
	position: Vector3,
	candYaw: number,
	candSpeed: number,
	degOffset: number,
	lookahead: number,
	speedPenalty: number
): (number, number)
	local turnSpeed = ship.Definition.TurnSpeed
	local safetyGap = ShipSpawn.AvoidHullMargin
	local timeScale = lookahead / math.max(ShipSpawn.AvoidTimeSteps[#ShipSpawn.AvoidTimeSteps], 1)

	-- Ongkos dasar: penyimpangan arah + sedikit penalti bila harus melambat + bias kanan (COLREGs) + histeresis belok.
	local cost = (math.abs(degOffset) / 180) * ShipSpawn.AvoidHeadingWeight + speedPenalty
	if degOffset < 0 then
		cost -= ShipSpawn.AvoidStarboardBias
	end
	if ship.AvoidSide ~= 0 and degOffset * ship.AvoidSide > 0 then
		cost -= ShipSpawn.AvoidHysteresisBonus
	end

	-- 1) Simulasi kurva belok kita di beberapa titik waktu ke depan.
	local simPos = position
	local simYaw = ship.Yaw
	local simSpeed = ship.Speed
	local prevT = 0
	local shipDanger = 0
	for _, rawT in ShipSpawn.AvoidTimeSteps do
		local t = rawT * timeScale
		local dt = t - prevT
		prevT = t
		local diff = wrapAngle(candYaw - simYaw)
		local maxTurn = turnSpeed * dt
		simYaw = wrapAngle(simYaw + math.clamp(diff, -maxTurn, maxTurn))
		simSpeed = moveToward(simSpeed, candSpeed, ShipSpawn.Acceleration * dt)
		local simFwd = forwardOf(simYaw)
		local simRight = rightOf(simFwd)
		simPos += simFwd * (simSpeed * dt)

		if not landClear(context, ship, simPos, ShipSpawn.LandClearance) then
			cost += ShipSpawn.AvoidLandWeight * (1 + 1 / math.max(t, 0.5))
		end

		for _, other in others do
			local otherPos = other.Pos + other.Vel * t
			local gap = hullGap(simPos, simFwd, simRight, ourHalfX, ourHalfZ, otherPos, other)
			if gap < safetyGap then
				local threat = (safetyGap - gap) / safetyGap
				local urgency = 1 + 1.5 / math.max(t, 0.4)
				local penalty = threat * threat * urgency * ShipSpawn.AvoidDangerWeight
				shipDanger += penalty
			end
		end
	end

	-- 2) Uji analitik CPA (Closest Point of Approach) agar kapal cepat yang melintang tidak lolos di antara langkah waktu.
	local candFwd = forwardOf(candYaw)
	local candRight = rightOf(candFwd)
	local candVel = candFwd * candSpeed
	for _, other in others do
		local relPos = other.Pos - position
		local relVel = other.Vel - candVel
		local relSpeedSq = relVel:Dot(relVel)
		if relSpeedSq > 1 then
			local tCpa = math.clamp(-relPos:Dot(relVel) / relSpeedSq, 0, lookahead)
			if tCpa > 0.05 then
				local ourCpa = position + candVel * tCpa
				local otherCpa = other.Pos + other.Vel * tCpa
				local gap = hullGap(ourCpa, candFwd, candRight, ourHalfX, ourHalfZ, otherCpa, other)
				if gap < safetyGap then
					local threat = (safetyGap - gap) / safetyGap
					local urgency = 1 + 1.2 / math.max(tCpa, 0.4)
					shipDanger += threat * threat * urgency * ShipSpawn.AvoidDangerWeight * 0.75
				end
			end
		end
	end

	return cost + shipDanger, shipDanger
end

-- Apakah haluan sekarang akan menabrak kapal lain dalam waktu dekat? (pemicu rem darurat).
local function bowBlockedSoon(
	position: Vector3,
	yaw: number,
	speed: number,
	ourHalfX: number,
	ourHalfZ: number,
	others: { OtherShip }
): boolean
	if speed < 4 then
		return false
	end
	local fwd = forwardOf(yaw)
	local right = rightOf(fwd)
	local vel = fwd * speed
	local emergencyT = ShipSpawn.AvoidEmergencyTime
	local emergencyMargin = ShipSpawn.AvoidEmergencyMargin
	for _, other in others do
		local relPos = other.Pos - position
		-- Hanya kapal di depan/sisi depan haluan.
		if relPos:Dot(fwd) > -ourHalfZ then
			local relVel = other.Vel - vel
			local closing = -(relPos:Dot(relVel))
			if closing > 0 then
				local relSpeedSq = relVel:Dot(relVel)
				local tCpa = math.clamp(closing / math.max(relSpeedSq, 1), 0, emergencyT)
				local gap =
					hullGap(position + vel * tCpa, fwd, right, ourHalfX, ourHalfZ, other.Pos + other.Vel * tCpa, other)
				if gap < emergencyMargin then
					return true
				end
			end
		end
	end
	return false
end

-- Dorongan halus menjauhi kapal yang sudah sangat dekat di samping/belakang.
local function closeSeparation(ship: Ship, others: { OtherShip }, position: Vector3, ourHalfZ: number): Vector3
	local push = Vector3.zero
	local fwd = forwardOf(ship.Yaw)
	local right = rightOf(fwd)
	for _, other in others do
		local away = position - other.Pos
		local dist = away.Magnitude
		local radius = ourHalfZ + other.HalfZ + ShipSpawn.AvoidHullMargin * 2
		if dist < radius then
			local closeness = 1 - dist / radius
			local dir: Vector3
			if dist > 1 then
				dir = away.Unit
				if dir:Dot(fwd) < -0.5 then
					dir = Flat.unit(dir + right * ShipSpawn.SeparationSidestep, right)
				end
			else
				dir = right * (if ship.Serial % 2 == 0 then 1 else -1)
			end
			push += dir * closeness
		end
	end
	return push * ShipSpawn.SeparationWeight
end

-- Titik bebas daratan & kapal untuk pemilihan waypoint patroli.
local function isFreePoint(context: Context, ship: Ship, point: Vector3): boolean
	if not landClear(context, ship, point, ShipSpawn.LandClearance) then
		return false
	end
	for _, other in context.Opponents do
		if flat(point - other.Position).Magnitude < ShipSpawn.AvoidShipRadius + extraClearance(ship) then
			return false
		end
	end
	for _, other in context.Ships do
		if
			other ~= ship
			and not other.Dead
			and flat(point - other.Hull.Position).Magnitude
				< ShipSpawn.AvoidShipRadius + extraClearance(ship) + extraClearance(other)
		then
			return false
		end
	end
	return true
end

-- Arah memutar sama dengan pengejar lain supaya tidak berpapasan, di jalur yang paling sepi.
local function joinChase(context: Context, ship: Ship, orbit: number)
	local load = table.create(#ShipSpawn.ChaseLanes, 0)
	ship.Orbit = orbit
	for _, other in context.Ships do
		if other ~= ship and other.Chasing and not other.Dead and other.Target == ship.Target then
			ship.Orbit = other.Orbit
			load[other.Lane] += 1
		end
	end
	ship.Lane = 1
	for lane, count in load do
		if count < load[ship.Lane] then
			ship.Lane = lane
		end
	end
end

local function pickWaypoint(context: Context, ship: Ship, now: number)
	local radius = Config.World.Map.HexRadius * ShipSpawn.PatrolRadiusRatio
	for _ = 1, 5 do
		local angle = random:NextNumber(0, 2 * math.pi)
		local point = ship.Home + Vector3.new(math.cos(angle), 0, math.sin(angle)) * random:NextNumber(0.3, 1) * radius
		if isFreePoint(context, ship, point) then
			ship.Waypoint = point
			ship.WaypointTime = now
			return
		end
	end
	ship.Waypoint = ship.Home
	ship.WaypointTime = now
end

-- Titik yang dikejar & dibidik. Fortress besar, jadi dipakai tepi yang paling dekat dengan kapal ini.
local function aimPoint(ship: Ship, target: BasePart): Vector3
	if not ship.TargetFortress then
		return target.Position
	end
	local castle = target.CFrame * CFrame.new(FortressAim.Center)
	local point = castle:PointToObjectSpace(ship.Hull.Position)
	local x, z = FortressAim.HalfX, FortressAim.HalfZ
	return castle
		* Vector3.new(math.clamp(point.X, -x, x), target.Size.Y / 2 + FortressAim.Height, math.clamp(point.Z, -z, z))
end

local function aimAndFire(context: Context, ship: Ship, target: BasePart, now: number)
	if now < ship.ReloadAt then
		return
	end
	local definition = ship.Definition
	local hull = ship.Hull
	local goal = aimPoint(ship, target)
	local toTarget = flat(goal - hull.Position)
	local distance = toTarget.Magnitude
	if distance > definition.FireRange or distance < 1 then
		return
	end
	local right = hull.CFrame.RightVector
	local side = if toTarget:Dot(flat(right)) >= 0 then 1 else -1
	local sideVector = flat(right) * side
	if sideVector.Magnitude < 0.01 then
		return
	end
	local cosine = math.clamp(toTarget.Unit:Dot(sideVector.Unit), -1, 1)
	if math.deg(math.acos(cosine)) > definition.FireArcDegrees then
		return
	end

	-- Salvo: satu peluru per keputusan, bergiliran dari haluan ke buritan; isi ulang setelah moncong terakhir.
	local muzzles = ship.Muzzles[side]
	ship.Shot = math.min(ship.Shot + 1, #muzzles)
	local origin = hull.CFrame:PointToWorldSpace(muzzles[ship.Shot])
	local flightTime = flat(goal - origin).Magnitude / BallSpeed
	local velocity = flat(target.AssemblyLinearVelocity)
	local angle = random:NextNumber(0, 2 * math.pi)
	local scatter = definition.Spread * math.sqrt(random:NextNumber())
	local aim = goal + velocity * flightTime + Vector3.new(math.cos(angle) * scatter, 0, math.sin(angle) * scatter)
	local damage = math.max(1, math.round(definition.Damage * ship.DamageScale))
	context.Fire(origin, Ballistics.solve(origin, aim), damage, ship.Id)
	if ship.Shot < #muzzles then
		ship.ReloadAt = now + (definition.SalvoInterval or 0)
	else
		ship.Shot = 0
		ship.ReloadAt = now + definition.ReloadTime
	end
end

-- Berhenti total (dibekukan / jauh dari kapal pemain).
function ShipBrain.sleep(ship: Ship)
	ship.Asleep = true
	ship.TargetSpeed = 0
	ship.Chasing = false
end

-- Mulai mengejar bila belum: pilih arah putar & jalur, dan tunda tembakan pertama.
local function beginChase(ship: Ship, context: Context, goal: Vector3, now: number)
	local forward = forwardOf(ship.Yaw)
	local radial = Flat.unit(flat(ship.Hull.Position) - flat(goal), forward)
	local tangent = Vector3.new(-radial.Z, 0, radial.X)
	joinChase(context, ship, if tangent:Dot(forward) >= 0 then 1 else -1)
	ship.Chasing = true
	ship.ReloadAt =
		math.max(ship.ReloadAt, now + random:NextNumber(ShipSpawn.FirstShotDelay.Min, ShipSpawn.FirstShotDelay.Max))
end

-- Berlayar memutari `target` di jarak PreferredRange + jalurnya sambil menembak. Hasil = arah & kecepatan untuk steer().
function ShipBrain.engage(ship: Ship, context: Context, target: BasePart, now: number): (Vector3, number)
	local definition = ship.Definition
	local goal = aimPoint(ship, target)
	if not ship.Chasing then
		beginChase(ship, context, goal, now)
	end
	local position = flat(ship.Hull.Position)
	local offset = flat(position - goal)
	local distance = offset.Magnitude
	local radial = if distance > 0.1 then offset.Unit else -forwardOf(ship.Yaw)
	local tangent = Vector3.new(-radial.Z, 0, radial.X) * ship.Orbit

	local ourHalfX, ourHalfZ = ShipHullCollision.dimensions(ship.Hull)
	local _, targetHalfZ = ShipHullCollision.dimensions(target)
	local minOrbit = ourHalfX + targetHalfZ + ShipSpawn.AvoidHullMargin * 2.2
	local laneOffset = (ShipSpawn.ChaseLanes[ship.Lane] or 0) + extraClearance(ship) * 0.6
	local range = math.max(definition.PreferredRange, minOrbit) + laneOffset

	local pull = math.clamp((distance - range) / (range * 0.5), -1, 1.5)
	local targetSpeed = flat(target.AssemblyLinearVelocity).Magnitude
	local speed = if distance > range * 1.4
		then definition.ChaseSpeed
		else math.clamp(targetSpeed + 3, definition.PatrolSpeed, definition.ChaseSpeed)

	-- Jaga jarak iring dengan rekan di jalur orbit yang sama agar tidak menabrak buritan teman.
	local followGap = ShipSpawn.OrbitFollowGap + ourHalfZ
	for _, other in context.Ships do
		if
			other ~= ship
			and not other.Dead
			and other.Chasing
			and other.Target == target
			and other.Lane == ship.Lane
		then
			local delta = flat(other.Hull.Position) - position
			local ahead = delta:Dot(tangent)
			if ahead > 0 and ahead < followGap and math.abs(delta:Dot(radial)) < 40 then
				speed = math.min(speed, math.max(other.Speed * 0.65, definition.PatrolSpeed * 0.5))
				pull -= 0.45 -- sedikit melebar keluar agar tidak menempel
			end
		end
	end

	aimAndFire(context, ship, target, now)
	return tangent - radial * pull, speed
end

-- Isi TargetYaw & TargetSpeed menuju `desired`, sambil memprediksi & menghindari daratan dan semua kapal.
function ShipBrain.steer(ship: Ship, context: Context, desired: Vector3, speed: number)
	local position = flat(ship.Hull.Position)
	local ourHalfX, ourHalfZ = ShipHullCollision.dimensions(ship.Hull)
	local lookahead = ShipSpawn.AvoidLookahead
		+ (if ship.Definition.TurnSpeed < 0.45 then ShipSpawn.AvoidLargeShipBonus else 0)
	local maxRange = math.max(speed, ship.Speed, 30) * lookahead + ourHalfZ * 2 + 80
	local others = collectOthers(context, ship, position, maxRange)

	local wanted = Flat.unit(desired, forwardOf(ship.Yaw))
	local push = closeSeparation(ship, others, position, ourHalfZ)
	local combined = Flat.unit(wanted + push, wanted)
	local baseYaw = yawOf(combined)

	local bestYaw = baseYaw
	local bestSpeed = speed
	local bestDeg = 0
	local bestCost = math.huge
	local bestDanger = math.huge

	for _, deg in ShipSpawn.AvoidHeadingDegrees do
		local candYaw = wrapAngle(baseYaw + math.rad(deg))
		local cost, danger =
			scoreCandidate(context, ship, others, ourHalfX, ourHalfZ, position, candYaw, speed, deg, lookahead, 0)
		if cost < bestCost then
			bestCost, bestDanger, bestYaw, bestSpeed, bestDeg = cost, danger, candYaw, speed, deg
		end
	end

	-- Bila jalur kecepatan penuh masih rawan tabrakan, coba juga kecepatan pelan & rem darurat.
	if bestDanger > 0.25 and speed > 4 then
		local slowOptions = {
			{ Speed = speed * ShipSpawn.AvoidSlowSpeedRatio, Penalty = 0.28 },
			{ Speed = speed * ShipSpawn.AvoidBrakeSpeedRatio, Penalty = 0.55 },
		}
		for _, option in slowOptions do
			for _, deg in ShipSpawn.AvoidHeadingDegrees do
				local candYaw = wrapAngle(baseYaw + math.rad(deg))
				local cost, danger = scoreCandidate(
					context,
					ship,
					others,
					ourHalfX,
					ourHalfZ,
					position,
					candYaw,
					option.Speed,
					deg,
					lookahead,
					option.Penalty
				)
				if cost < bestCost then
					bestCost, bestDanger, bestYaw, bestSpeed, bestDeg = cost, danger, candYaw, option.Speed, deg
				end
			end
		end
	end

	if math.abs(bestDeg) >= 15 then
		ship.AvoidSide = if bestDeg < 0 then -1 else 1
	else
		ship.AvoidSide = 0
	end

	-- Rem darurat bila ada kapal yang saat ini memotong persis di depan haluan.
	if bowBlockedSoon(position, ship.Yaw, math.max(ship.Speed, bestSpeed), ourHalfX, ourHalfZ, others) then
		bestSpeed = math.min(bestSpeed, speed * ShipSpawn.AvoidBrakeSpeedRatio)
	end

	-- Saat kapal kita (Flagship / sekutu) bertarung & perlu belok tajam, kurangi kecepatan agar radius belok mengecil
	-- dan tidak kalah manuver (MinTurnMultiplier kapal pemain lebih tinggi di kecepatan rendah).
	if ship.Ally and ship.Chasing and bestSpeed > 4 then
		local turnErr = math.abs(wrapAngle(bestYaw - ship.Yaw))
		local slowStart = math.rad(20)
		if turnErr > slowStart then
			local factor = math.clamp(1 - (turnErr - slowStart) / math.rad(75), 0.25, 1)
			bestSpeed *= factor
		end
	end

	ship.TargetYaw = bestYaw
	ship.TargetSpeed = bestSpeed
end

-- Tembakan kapal Station: salvo bergiliran di sisi lambung yang menghadap sasaran.
local function fireStation(ship: Ship, station: Station, now: number)
	if now < ship.ReloadAt then
		return
	end
	local goal = station.Goal(ship)
	if not goal then
		return
	end
	local guns = station.Guns
	local hull = ship.Hull
	local offset = flat(goal - hull.Position)
	local right = Flat.unit(hull.CFrame.RightVector, rightOf(forwardOf(ship.Yaw)))
	local side = if offset:Dot(right) >= 0 then 1 else -1
	if offset.Magnitude < 1 or offset.Magnitude > guns.Range then
		return
	end
	if math.deg(math.acos(math.clamp(offset.Unit:Dot(right) * side, -1, 1))) > guns.ArcDegrees then
		return
	end
	local muzzles = ship.Muzzles[side]
	ship.Shot = math.min(ship.Shot + 1, guns.Shots)
	local muzzle = muzzles[math.floor((ship.Shot - 1) * #muzzles / guns.Shots) + 1]
	station.Fire(hull.CFrame:PointToWorldSpace(muzzle), goal)
	if ship.Shot < guns.Shots then
		ship.ReloadAt = now + guns.ShotInterval
	else
		ship.Shot = 0
		ship.ReloadAt = now + guns.Reload
	end
end

-- Satu keputusan kapal Station (pengganti think).
function ShipBrain.patrolStation(ship: Ship, station: Station, context: Context, now: number)
	ship.Asleep = false
	local position = flat(ship.Hull.Position)
	local reach = if station.Arrived then station.Reach else station.ArriveReach
	if flat(station.Points[station.Index] - position).Magnitude <= reach then
		station.Index = station.Index % #station.Points + 1
		station.Since = now
		station.Arrived = true
	end
	local speed = if station.Arrived then station.PatrolSpeed else station.SailSpeed
	ShipBrain.steer(ship, context, flat(station.Points[station.Index] - position), speed)
	fireStation(ship, station, now)
end

-- Satu keputusan AI kapal musuh.
function ShipBrain.think(ship: Ship, context: Context, now: number)
	ship.Asleep = false
	local definition = ship.Definition
	local hull = ship.Hull
	local position = flat(hull.Position)
	local target = if ship.TargetFortress then context.Fortress else ship.Target
	local goal = if target then aimPoint(ship, target) else hull.Position
	local distance = if target then flat(goal - position).Magnitude else math.huge
	local targetAllowed = target ~= nil
		and not ship.Retreating
		and (ship.TargetFortress or HexGrid.layerAt(goal.X, goal.Z, HexRadius) >= minLayerOf(ship))

	local relentless = ship.Wave and ship.TargetFortress
	if ship.Chasing then
		if not targetAllowed or (not relentless and distance > definition.LoseRange) then
			ship.Chasing = false
			ship.Waypoint = nil
		end
	elseif targetAllowed and (relentless or distance <= definition.DetectRange) then
		beginChase(ship, context, goal, now)
	end

	-- Di luar batas layer (terdorong): pulang ke titik asal.
	local layer = HexGrid.layerAt(position.X, position.Z, HexRadius)
	local outside = not relentless and (layer < minLayerOf(ship) or layer > context.MaxLayer)

	local desired: Vector3
	local speed: number
	if ship.Retreating then
		desired = position
		speed = definition.ChaseSpeed
	elseif outside then
		desired = flat(ship.Home - position)
		speed = definition.PatrolSpeed
	elseif ship.Chasing and target then
		desired, speed = ShipBrain.engage(ship, context, target, now)
	else
		local waypoint = ship.Waypoint
		if
			not waypoint
			or flat(waypoint - position).Magnitude < ShipSpawn.WaypointReach
			or now - ship.WaypointTime > ShipSpawn.WaypointTimeout
		then
			pickWaypoint(context, ship, now)
			waypoint = ship.Waypoint :: Vector3
		end
		desired = flat(waypoint - position)
		speed = definition.PatrolSpeed
	end

	ShipBrain.steer(ship, context, desired, speed)
end

-- Gerak tiap frame: yaw & kecepatan mendekati target, pantulan tabrakan meluruh, apung mengikuti ombak.
function ShipBrain.move(ship: Ship, dt: number)
	local definition = ship.Definition
	local hull = ship.Hull
	local constraints = ship.Constraints

	local difference = wrapAngle(ship.TargetYaw - ship.Yaw)
	local maxTurn = definition.TurnSpeed * dt
	ship.Yaw = wrapAngle(ship.Yaw + math.clamp(difference, -maxTurn, maxTurn))
	ship.Speed = moveToward(ship.Speed, ship.TargetSpeed, ShipSpawn.Acceleration * dt)

	local decay = math.exp(-CollisionConfig.BumpDecay * dt)
	ship.BumpVelocity *= decay
	if ship.BumpVelocity.Magnitude < 0.05 then
		ship.BumpVelocity = Vector3.zero
	end

	local forward = forwardOf(ship.Yaw)
	local velocity = forward * ship.Speed + ship.BumpVelocity + ship.SepVelocity
	ship.SepVelocity = Vector3.zero

	local right = rightOf(forward)
	local buoyancy = WaveConfig.Buoyancy
	local now = time()
	local intensity = WaveMath.getIntensity()
	local position = hull.Position
	local lengthSample = hull.Size.Z * buoyancy.SampleLengthRatio
	local widthSample = hull.Size.X * buoyancy.SampleWidthRatio
	local bow =
		WaveMath.getHeight(position.X + forward.X * lengthSample, position.Z + forward.Z * lengthSample, now, intensity)
	local stern =
		WaveMath.getHeight(position.X - forward.X * lengthSample, position.Z - forward.Z * lengthSample, now, intensity)
	local starboard =
		WaveMath.getHeight(position.X + right.X * widthSample, position.Z + right.Z * widthSample, now, intensity)
	local port =
		WaveMath.getHeight(position.X - right.X * widthSample, position.Z - right.Z * widthSample, now, intensity)

	local pitchLimit = math.rad(buoyancy.MaxPitchDegrees)
	local rollLimit = math.rad(buoyancy.MaxRollDegrees)
	local scale = ShipSpawn.PitchRollScale
	local pitch =
		math.clamp(math.atan2(bow - stern, lengthSample * 2) * buoyancy.PitchScale * scale, -pitchLimit, pitchLimit)
	local roll =
		math.clamp(math.atan2(starboard - port, widthSample * 2) * buoyancy.RollScale * scale, -rollLimit, rollLimit)

	constraints.Float.Position = Vector3.new(0, (bow + stern + starboard + port) * 0.25 + FloatOffset, 0)
	constraints.Orientation.CFrame = CFrame.Angles(0, ship.Yaw, 0) * CFrame.Angles(pitch, 0, roll)
	constraints.Velocity.PlaneVelocity = Vector2.new(velocity.X, velocity.Z)
end

return ShipBrain
