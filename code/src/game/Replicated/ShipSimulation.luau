--!strict
-- Simulasi kapal BERSAMA (Server Authority): dijalankan di server DAN klien lewat RunService:BindToSimulation,
-- sehingga juru mudi merasakan kemudi instan dan server tetap sumber kebenaran (vault Ship_and_Fortress bagian 3).
--
-- State per kapal:
--   * Predicted (Attribute di Part "Hull", hanya ditulis DI DALAM simulasi): TargetSpeed, Anchored, Steer,
--     Speed, Yaw, Turn, Grounded, PushTime, PushHandled, RespawnHandled, ThrottleHoldDir,
--     ThrottleTimer, PrevHelmUserId, PrevLeaveHelm, LeaveCount, AtBoundary, PrevAuto.
--   * Kontrol server (Attribute di Configuration ReplicatedStorage.ShipControls.<NamaKapal>, ditulis server di
--     luar simulasi): HelmUserId, PushCount, RespawnCount, DockCFrame, MoveCount, MoveCFrame, Health (tidak
--     diprediksi klien, supaya bocor & tembakan tidak memicu rollback; diubah lewat ShipService:ChangeHealth).
--     Autopilot (ShipService:SetAutopilot, hanya dipakai saat kemudi kosong): AutoOn, AutoYaw, AutoSpeed, AutoAt =
--     time() mulai berlaku, AutoPrevYaw & AutoPrevSpeed = nilai yang dipakai sebelum itu.
--   * Batas dunia (Attribute Workspace, ditulis BeaconService di luar simulasi): UnlockedLayer.
-- State per karakter (Attribute di HumanoidRootPart, hanya ditulis DI DALAM simulasi):
--   * DeckShip, DeckAir, DeckRelX, DeckRelZ, DeckPrevYaw, DeckRespawn, DeckHold, DeckHoldX, DeckHoldZ.
-- Input juru mudi: InputContext "ShipControls" di bawah Player (dibuat server) berisi InputAction Bool
-- SailUp (speed +), SailDown (speed -), SteerLeft, SteerRight, LeaveHelm. Server membaca input juru mudi lalu
-- menulis TargetSpeed/Steer ke Attribute agar klien lain ikut memprediksi kapal yang sama.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local FlySimulation = require(script.Parent.FlySimulation)
local HexGrid = require(script.Parent.HexGrid)
local ShipHolds = require(script.Parent.ShipHolds)
local ShipHullCollision = require(script.Parent.ShipHullCollision)
local WaveMath = require(ReplicatedStorage.Shared.Ocean.WaveMath)

local ShipsConfig = Config.Ships
local CollisionConfig = ShipsConfig.Collision
local OrdersConfig = Config.ShipOrders
local WaveConfig = Config.Waves
local SeaLevel = Config.World.SeaLevel
local FogConfig = Config.World.Fog
local HexRadius = Config.World.Map.HexRadius
local MaxPitchRad = math.rad(WaveConfig.Buoyancy.MaxPitchDegrees)
local MaxRollRad = math.rad(WaveConfig.Buoyancy.MaxRollDegrees)

local ShipSimulation = {}

ShipSimulation.Tag = "Ship"
ShipSimulation.ObstacleTags = { "AllyShip", "EnemyShip" }
ShipSimulation.ControlsFolder = "ShipControls"
ShipSimulation.InputContextName = "ShipControls"
ShipSimulation.DeckCarryName = "DeckCarry"
ShipSimulation.Actions = { "SailUp", "SailDown", "SteerLeft", "SteerRight", "LeaveHelm" }

type ShipEntry = {
	Model: Model,
	Hull: BasePart,
	Velocity: LinearVelocity,
	Orientation: AlignOrientation,
	Float: AlignPosition,
	Control: Configuration?,
	Stats: any,
	BowProbe: Attachment,
	HalfX: number,
	HalfZ: number,
	DeckParams: RaycastParams,
}

export type RecordedContact = {
	Other: Model,
	Contact: ShipHullCollision.Contact,
	Impact: ShipHullCollision.Impact,
}

local ships: { [Model]: ShipEntry } = {}
local shipsByName: { [string]: ShipEntry } = {}
local obstacles: { [Model]: BasePart } = {} -- kapal AI (AllyShip & EnemyShip) yang bertabrakan dengan kapal pemain
local recordedContacts: { [Model]: { RecordedContact } } = {} -- hanya server: dibaca ShipCollisionService pasca-simulasi
-- UserId -> InputContext (server: semua pemain; klien: hanya pemain lokal).
local contexts: { [number]: InputContext } = {}
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
rayParams.IgnoreWater = true

local initialized = false

-- ===== Registry (di luar simulasi) =====

local function controlFor(model: Model): Configuration?
	local folder = ReplicatedStorage:FindFirstChild(ShipSimulation.ControlsFolder)
	local control = folder and folder:FindFirstChild(model.Name)
	return if control and control:IsA("Configuration") then control else nil
end

local function register(model: Instance)
	if not model:IsA("Model") then
		return
	end
	local hull = model.PrimaryPart or model:WaitForChild("Hull", 10)
	if not hull or not hull:IsA("BasePart") then
		return
	end
	local velocity = hull:WaitForChild("ShipVelocity", 10)
	local orientation = hull:WaitForChild("ShipOrientation", 10)
	local float = hull:WaitForChild("ShipFloat", 10)
	local probe = hull:WaitForChild("BowProbe", 10)
	if not (velocity and orientation and float and probe) then
		warn(`[ShipSimulation] Kapal {model.Name} tidak lengkap (constraint/attachment hilang)`)
		return
	end
	local stats = ShipsConfig.Stats[model:GetAttribute("ShipId") :: string] or ShipsConfig.Stats.StarterShip
	local deckParams = RaycastParams.new()
	deckParams.FilterType = Enum.RaycastFilterType.Include
	deckParams.IgnoreWater = true
	deckParams.FilterDescendantsInstances = { model }

	local entry: ShipEntry = {
		Model = model,
		Hull = hull,
		Velocity = velocity :: LinearVelocity,
		Orientation = orientation :: AlignOrientation,
		Float = float :: AlignPosition,
		Control = controlFor(model),
		Stats = stats,
		BowProbe = probe :: Attachment,
		-- Dari lambung, bukan ukuran model: layar lebih lebar dari dek, dan hasilnya harus sama di klien & server.
		HalfX = hull.Size.X * 0.5,
		HalfZ = math.max((probe :: Attachment).Position.Magnitude, hull.Size.Z * 0.5),
		DeckParams = deckParams,
	}
	ships[model] = entry
	shipsByName[model.Name] = entry
end

local function trackContext(player: Player)
	local function check(child: Instance)
		if child.Name == ShipSimulation.InputContextName and child:IsA("InputContext") then
			contexts[player.UserId] = child
		end
	end
	for _, child in player:GetChildren() do
		check(child)
	end
	player.ChildAdded:Connect(check)
end

local function refreshRayFilter()
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	local include: { Instance } = { Workspace.Terrain }
	if landmasses then
		table.insert(include, landmasses)
	end
	rayParams.FilterDescendantsInstances = include
end

-- ===== Helper simulasi =====

local function moveToward(current: number, target: number, maxDelta: number): number
	if current < target then
		return math.min(current + maxDelta, target)
	end
	return math.max(current - maxDelta, target)
end

local function forwardOf(yaw: number): Vector3
	return Vector3.new(-math.sin(yaw), 0, -math.cos(yaw))
end

local function wrapAngle(angle: number): number
	return (angle + math.pi) % (2 * math.pi) - math.pi
end

local function pressed(context: InputContext, name: string): boolean
	local action = context:FindFirstChild(name)
	return action ~= nil and (action :: InputAction):GetState() == true
end

-- Juru mudi bisa dibaca di server, atau di klien jika klien itu sendiri juru mudinya.
local function readableContext(helmUserId: number): InputContext?
	if helmUserId == 0 then
		return nil
	end
	if RunService:IsClient() and Players.LocalPlayer.UserId ~= helmUserId then
		return nil
	end
	return contexts[helmUserId]
end

-- Titik ini daratan (Part "Ground") yang lebih tinggi dari dasar lambung? Kaki pulau ("Foot*") dihitung bila hampir
-- muncul di permukaan (Grounding.BeachDepth). Beting ("Shoal") hanya dihitung
-- bila Grounding.ShoalGrounds = true; Terrain Water diabaikan.
local function isLand(point: Vector3, draft: number): boolean
	local origin = Vector3.new(point.X, SeaLevel + 30, point.Z)
	local result = Workspace:Raycast(origin, Vector3.new(0, -(30 + draft), 0), rayParams)
	if result == nil or result.Position.Y <= SeaLevel - draft then
		return false
	end
	if result.Instance.Name == "Shoal" then
		return ShipsConfig.Grounding.ShoalGrounds
	end
	if result.Instance.Name == "Foot" or result.Instance.Name == "FootRock" then
		return result.Position.Y > SeaLevel - ShipsConfig.Grounding.BeachDepth
	end
	return true
end

local function stepShip(entry: ShipEntry, dt: number)
	local hull, stats = entry.Hull, entry.Stats
	local control = entry.Control
	local throttle = ShipsConfig.Throttle

	local helmUserId = if control then (control:GetAttribute("HelmUserId") or 0) :: number else 0
	local targetSpeed = math.clamp((hull:GetAttribute("TargetSpeed") or 0) :: number, 0, stats.MaxSpeed)
	local steer = (hull:GetAttribute("Steer") or 0) :: number
	local speed = (hull:GetAttribute("Speed") or 0) :: number
	local turn = (hull:GetAttribute("Turn") or 0) :: number
	local pushTime = (hull:GetAttribute("PushTime") or 0) :: number
	local bumpX = (hull:GetAttribute("BumpX") or 0) :: number
	local bumpZ = (hull:GetAttribute("BumpZ") or 0) :: number
	local holdDir = (hull:GetAttribute("ThrottleHoldDir") or 0) :: number
	local throttleTimer = (hull:GetAttribute("ThrottleTimer") or 0) :: number
	local yaw = hull:GetAttribute("Yaw") :: number?
	if yaw == nil then
		local _, currentYaw = hull.CFrame:ToOrientation()
		yaw = currentYaw
	end
	local currentYaw = yaw :: number
	local grounded = false

	-- Respawn di dermaga (diminta server, misal setelah kapal tenggelam).
	if control then
		local respawnCount = (control:GetAttribute("RespawnCount") or 0) :: number
		if respawnCount > ((hull:GetAttribute("RespawnHandled") or 0) :: number) then
			hull:SetAttribute("RespawnHandled", respawnCount)
			local dock = control:GetAttribute("DockCFrame") :: CFrame?
			if dock then
				hull.CFrame = dock
				local _, dockYaw = dock:ToOrientation()
				currentYaw = dockYaw
			end
			targetSpeed, speed, turn, pushTime = 0, 0, 0, 0
			bumpX, bumpZ = 0, 0
			holdDir, throttleTimer = 0, 0
		end
	end

	-- Dipindah panel developer (ShipService:MoveShip): hanya letak & kecepatan yang berubah.
	if control then
		local moveCount = (control:GetAttribute("MoveCount") or 0) :: number
		local moveTo = control:GetAttribute("MoveCFrame") :: CFrame?
		if moveTo and moveCount > ((hull:GetAttribute("MoveHandled") or 0) :: number) then
			hull:SetAttribute("MoveHandled", moveCount)
			hull.CFrame = moveTo
			local _, moveYaw = moveTo:ToOrientation()
			currentYaw = moveYaw
			targetSpeed, speed, turn, pushTime = 0, 0, 0, 0
			bumpX, bumpZ = 0, 0
			holdDir, throttleTimer = 0, 0
		end
	end

	-- Input juru mudi -> TargetSpeed (W +1 / S -1, bertahan saat dilepas; 0 = Anchored), Steer, & LeaveHelm.
	local prevHelm = (hull:GetAttribute("PrevHelmUserId") or 0) :: number
	local prevLeave = hull:GetAttribute("PrevLeaveHelm") == true
	local leaveCount = (hull:GetAttribute("LeaveCount") or 0) :: number
	-- Debounce saat baru mengambil kemudi agar tombol E dari ProximityPrompt tidak langsung melepas kemudi.
	if helmUserId ~= prevHelm then
		prevLeave = true
		holdDir = 0
		throttleTimer = 0
	end

	local context = readableContext(helmUserId)
	if context then
		local dir = (if pressed(context, "SailUp") then 1 else 0) - (if pressed(context, "SailDown") then 1 else 0)
		if dir ~= 0 then
			if dir ~= holdDir then
				targetSpeed = math.clamp(targetSpeed + dir * throttle.Step, 0, stats.MaxSpeed)
				throttleTimer = throttle.RepeatDelay
			else
				throttleTimer -= dt
				while throttleTimer <= 0 do
					targetSpeed = math.clamp(targetSpeed + dir * throttle.Step, 0, stats.MaxSpeed)
					throttleTimer += throttle.RepeatInterval
				end
			end
		else
			throttleTimer = 0
		end
		holdDir = dir
		steer = (if pressed(context, "SteerRight") then 1 else 0) - (if pressed(context, "SteerLeft") then 1 else 0)

		local leave = pressed(context, "LeaveHelm")
		if leave and not prevLeave then
			leaveCount += 1
		end
		prevLeave = leave
	elseif helmUserId == 0 then
		steer = 0
		holdDir = 0
		throttleTimer = 0
		prevLeave = false
	end

	-- Autopilot: arah & kecepatan dari server selama kemudi kosong. Selesai tanpa juru mudi = kapal berhenti; diambil
	-- pemain = kecepatannya diteruskan.
	local prevAuto = hull:GetAttribute("PrevAuto") == true
	local auto = helmUserId == 0 and control ~= nil and control:GetAttribute("AutoOn") == true
	if auto and control then
		local prefix = if Workspace:GetServerTimeNow() >= (control:GetAttribute("AutoAt") or 0) :: number
			then "Auto"
			else "AutoPrev"
		local goalYaw = (control:GetAttribute(`{prefix}Yaw`) or currentYaw) :: number
		local goalSpeed = (control:GetAttribute(`{prefix}Speed`) or 0) :: number
		targetSpeed = math.clamp(goalSpeed, 0, stats.MaxSpeed)
		local off = wrapAngle(goalYaw - currentYaw) - turn * OrdersConfig.SteerDamping
		steer = math.clamp(-off / OrdersConfig.SteerFullAngle, -1, 1) -- kanan = yaw berkurang
	elseif prevAuto and helmUserId == 0 then
		targetSpeed = 0
	end

	-- Push Ship: dorong mundur menjauhi daratan selama Push.Duration, lalu kembali ke Anchored (0).
	if control then
		local pushCount = (control:GetAttribute("PushCount") or 0) :: number
		if pushCount > ((hull:GetAttribute("PushHandled") or 0) :: number) then
			hull:SetAttribute("PushHandled", pushCount)
			pushTime = ShipsConfig.Push.Duration
			targetSpeed, speed, turn = 0, 0, 0
		end
	end

	local forward = forwardOf(currentYaw)
	local velocity: Vector3
	if pushTime > 0 then
		pushTime = math.max(pushTime - dt, 0)
		velocity = -forward * ShipsConfig.Push.Speed
	else
		local grounding = ShipsConfig.Grounding
		local probeDistance = grounding.ContactDistance + speed * grounding.ProbeAheadTime
		local touching = isLand(entry.BowProbe.WorldPosition + forward * probeDistance, stats.Draft)
		-- Merapat & berhenti (Anchored) di pantai bukan kandas; kandas hanya bila masih didorong maju.
		grounded = touching and (targetSpeed > 0 or speed > 0.05)
		if touching then
			speed = math.max(speed - grounding.Deceleration * dt, 0)
		else
			local rate = if targetSpeed > speed then stats.Acceleration else stats.Deceleration
			speed = moveToward(speed, targetSpeed, rate * dt)
		end

		-- Dynamic Turning: makin cepat, makin lambat beloknya. Kanan = yaw berkurang.
		local ratio = speed / math.max(stats.MaxSpeed, 0.01)
		local turnRate = stats.TurnSpeed * (1 - ratio * (1 - stats.MinTurnMultiplier))
		local targetTurn = -steer * turnRate * (if grounded then grounding.GroundedTurnMultiplier else 1)
		turn = moveToward(turn, targetTurn, stats.TurnAcceleration * dt)
		currentYaw += turn * dt
		forward = forwardOf(currentYaw)
		velocity = forward * speed
	end

	-- Tabrakan dengan kapal lain (pemain, sekutu, musuh): tahan agar tidak tembus, pantulkan & kurangi laju.
	local decay = math.exp(-CollisionConfig.BumpDecay * dt)
	bumpX *= decay
	bumpZ *= decay
	if bumpX * bumpX + bumpZ * bumpZ < 0.0025 then
		bumpX, bumpZ = 0, 0
	end
	local sepX, sepZ = 0, 0
	local myBody = ShipHullCollision.bodyFromHull(hull, currentYaw, velocity + Vector3.new(bumpX, 0, bumpZ))
	local function resolveAgainst(otherModel: Model, otherHull: BasePart)
		if not otherHull.Parent then
			return
		end
		local otherBody = ShipHullCollision.bodyFromHull(otherHull)
		local contact = ShipHullCollision.test(myBody, otherBody)
		if not contact then
			return
		end
		local impact = ShipHullCollision.computeImpact(myBody, otherBody, contact)
		if RunService:IsServer() then
			local list = recordedContacts[entry.Model]
			if not list then
				list = {}
				recordedContacts[entry.Model] = list
			end
			table.insert(list, { Other = otherModel, Contact = contact, Impact = impact })
		end
		local nx, nz = contact.Normal.X, contact.Normal.Z
		local sep = impact.SeparationSpeed * impact.ShareA
		sepX += nx * sep
		sepZ += nz * sep
		if impact.ClosingSpeed > 0 then
			local bounce = impact.BounceSpeed * impact.ShareA
			local speedLoss, yawKick = ShipHullCollision.impulseEffect(myBody, contact.Point, contact.Normal, bounce)
			if pushTime <= 0 then
				speed = math.max(speed - speedLoss, 0)
			end
			turn = math.clamp(turn + yawKick, -stats.TurnSpeed * 1.5, stats.TurnSpeed * 1.5)
			bumpX += nx * bounce
			bumpZ += nz * bounce
			local mag = math.sqrt(bumpX * bumpX + bumpZ * bumpZ)
			if mag > CollisionConfig.MaxBounceSpeed then
				local clampScale = CollisionConfig.MaxBounceSpeed / mag
				bumpX *= clampScale
				bumpZ *= clampScale
			end
		end
	end
	for otherModel, otherEntry in ships do
		if otherModel ~= entry.Model and otherModel.Parent then
			resolveAgainst(otherModel, otherEntry.Hull)
		end
	end
	for otherModel, otherHull in obstacles do
		if otherModel ~= entry.Model and otherModel.Parent then
			resolveAgainst(otherModel, otherHull)
		end
	end
	if pushTime <= 0 then
		velocity = forward * speed
	end
	velocity += Vector3.new(bumpX + sepX, 0, bumpZ + sepZ)

	-- Boundary Fog: haluan menuju sel layer terkunci -> buang komponen kecepatan keluar (kapal meluncur
	-- menyusuri batas); bila lambung sudah di dalam sel terkunci, dorong pelan ke arah pusat.
	local unlocked = (Workspace:GetAttribute("UnlockedLayer") or 1) :: number
	local bow = entry.BowProbe.WorldPosition + forward * FogConfig.BoundaryProbeAhead
	local center = hull.Position
	local hullLocked = HexGrid.layerAt(center.X, center.Z, HexRadius) > unlocked
	local atBoundary = hullLocked or HexGrid.layerAt(bow.X, bow.Z, HexRadius) > unlocked
	if atBoundary then
		local inward = Vector3.new(-center.X, 0, -center.Z)
		if inward.Magnitude > 1e-3 then
			inward = inward.Unit
			local outwardSpeed = -velocity:Dot(inward)
			if outwardSpeed > 0 then
				velocity += inward * outwardSpeed
			end
			if hullLocked then
				velocity += inward * FogConfig.BoundaryPushSpeed
			end
			-- Speed mengikuti gerak maju nyata agar HUD & DeckCarry tidak mengira kapal masih melaju.
			if pushTime <= 0 then
				speed = math.min(speed, math.max(velocity:Dot(forward), 0))
			end
		end
	end

	-- Apung 4-titik mengikuti ombak Gerstner (Y + pitch/roll halus, deterministik memakai time()).
	local buoyancy = WaveConfig.Buoyancy
	local now = time()
	local intensity = WaveMath.getIntensity()
	local hullPos = hull.Position
	local right = Vector3.new(-forward.Z, 0, forward.X)
	local sampleLen = hull.Size.Z * buoyancy.SampleLengthRatio
	local sampleWid = hull.Size.X * buoyancy.SampleWidthRatio
	local hBow =
		WaveMath.getHeight(hullPos.X + forward.X * sampleLen, hullPos.Z + forward.Z * sampleLen, now, intensity)
	local hStern =
		WaveMath.getHeight(hullPos.X - forward.X * sampleLen, hullPos.Z - forward.Z * sampleLen, now, intensity)
	local hRight = WaveMath.getHeight(hullPos.X + right.X * sampleWid, hullPos.Z + right.Z * sampleWid, now, intensity)
	local hLeft = WaveMath.getHeight(hullPos.X - right.X * sampleWid, hullPos.Z - right.Z * sampleWid, now, intensity)

	local avgWaveY = (hBow + hStern + hRight + hLeft) * 0.25
	local rockDamp = if grounded then buoyancy.GroundedDamping else 1
	local pitch =
		math.clamp(math.atan2(hBow - hStern, sampleLen * 2) * buoyancy.PitchScale * rockDamp, -MaxPitchRad, MaxPitchRad)
	local roll =
		math.clamp(math.atan2(hRight - hLeft, sampleWid * 2) * buoyancy.RollScale * rockDamp, -MaxRollRad, MaxRollRad)

	entry.Float.Position = Vector3.new(0, avgWaveY + (stats.FloatOffset or ShipsConfig.Physics.FloatOffset), 0)
	entry.Orientation.CFrame = CFrame.Angles(0, currentYaw, 0) * CFrame.Angles(pitch, 0, roll)
	entry.Velocity.PlaneVelocity = Vector2.new(velocity.X, velocity.Z)

	hull:SetAttribute("TargetSpeed", targetSpeed)
	hull:SetAttribute("Anchored", targetSpeed <= 0)
	hull:SetAttribute("Steer", steer)
	hull:SetAttribute("Speed", speed)
	hull:SetAttribute("Turn", turn)
	hull:SetAttribute("Yaw", currentYaw)
	hull:SetAttribute("Grounded", grounded)
	hull:SetAttribute("AtBoundary", atBoundary)
	hull:SetAttribute("PushTime", pushTime)
	hull:SetAttribute("BumpX", bumpX)
	hull:SetAttribute("BumpZ", bumpZ)
	hull:SetAttribute("ThrottleHoldDir", holdDir)
	hull:SetAttribute("ThrottleTimer", throttleTimer)
	hull:SetAttribute("PrevHelmUserId", helmUserId)
	hull:SetAttribute("PrevLeaveHelm", prevLeave)
	hull:SetAttribute("LeaveCount", leaveCount)
	hull:SetAttribute("PrevAuto", auto)
end

-- ===== Momentum Dek (pemain melompat di kapal tetap mengikuti gerak & belokan kapal) =====

local function releaseHold(root: BasePart)
	if root:GetAttribute("DeckHold") == true then
		root:SetAttribute("DeckHold", false)
	end
end

local function clearDeckCarry(root: BasePart, carry: LinearVelocity)
	carry.Enabled = false
	releaseHold(root)
	if root:GetAttribute("DeckShip") ~= "" then
		root:SetAttribute("DeckShip", "")
	end
	if root:GetAttribute("DeckAir") == true then
		root:SetAttribute("DeckAir", false)
	end
end

local function findStandingShip(root: BasePart, humanoid: Humanoid): ShipEntry?
	local cfg = ShipsConfig.DeckCarry
	local rayLength = humanoid.HipHeight + root.Size.Y * 0.5 + 3
	for model, entry in ships do
		if model.Parent and entry.Hull.Parent then
			local localPos = entry.Hull.CFrame:PointToObjectSpace(root.Position)
			if
				math.abs(localPos.X) <= entry.HalfX + 1.5
				and math.abs(localPos.Z) <= entry.HalfZ + 1.5
				and (localPos.Y >= 0 or ShipHolds.at(root.Position, model) ~= nil)
				and localPos.Y <= cfg.MaxLocalY
			then
				local hit = Workspace:Raycast(root.Position, Vector3.new(0, -rayLength, 0), entry.DeckParams)
				if hit then
					return entry
				end
			end
		end
	end
	return nil
end

-- Kecepatan datar dek di titik ini: lurus + tangensial (0, turn, 0) x r.
local function deckVelocityAt(hull: BasePart, position: Vector3): (number, number)
	local speed = (hull:GetAttribute("Speed") or 0) :: number
	local turn = (hull:GetAttribute("Turn") or 0) :: number
	local forward = forwardOf((hull:GetAttribute("Yaw") or 0) :: number)
	local base = if ((hull:GetAttribute("PushTime") or 0) :: number) > 0
		then -forward * ShipsConfig.Push.Speed
		else forward * speed
	local bx = (hull:GetAttribute("BumpX") or 0) :: number
	local bz = (hull:GetAttribute("BumpZ") or 0) :: number
	local r = position - hull.Position
	return base.X + bx + turn * r.Z, base.Z + bz - turn * r.X
end

-- Berdiri diam di dek kapal yang bergerak: tahan pijakannya supaya tidak selip. true = `carry` dipakai.
local function holdFooting(root: BasePart, humanoid: Humanoid, carry: LinearVelocity, hull: BasePart): boolean
	local cfg = ShipsConfig.DeckCarry
	-- Kecepatan lambung yang sebenarnya, bukan rencananya: saat berbelok keduanya bisa beda beberapa stud/dtk.
	local deck = hull:GetVelocityAtPosition(root.Position)
	local velX, velZ = deck.X, deck.Z
	local own = root.AssemblyLinearVelocity
	local slip = Vector2.new(own.X - velX, own.Z - velZ).Magnitude
	if
		humanoid.MoveDirection.Magnitude > 0.05
		or slip > cfg.HoldMaxSpeed
		or ((hull:GetAttribute("Speed") or 0) :: number) < 0.5
	then
		releaseHold(root)
		return false
	end
	local localPos = hull.CFrame:PointToObjectSpace(root.Position)
	local holdX = (root:GetAttribute("DeckHoldX") or 0) :: number
	local holdZ = (root:GetAttribute("DeckHoldZ") or 0) :: number
	local held = root:GetAttribute("DeckHold") == true
	if not held or Vector2.new(localPos.X - holdX, localPos.Z - holdZ).Magnitude > cfg.HoldMaxError then
		holdX, holdZ = localPos.X, localPos.Z
		root:SetAttribute("DeckHold", true)
		root:SetAttribute("DeckHoldX", holdX)
		root:SetAttribute("DeckHoldZ", holdZ)
	end
	local back = hull.CFrame:VectorToWorldSpace(Vector3.new(holdX - localPos.X, 0, holdZ - localPos.Z))
	carry.PlaneVelocity = Vector2.new(velX + back.X * cfg.HoldGain, velZ + back.Z * cfg.HoldGain)
	carry.Enabled = true
	return true
end

local function stepCharacterDeckCarry(character: Model, dt: number)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not humanoid or not root or not root:IsA("BasePart") then
		return
	end
	local carry = root:FindFirstChild(ShipSimulation.DeckCarryName)
	if not carry or not carry:IsA("LinearVelocity") then
		return
	end

	local state = humanoid:GetState()
	if
		state == Enum.HumanoidStateType.Dead
		or state == Enum.HumanoidStateType.Swimming
		or state == Enum.HumanoidStateType.Seated
		or state == Enum.HumanoidStateType.Climbing
		or state == Enum.HumanoidStateType.Physics
		or FlySimulation.isFlying(character)
	then
		clearDeckCarry(root, carry)
		return
	end

	-- Sedang melompat / melayang: pertahankan kecepatan kapal + kendali udara relatif terhadap dek.
	if state == Enum.HumanoidStateType.Jumping or state == Enum.HumanoidStateType.Freefall then
		releaseHold(root)
		local shipName = (root:GetAttribute("DeckShip") or "") :: string
		local entry = if shipName ~= "" then shipsByName[shipName] else nil
		if not entry or not entry.Model.Parent or not entry.Hull.Parent then
			clearDeckCarry(root, carry)
			return
		end

		local hull = entry.Hull
		local respawnHandled = (hull:GetAttribute("RespawnHandled") or 0) :: number
		if respawnHandled ~= ((root:GetAttribute("DeckRespawn") or 0) :: number) then
			clearDeckCarry(root, carry)
			return
		end

		local cfg = ShipsConfig.DeckCarry
		local localPos = hull.CFrame:PointToObjectSpace(root.Position)
		if
			math.abs(localPos.X) > entry.HalfX + cfg.EdgeMargin
			or math.abs(localPos.Z) > entry.HalfZ + cfg.EdgeMargin
			or (localPos.Y < cfg.MinLocalY and not ShipHolds.at(root.Position, entry.Model))
			or localPos.Y > cfg.MaxLocalY
		then
			clearDeckCarry(root, carry)
			return
		end

		local speed = (hull:GetAttribute("Speed") or 0) :: number
		local turn = (hull:GetAttribute("Turn") or 0) :: number
		local pushTime = (hull:GetAttribute("PushTime") or 0) :: number
		if speed < 0.05 and math.abs(turn) < 0.005 and pushTime <= 0 then
			carry.Enabled = false
			if root:GetAttribute("DeckAir") == true then
				root:SetAttribute("DeckAir", false)
			end
			return
		end

		local yaw = (hull:GetAttribute("Yaw") or 0) :: number
		local shipVelX, shipVelZ = deckVelocityAt(hull, root.Position)

		local inAir = root:GetAttribute("DeckAir") == true
		local relX = (root:GetAttribute("DeckRelX") or 0) :: number
		local relZ = (root:GetAttribute("DeckRelZ") or 0) :: number
		local prevYaw = (root:GetAttribute("DeckPrevYaw") or yaw) :: number

		if not inAir then
			local v = root.AssemblyLinearVelocity
			relX = v.X - shipVelX
			relZ = v.Z - shipVelZ
			local relMag = math.sqrt(relX * relX + relZ * relZ)
			if relMag > cfg.MaxRelativeSpeed then
				local scale = cfg.MaxRelativeSpeed / relMag
				relX *= scale
				relZ *= scale
			end
		else
			-- Putar vektor kecepatan relatif mengikuti belokan kapal agar arah lompatan konsisten dengan dek.
			local dYaw = yaw - prevYaw
			if dYaw ~= 0 then
				local c, s = math.cos(dYaw), math.sin(dYaw)
				local nx = relX * c + relZ * s
				local nz = -relX * s + relZ * c
				relX, relZ = nx, nz
			end
			local move = humanoid.MoveDirection * humanoid.WalkSpeed
			local dx, dz = move.X - relX, move.Z - relZ
			local dist = math.sqrt(dx * dx + dz * dz)
			local maxDelta = cfg.AirControlAcceleration * dt
			if dist > maxDelta and dist > 1e-4 then
				relX += dx / dist * maxDelta
				relZ += dz / dist * maxDelta
			else
				relX, relZ = move.X, move.Z
			end
		end

		carry.PlaneVelocity = Vector2.new(shipVelX + relX, shipVelZ + relZ)
		carry.Enabled = true
		root:SetAttribute("DeckAir", true)
		root:SetAttribute("DeckRelX", relX)
		root:SetAttribute("DeckRelZ", relZ)
		root:SetAttribute("DeckPrevYaw", yaw)
		return
	end

	-- Berpijak di permukaan: catat kapal tempat berdiri; constraint hanya dipakai untuk menahan pijakan.
	local holding = false
	if root:GetAttribute("DeckAir") == true then
		root:SetAttribute("DeckAir", false)
	end
	if humanoid.FloorMaterial ~= Enum.Material.Air then
		local standing = findStandingShip(root, humanoid)
		if standing then
			if root:GetAttribute("DeckShip") ~= standing.Model.Name then
				root:SetAttribute("DeckShip", standing.Model.Name)
			end
			local respawnHandled = (standing.Hull:GetAttribute("RespawnHandled") or 0) :: number
			if root:GetAttribute("DeckRespawn") ~= respawnHandled then
				root:SetAttribute("DeckRespawn", respawnHandled)
			end
			holding = holdFooting(root, humanoid, carry, standing.Hull)
		elseif root:GetAttribute("DeckShip") ~= "" then
			root:SetAttribute("DeckShip", "")
		end
	end
	if not holding then
		carry.Enabled = false
		releaseHold(root)
	end
end

-- ===== API =====

-- Kecepatan datar kapal yang terakhir dipijak karakter (Attribute DeckShip, masih berlaku saat melompat di atasnya);
-- nol bila tidak sedang di kapal.
function ShipSimulation.deckVelocity(root: BasePart): Vector3
	local entry = shipsByName[(root:GetAttribute("DeckShip") or "") :: string]
	if not entry or not entry.Hull.Parent then
		return Vector3.zero
	end
	return entry.Hull:GetVelocityAtPosition(root.Position) * Vector3.new(1, 0, 1)
end

function ShipSimulation.getEntry(model: Model): ShipEntry?
	return ships[model]
end

-- Ambil & kosongkan daftar kontak tabrakan kapal pemain pada langkah simulasi terakhir (server).
function ShipSimulation.drainContacts(model: Model): { RecordedContact }
	local list = recordedContacts[model]
	if not list then
		return {}
	end
	recordedContacts[model] = nil
	return list
end

function ShipSimulation.forEachShip(callback: (Model, BasePart) -> ())
	for model, entry in ships do
		callback(model, entry.Hull)
	end
end

-- Panggil sekali di server dan sekali di klien.
-- Posisi (dunia) berada di atas kapal ini, termasuk tepi & puncak dek. Dipakai klien & server supaya jawabannya sama.
function ShipSimulation.isAboard(model: Model, hull: BasePart, position: Vector3): boolean
	local cfg = ShipsConfig.Aboard
	local point = hull.CFrame:PointToObjectSpace(position)
	local half = model:GetExtentsSize() / 2
	return math.abs(point.X) <= half.X + cfg.SideMargin
		and math.abs(point.Z) <= half.Z + cfg.SideMargin
		and (point.Y > cfg.MinHeight or ShipHolds.at(position, model) ~= nil)
		and point.Y < half.Y * 2 + cfg.Above
end

-- Air di titik ini cukup dangkal untuk membuat kapal ber-`draft` ini kandas.
function ShipSimulation.isShallow(point: Vector3, draft: number): boolean
	return isLand(point, draft)
end

function ShipSimulation.initialize()
	if initialized then
		return
	end
	initialized = true

	if RunService:IsServer() then
		for _, player in Players:GetPlayers() do
			trackContext(player)
		end
		Players.PlayerAdded:Connect(trackContext)
		Players.PlayerRemoving:Connect(function(player)
			contexts[player.UserId] = nil
		end)
	else
		trackContext(Players.LocalPlayer)
	end

	refreshRayFilter()
	Workspace.ChildAdded:Connect(function(child)
		if child.Name == "World" then
			child:WaitForChild("Landmasses", 10)
			refreshRayFilter()
		end
	end)

	-- Control Configuration bisa tiba setelah kapal (urutan replikasi); sambungkan saat muncul.
	task.spawn(function()
		local folder = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder)
		folder.ChildAdded:Connect(function()
			for model, entry in ships do
				entry.Control = entry.Control or controlFor(model)
			end
		end)
	end)

	CollectionService:GetInstanceAddedSignal(ShipSimulation.Tag):Connect(function(model)
		task.spawn(register, model)
	end)
	CollectionService:GetInstanceRemovedSignal(ShipSimulation.Tag):Connect(function(model)
		local shipModel = model :: Model
		local existing = ships[shipModel]
		if existing and shipsByName[shipModel.Name] == existing then
			shipsByName[shipModel.Name] = nil
		end
		ships[shipModel] = nil
		recordedContacts[shipModel] = nil
	end)
	for _, model in CollectionService:GetTagged(ShipSimulation.Tag) do
		task.spawn(register, model)
	end

	local function trackObstacle(instance: Instance)
		if not instance:IsA("Model") then
			return
		end
		local hull = instance.PrimaryPart or instance:FindFirstChild("Hull")
		if hull and hull:IsA("BasePart") then
			obstacles[instance] = hull
			return
		end
		task.spawn(function()
			local waited = instance:WaitForChild("Hull", 10)
			if waited and waited:IsA("BasePart") and instance.Parent then
				obstacles[instance] = waited
			end
		end)
	end
	for _, tag in ShipSimulation.ObstacleTags do
		CollectionService:GetInstanceAddedSignal(tag):Connect(trackObstacle)
		CollectionService:GetInstanceRemovedSignal(tag):Connect(function(instance)
			obstacles[instance :: Model] = nil
		end)
		for _, instance in CollectionService:GetTagged(tag) do
			trackObstacle(instance)
		end
	end

	RunService:BindToSimulation(function(dt: number)
		for model, entry in ships do
			if model.Parent and entry.Hull.Parent then
				stepShip(entry, dt)
			end
		end
		if RunService:IsServer() then
			for _, player in Players:GetPlayers() do
				local character = player.Character
				if character and character.Parent then
					stepCharacterDeckCarry(character, dt)
				end
			end
		else
			local character = Players.LocalPlayer.Character
			if character and character.Parent then
				stepCharacterDeckCarry(character, dt)
			end
		end
	end)
end

return ShipSimulation
