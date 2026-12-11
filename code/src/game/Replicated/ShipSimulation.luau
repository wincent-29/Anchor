--!strict
-- Simulasi kapal BERSAMA (Server Authority): dijalankan di server DAN klien lewat RunService:BindToSimulation,
-- sehingga juru mudi merasakan kemudi instan dan server tetap sumber kebenaran (vault Ship_and_Fortress bagian 3).
--
-- State per kapal:
--   * Predicted (Attribute di Part "Hull", hanya ditulis DI DALAM simulasi): Sail, Steer, Speed, Yaw, Turn,
--     Grounded, Health, PushTime, PushHandled, RespawnHandled, PrevSailUp, PrevSailDown.
--   * Kontrol server (Attribute di Configuration ReplicatedStorage.ShipControls.<NamaKapal>, ditulis server di
--     luar simulasi): HelmUserId, PushCount, RespawnCount, DockCFrame.
-- Input juru mudi: InputContext "ShipControls" di bawah Player (dibuat server) berisi InputAction Bool
-- SailUp, SailDown, SteerLeft, SteerRight. Server membaca input juru mudi lalu menulis Sail/Steer ke Attribute
-- agar klien lain ikut memprediksi kapal yang sama.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)

local ShipsConfig = Config.Ships
local SeaLevel = Config.World.SeaLevel

local ShipSimulation = {}

ShipSimulation.Tag = "Ship"
ShipSimulation.ControlsFolder = "ShipControls"
ShipSimulation.InputContextName = "ShipControls"
ShipSimulation.Actions = { "SailUp", "SailDown", "SteerLeft", "SteerRight" }

type ShipEntry = {
	Model: Model,
	Hull: BasePart,
	Velocity: LinearVelocity,
	Orientation: AlignOrientation,
	Control: Configuration?,
	Stats: any,
	BowProbe: Attachment,
}

local ships: { [Model]: ShipEntry } = {}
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
	local probe = hull:WaitForChild("BowProbe", 10)
	if not (velocity and orientation and probe) then
		warn(`[ShipSimulation] Kapal {model.Name} tidak lengkap (constraint/attachment hilang)`)
		return
	end
	local stats = ShipsConfig.Stats[model:GetAttribute("ShipId") :: string] or ShipsConfig.Stats.StarterShip
	ships[model] = {
		Model = model,
		Hull = hull,
		Velocity = velocity :: LinearVelocity,
		Orientation = orientation :: AlignOrientation,
		Control = controlFor(model),
		Stats = stats,
		BowProbe = probe :: Attachment,
	}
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

-- Dasar laut di titik ini lebih dangkal dari Draft kapal?
local function isShallow(point: Vector3, draft: number): boolean
	local origin = Vector3.new(point.X, SeaLevel + 20, point.Z)
	local result = Workspace:Raycast(origin, Vector3.new(0, -(20 + draft), 0), rayParams)
	return result ~= nil and result.Position.Y > SeaLevel - draft
end

local function stepShip(entry: ShipEntry, dt: number)
	local hull, stats = entry.Hull, entry.Stats
	local control = entry.Control
	local levels = ShipsConfig.SailLevels

	local helmUserId = if control then (control:GetAttribute("HelmUserId") or 0) :: number else 0
	local sail = (hull:GetAttribute("Sail") or 1) :: number
	local steer = (hull:GetAttribute("Steer") or 0) :: number
	local speed = (hull:GetAttribute("Speed") or 0) :: number
	local turn = (hull:GetAttribute("Turn") or 0) :: number
	local health = (hull:GetAttribute("Health") or stats.MaxHealth) :: number
	local pushTime = (hull:GetAttribute("PushTime") or 0) :: number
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
			sail, speed, turn, pushTime, health = 1, 0, 0, 0, stats.MaxHealth
		end
	end

	-- Input juru mudi -> Sail (naik/turun satu tingkat per tekan) & Steer (-1..1).
	local context = readableContext(helmUserId)
	if context then
		local up, down = pressed(context, "SailUp"), pressed(context, "SailDown")
		if up and not hull:GetAttribute("PrevSailUp") then
			sail = math.min(sail + 1, #levels)
		end
		if down and not hull:GetAttribute("PrevSailDown") then
			sail = math.max(sail - 1, 1)
		end
		hull:SetAttribute("PrevSailUp", up)
		hull:SetAttribute("PrevSailDown", down)
		steer = (if pressed(context, "SteerRight") then 1 else 0) - (if pressed(context, "SteerLeft") then 1 else 0)
	elseif helmUserId == 0 then
		steer = 0
	end

	-- Push Ship: dorong mundur menjauhi daratan selama Push.Duration.
	if control then
		local pushCount = (control:GetAttribute("PushCount") or 0) :: number
		if pushCount > ((hull:GetAttribute("PushHandled") or 0) :: number) then
			hull:SetAttribute("PushHandled", pushCount)
			pushTime = ShipsConfig.Push.Duration
			speed, turn = 0, 0
		end
	end

	local forward = forwardOf(currentYaw)
	local velocity: Vector3
	if pushTime > 0 then
		pushTime = math.max(pushTime - dt, 0)
		velocity = -forward * ShipsConfig.Push.Speed
	else
		local grounding = ShipsConfig.Grounding
		local targetSpeed = stats.MaxSpeed * levels[sail]
		local probeDistance = math.max(grounding.MinProbeDistance, speed * grounding.ProbeAheadTime)
		grounded = isShallow(entry.BowProbe.WorldPosition + forward * probeDistance, stats.Draft)
		if grounded then
			speed = math.max(speed - grounding.Deceleration * dt, 0)
			-- Memaksa layar tetap terbuka saat kandas merusak lambung.
			if speed == 0 and targetSpeed > 0 then
				health = math.max(health - grounding.DamagePerSecond * dt, 0)
			end
		else
			local rate = if targetSpeed > speed then stats.Acceleration else stats.Deceleration
			speed = moveToward(speed, targetSpeed, rate * dt)
		end

		-- Dynamic Turning: makin cepat, makin lambat beloknya. Kanan = yaw berkurang.
		local ratio = speed / math.max(stats.MaxSpeed, 0.01)
		local turnRate = stats.TurnSpeed * (1 - ratio * (1 - stats.MinTurnMultiplier))
		local targetTurn = if grounded then 0 else -steer * turnRate
		turn = moveToward(turn, targetTurn, stats.TurnAcceleration * dt)
		currentYaw += turn * dt
		forward = forwardOf(currentYaw)
		velocity = forward * speed
	end

	entry.Orientation.CFrame = CFrame.Angles(0, currentYaw, 0)
	entry.Velocity.PlaneVelocity = Vector2.new(velocity.X, velocity.Z)

	hull:SetAttribute("Sail", sail)
	hull:SetAttribute("Steer", steer)
	hull:SetAttribute("Speed", speed)
	hull:SetAttribute("Turn", turn)
	hull:SetAttribute("Yaw", currentYaw)
	hull:SetAttribute("Grounded", grounded)
	hull:SetAttribute("Health", health)
	hull:SetAttribute("PushTime", pushTime)
end

-- ===== API =====

function ShipSimulation.getEntry(model: Model): ShipEntry?
	return ships[model]
end

function ShipSimulation.forEachShip(callback: (Model, BasePart) -> ())
	for model, entry in ships do
		callback(model, entry.Hull)
	end
end

-- Panggil sekali di server dan sekali di klien.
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
		ships[model :: Model] = nil
	end)
	for _, model in CollectionService:GetTagged(ShipSimulation.Tag) do
		task.spawn(register, model)
	end

	RunService:BindToSimulation(function(dt: number)
		for model, entry in ships do
			if model.Parent and entry.Hull.Parent then
				stepShip(entry, dt)
			end
		end
	end)
end

return ShipSimulation
