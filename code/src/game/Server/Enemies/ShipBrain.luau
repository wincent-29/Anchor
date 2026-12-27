--!strict
-- ShipBrain: keputusan, navigasi, tembakan, dan gerak satu kapal yang dikemudikan AI. Kapal musuh memakai think();
-- armada kru (FleetService) memakai engage() & steer() langsung, sasarannya dipilih Fleet/TargetPicker.
-- Patroli keliling titik asal -> Target dalam DetectRange (dan di layer >= MinLayer) -> kejar & berlayar sejajar
-- di sekitar PreferredRange -> tembak dari sisi lambung. Tidak pernah masuk layer < MinLayer, menghindari daratan
-- (Part "Shoal"/"Ground" pulau) dan kapal lain lewat pemilih arah bebas rintangan (AvoidAnglesDegrees).
-- Antar kapal musuh: pengejar memutar searah di jalur berbeda (ChaseLanes) dan saling menjauh (separation), karena
-- part mereka tidak bertabrakan dan tanpa ini semua berakhir di titik yang sama.
-- Kapal Aggressive Wave (Wave = true): langsung mengejar sejauh apa pun, boleh masuk Layer 1, bisa diarahkan ke
-- Fortress (TargetFortress), dan mundur menjauhi pusat peta (Retreating).
-- Haluan -Z; yaw 0 = menghadap -Z (sama dengan ShipSimulation).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemiesTypes = require(ReplicatedStorage.Shared.Config.EnemiesConfig)
local WaveMath = require(ReplicatedStorage.Shared.Ocean.WaveMath)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ShipPhysics = require(script.Parent.Parent.World.ShipPhysics)

local ShipSpawn = Config.Enemies.ShipSpawn
local WaveConfig = Config.Waves
local FortressAim = Config.Fortress.Aim
local HexRadius = Config.World.Map.HexRadius
local FloatOffset = Config.Ships.Physics.FloatOffset
local BallSpeed = Config.Combat.Cannonball.Speed

local random = Random.new()

local ShipBrain = {}

export type Rect = { Inverse: CFrame, HalfX: number, HalfZ: number, CenterX: number, CenterZ: number, Reach: number }

export type Ship = {
	Id: string,
	Definition: EnemiesTypes.ShipEnemy,
	Model: Model,
	Hull: BasePart,
	Constraints: ShipPhysics.Constraints,
	MaxHealth: number,
	Health: number,
	Dead: boolean,
	Ally: boolean, -- kapal kru: boleh di semua layer yang terbuka
	Target: BasePart?, -- Hull yang dilawan; dipilih pemanggil sebelum think()
	Hunted: boolean, -- kapal musuh yang sedang diburu armada kru (kru AI boleh menembak lebih dulu)
	Test: boolean, -- kapal alat uji: boleh di layer mana pun, tidak muncul lagi
	Wave: boolean, -- kapal Aggressive Wave (dikelola AggressiveWaveService)
	TargetFortress: boolean,
	Retreating: boolean,
	Home: Vector3,
	Yaw: number,
	Speed: number,
	TargetYaw: number,
	TargetSpeed: number,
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
}

export type Context = {
	Rects: { Rect },
	MaxLayer: number,
	Fortress: BasePart?,
	Ships: { Ship }, -- sekubu; saling menjauh & berbagi jalur
	Opponents: { BasePart }, -- Hull kapal lawan; tidak ditabrak
	Fire: (origin: Vector3, velocity: Vector3, damage: number) -> (),
}

local flat = Flat.vector
local serial = 0

local function forwardOf(yaw: number): Vector3
	return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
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

-- Kapal diam dengan nilai awal; pemanggil mengubah yang perlu (Test, Wave, Ally, ...).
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
		MaxHealth = maxHealth,
		Health = maxHealth,
		Dead = false,
		Ally = false,
		Target = nil,
		Hunted = false,
		Test = false,
		Wave = false,
		TargetFortress = false,
		Retreating = false,
		Home = flat(hull.Position),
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
end

local function extraClearance(ship: Ship): number
	return ship.Definition.ExtraClearance or 0
end

local function minLayerOf(ship: Ship): number
	return if ship.Test or ship.Wave or ship.Ally then 1 else ShipSpawn.MinLayer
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

-- Titik layak dilayari: layer di dalam batas, bukan daratan, tidak menuju kapal lain. Kapal yang mundur boleh masuk
-- kabut layer terkunci; di sanalah ia menghilang.
local function isFree(context: Context, ship: Ship, point: Vector3, clearance: number): boolean
	local layer = HexGrid.layerAt(point.X, point.Z, HexRadius)
	if layer < minLayerOf(ship) or (layer > context.MaxLayer and not ship.Retreating) then
		return false
	end
	if ShipBrain.onLand(context.Rects, point, clearance + extraClearance(ship)) then
		return false
	end
	local position = ship.Hull.Position
	local function crowded(other: BasePart, extra: number): boolean
		local distance = flat(point - other.Position).Magnitude
		return distance < ShipSpawn.AvoidShipRadius + extraClearance(ship) + extra
			and distance < flat(position - other.Position).Magnitude
	end
	for _, other in context.Opponents do
		if crowded(other, 0) then
			return false
		end
	end
	for _, other in context.Ships do
		if other ~= ship and not other.Dead and crowded(other.Hull, extraClearance(other)) then
			return false
		end
	end
	return true
end

-- Arah terdekat dari `desired` yang bebas rintangan di semua titik periksa. Tidak ada = putar balik pelan.
local function chooseDirection(context: Context, ship: Ship, desired: Vector3): (Vector3, boolean)
	local position = ship.Hull.Position
	for _, degrees in ShipSpawn.AvoidAnglesDegrees do
		local candidate = CFrame.Angles(0, math.rad(degrees), 0):VectorToWorldSpace(desired)
		local free = true
		for _, distance in ShipSpawn.ProbeDistances do
			if not isFree(context, ship, position + candidate * distance, ShipSpawn.LandClearance) then
				free = false
				break
			end
		end
		if free then
			return candidate, true
		end
	end
	return -desired, false
end

-- Dorongan menjauhi kapal musuh lain + pengali kecepatan (melambat bila ada kapal dekat di depan).
local function separation(context: Context, ship: Ship): (Vector3, number)
	local push = Vector3.zero
	local slow = 1
	local position = flat(ship.Hull.Position)
	local forward = forwardOf(ship.Yaw)
	local right = Vector3.new(-forward.Z, 0, forward.X)
	for _, other in context.Ships do
		if other == ship or other.Dead then
			continue
		end
		local away = position - flat(other.Hull.Position)
		local distance = away.Magnitude
		local radius = ShipSpawn.SeparationRadius + extraClearance(ship) + extraClearance(other)
		if distance >= radius then
			continue
		end
		local closeness = 1 - distance / radius
		local behind: boolean
		if distance > 1 then
			away = away.Unit
			behind = away:Dot(forward) < -0.5
			if behind then
				away += right * ShipSpawn.SeparationSidestep
			end
		else
			behind = ship.Serial > other.Serial
			away = right * (if behind then 1 else -1)
		end
		push += away * closeness
		if behind then
			slow = math.min(slow, math.max(1 - closeness, ShipSpawn.SeparationMinSpeed))
		end
	end
	return push * ShipSpawn.SeparationWeight, slow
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
		if isFree(context, ship, point, ShipSpawn.LandClearance) then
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
	context.Fire(origin, Ballistics.solve(origin, aim), definition.Damage)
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
	local range = definition.PreferredRange + ShipSpawn.ChaseLanes[ship.Lane]
	local pull = math.clamp((distance - range) / (range * 0.5), -1, 1.5)
	local targetSpeed = flat(target.AssemblyLinearVelocity).Magnitude
	local speed = if distance > range * 1.4
		then definition.ChaseSpeed
		else math.clamp(targetSpeed + 3, definition.PatrolSpeed, definition.ChaseSpeed)
	aimAndFire(context, ship, target, now)
	return tangent - radial * pull, speed
end

-- Isi TargetYaw & TargetSpeed menuju `desired`, sambil menghindari daratan dan kapal lain.
function ShipBrain.steer(ship: Ship, context: Context, desired: Vector3, speed: number)
	local wanted = Flat.unit(desired, forwardOf(ship.Yaw))
	local push, slow = separation(context, ship)
	local direction, found = chooseDirection(context, ship, Flat.unit(wanted + push, forwardOf(ship.Yaw)))
	ship.TargetYaw = yawOf(direction)
	ship.TargetSpeed = (if found then speed else speed * 0.4) * slow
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

	if ship.Chasing then
		if not targetAllowed or distance > definition.LoseRange then
			ship.Chasing = false
			ship.Waypoint = nil
		end
	elseif targetAllowed and distance <= definition.DetectRange then
		beginChase(ship, context, goal, now)
	end

	-- Di luar batas layer (terdorong): pulang ke titik asal.
	local layer = HexGrid.layerAt(position.X, position.Z, HexRadius)
	local outside = layer < minLayerOf(ship) or layer > context.MaxLayer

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

-- Gerak tiap frame: yaw & kecepatan mendekati target, apung mengikuti ombak.
function ShipBrain.move(ship: Ship, dt: number)
	local definition = ship.Definition
	local hull = ship.Hull
	local constraints = ship.Constraints

	local difference = wrapAngle(ship.TargetYaw - ship.Yaw)
	local maxTurn = definition.TurnSpeed * dt
	ship.Yaw = wrapAngle(ship.Yaw + math.clamp(difference, -maxTurn, maxTurn))
	ship.Speed = moveToward(ship.Speed, ship.TargetSpeed, ShipSpawn.Acceleration * dt)

	local forward = forwardOf(ship.Yaw)
	local velocity = forward * ship.Speed
	local right = Vector3.new(-forward.Z, 0, forward.X)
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
