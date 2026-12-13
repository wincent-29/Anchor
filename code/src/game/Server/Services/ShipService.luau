--!strict
-- ShipService (server): spawn kapal sesi di dermaga Fort, kru naik ke dek, kemudi (Helm), Push Ship, respawn.
-- Gerak kapal sendiri ada di GameShared/ShipSimulation (simulasi bersama Server Authority).
-- Kontrak (Design Backlog SH-02 & GM-03):
--   Workspace > Folder "Ships" > Model "Ship_<n>" (clone ServerStorage.Assets.Ships.<ShipId>, Tag "Ship")
--     Part "Hull" (+ Attachment "ShipCenter", LinearVelocity "ShipVelocity", AlignOrientation "ShipOrientation",
--     AlignPosition "ShipFloat", Attachment "BowProbe", "PushPort", "PushStarboard"), Seat "HelmSeat",
--     Part "Deck" > Attachment "DeckSpawn1..n".
--   ReplicatedStorage > Folder "ShipControls" > Configuration "Ship_<n>" (HelmUserId, PushCount, RespawnCount,
--     DockCFrame, MoveCount, MoveCFrame).
--   Player > InputContext "ShipControls" (aktif hanya untuk juru mudi).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local GameSessionService = require(script.Parent.GameSessionService)
local WorldService = require(script.Parent.WorldService)

local ShipsConfig = Config.Ships

-- Tombol per aksi (keyboard + gamepad). Tombol layar sentuh dipasang klien (ShipController).
local BINDINGS: { [string]: { Enum.KeyCode } } = {
	SailUp = { Enum.KeyCode.W, Enum.KeyCode.Up, Enum.KeyCode.ButtonR1 },
	SailDown = { Enum.KeyCode.S, Enum.KeyCode.Down, Enum.KeyCode.ButtonL1 },
	SteerLeft = { Enum.KeyCode.A, Enum.KeyCode.Left, Enum.KeyCode.DPadLeft },
	SteerRight = { Enum.KeyCode.D, Enum.KeyCode.Right, Enum.KeyCode.DPadRight },
	LeaveHelm = { Enum.KeyCode.Space, Enum.KeyCode.E, Enum.KeyCode.ButtonB },
}

local MOVE_TIMEOUT = 2 -- detik menunggu simulasi memindahkan kapal

local ShipService = {}

local shipsFolder: Folder
local controlsFolder: Folder
local sessionShip: Model? = nil
local shipCount = 0
local handledMembers: { [Player]: boolean } = {}
local lastPush: { [Model]: number } = {}
local handledLeave: { [Model]: number } = {}

-- ===== Input =====

local function buildInputContext(player: Player)
	if player:FindFirstChild(ShipSimulation.InputContextName) then
		return
	end
	local context = Instance.new("InputContext")
	context.Name = ShipSimulation.InputContextName
	context.Priority = 2000 -- di atas kontrol karakter bawaan
	context.Sink = true -- W/A/S/D tidak menggerakkan kamera/karakter saat memegang kemudi
	context.Enabled = false
	for _, name in ShipSimulation.Actions do
		local action = Instance.new("InputAction")
		action.Name = name
		action.Type = Enum.InputActionType.Bool
		for index, keyCode in BINDINGS[name] do
			local binding = Instance.new("InputBinding")
			binding.Name = `Key{index}`
			binding.KeyCode = keyCode
			binding.Parent = action
		end
		action.Parent = context
	end
	context.Parent = player
end

local function setHelmContext(userId: number, enabled: boolean)
	local player = Players:GetPlayerByUserId(userId)
	local context = player and player:FindFirstChild(ShipSimulation.InputContextName)
	if context and context:IsA("InputContext") then
		context.Enabled = enabled
	end
end

local function setJumpEnabled(userId: number, enabled: boolean)
	local player = Players:GetPlayerByUserId(userId)
	local character = player and player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, enabled)
	end
end

-- ===== Spawn kapal =====

local function addPrompt(parent: Instance, name: string, action: string, object: string, hold: number): ProximityPrompt
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = name
	prompt.ActionText = action
	prompt.ObjectText = object
	prompt.HoldDuration = hold
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = parent
	return prompt
end

local function addPhysics(hull: BasePart, dock: CFrame)
	local physics = ShipsConfig.Physics
	local center = Instance.new("Attachment")
	center.Name = "ShipCenter"
	center.Parent = hull

	local velocity = Instance.new("LinearVelocity")
	velocity.Name = "ShipVelocity"
	velocity.Attachment0 = center
	velocity.RelativeTo = Enum.ActuatorRelativeTo.World
	velocity.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	velocity.PrimaryTangentAxis = Vector3.xAxis
	velocity.SecondaryTangentAxis = Vector3.zAxis
	velocity.PlaneVelocity = Vector2.zero
	velocity.MaxForce = physics.MaxForce
	velocity.Parent = hull

	local orientation = Instance.new("AlignOrientation")
	orientation.Name = "ShipOrientation"
	orientation.Mode = Enum.OrientationAlignmentMode.OneAttachment
	orientation.Attachment0 = center
	orientation.CFrame = dock.Rotation
	orientation.MaxTorque = physics.MaxForce
	orientation.Responsiveness = physics.UprightResponsiveness
	orientation.Parent = hull

	-- Mengapung: hanya sumbu Y yang ditahan ke permukaan laut.
	local float = Instance.new("AlignPosition")
	float.Name = "ShipFloat"
	float.Mode = Enum.PositionAlignmentMode.OneAttachment
	float.Attachment0 = center
	float.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	float.MaxAxesForce = Vector3.new(0, physics.MaxForce, 0)
	float.Position = Vector3.new(0, Config.World.SeaLevel + physics.FloatOffset, 0)
	float.Responsiveness = physics.FloatResponsiveness
	float.Parent = hull
end

local function onHelmChanged(model: Model, seat: Seat, control: Configuration, prompt: ProximityPrompt)
	local previous = (control:GetAttribute("HelmUserId") or 0) :: number
	local occupant = seat.Occupant
	local player = occupant and Players:GetPlayerFromCharacter(occupant.Parent)
	-- Hanya anggota kru sesi yang boleh memegang kemudi.
	if occupant and (not player or not GameSessionService:IsMember(player)) then
		local weld = seat:FindFirstChild("SeatWeld")
		if weld then
			weld:Destroy()
		end
		return
	end
	local userId = if player then player.UserId else 0
	if userId == previous then
		return
	end
	if previous ~= 0 then
		setHelmContext(previous, false)
		-- Tunda sejenak sebelum mengaktifkan kembali Jump agar tombol Space yang baru dilepas tidak memicu lompatan.
		task.delay(0.15, function()
			if control.Parent and control:GetAttribute("HelmUserId") ~= previous then
				setJumpEnabled(previous, true)
			end
		end)
	end
	control:SetAttribute("HelmUserId", userId)
	if userId ~= 0 then
		setJumpEnabled(userId, false)
		setHelmContext(userId, true)
	end
	prompt.Enabled = occupant == nil
	print(`[Ship] {model.Name} juru mudi: {if player then player.Name else "-"}`)
end

local function dismountHelm(model: Model)
	local seat = model:FindFirstChild("HelmSeat")
	local hull = model.PrimaryPart
	if not seat or not seat:IsA("Seat") then
		return
	end
	local occupant = seat.Occupant
	if not occupant then
		return
	end
	local character = occupant.Parent
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local weld = seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
	occupant.Sit = false
	if root and root:IsA("BasePart") and hull then
		-- Samakan kecepatan karakter dengan kapal (Y = 0) agar berdiri mulus di dek tanpa terpental/lompat.
		local r = root.Position - hull.Position
		local vel = hull.AssemblyLinearVelocity + hull.AssemblyAngularVelocity:Cross(r)
		root.AssemblyLinearVelocity = Vector3.new(vel.X, 0, vel.Z)
	end
end

local function wireShip(model: Model, control: Configuration)
	local hull = model.PrimaryPart :: BasePart
	local seat = model:FindFirstChild("HelmSeat") :: Seat

	-- Kemudi: matikan auto-sit sentuhan & tabrakan kursi agar berdiri di tempat mulus tanpa tersangkut/lompat.
	seat.CanTouch = false
	seat.CanCollide = false
	handledLeave[model] = 0

	local helmPrompt = addPrompt(seat, "HelmPrompt", "Take the Helm", "Helm", 0)
	helmPrompt.Triggered:Connect(function(player)
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if seat.Occupant or not humanoid or humanoid.Health <= 0 or not GameSessionService:IsMember(player) then
			return
		end
		seat:Sit(humanoid)
	end)
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		onHelmChanged(model, seat, control, helmPrompt)
	end)

	-- Push Ship (hanya muncul saat kandas).
	local pushPrompts = {}
	for _, name in { "PushPort", "PushStarboard" } do
		local attachment = hull:FindFirstChild(name)
		if attachment then
			local prompt = addPrompt(attachment, "PushPrompt", "Push Ship", "Stranded", 1)
			prompt.Enabled = false
			prompt.Triggered:Connect(function(player)
				local now = os.clock()
				if
					not GameSessionService:IsMember(player)
					or hull:GetAttribute("Grounded") ~= true
					or now - (lastPush[model] or 0) < ShipsConfig.Push.Cooldown
				then
					return
				end
				lastPush[model] = now
				control:SetAttribute("PushCount", ((control:GetAttribute("PushCount") or 0) :: number) + 1)
			end)
			table.insert(pushPrompts, prompt)
		end
	end
	hull:GetAttributeChangedSignal("Grounded"):Connect(function()
		local grounded = hull:GetAttribute("Grounded") == true
		for _, prompt in pushPrompts do
			prompt.Enabled = grounded
		end
	end)
end

local function spawnShip(shipId: string): Model?
	local assets = ServerStorage:FindFirstChild("Assets")
	local templates = assets and assets:FindFirstChild("Ships")
	local template = templates and templates:FindFirstChild(shipId)
	if not template or not template:IsA("Model") or not template.PrimaryPart then
		warn(`[Ship] Template kapal tidak ditemukan: ServerStorage.Assets.Ships.{shipId}`)
		return nil
	end

	shipCount += 1
	local name = `Ship_{shipCount}`
	local dock = WorldService:GetDockCFrame()

	local control = Instance.new("Configuration")
	control.Name = name
	control:SetAttribute("HelmUserId", 0)
	control:SetAttribute("PushCount", 0)
	control:SetAttribute("RespawnCount", 0)
	control:SetAttribute("MoveCount", 0)
	control:SetAttribute("DockCFrame", dock)
	control.Parent = controlsFolder

	local model = template:Clone()
	model.Name = name
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model:PivotTo(dock)
	local hull = model.PrimaryPart :: BasePart
	addPhysics(hull, dock)
	local _, yaw = dock:ToOrientation()
	hull:SetAttribute("TargetSpeed", 0)
	hull:SetAttribute("Anchored", true)
	hull:SetAttribute("Yaw", yaw)
	hull:SetAttribute("PushHandled", 0)
	hull:SetAttribute("RespawnHandled", 0)
	hull:SetAttribute("MoveHandled", 0)
	hull:SetAttribute("Health", (ShipsConfig.Stats[shipId] or ShipsConfig.Stats.StarterShip).MaxHealth)
	CollectionService:AddTag(model, ShipSimulation.Tag)
	wireShip(model, control)
	model.Parent = shipsFolder
	return model
end

-- ===== Kru =====

local function deckSpawns(model: Model): { Attachment }
	local spawns = {}
	local deck = model:FindFirstChild("Deck")
	if deck then
		for _, child in deck:GetChildren() do
			if child:IsA("Attachment") and child.Name:match("^DeckSpawn") then
				table.insert(spawns, child)
			end
		end
	end
	table.sort(spawns, function(a, b)
		return a.Name < b.Name
	end)
	return spawns
end

local function ensureDeckCarry(root: BasePart)
	if root:FindFirstChild(ShipSimulation.DeckCarryName) then
		return
	end
	local attachment = root:FindFirstChild("RootAttachment")
	if not attachment or not attachment:IsA("Attachment") then
		local created = Instance.new("Attachment")
		created.Name = "RootAttachment"
		created.Parent = root
		attachment = created
	end
	local carry = Instance.new("LinearVelocity")
	carry.Name = ShipSimulation.DeckCarryName
	carry.Attachment0 = attachment :: Attachment
	carry.RelativeTo = Enum.ActuatorRelativeTo.World
	carry.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	carry.PrimaryTangentAxis = Vector3.xAxis
	carry.SecondaryTangentAxis = Vector3.zAxis
	carry.PlaneVelocity = Vector2.zero
	carry.MaxForce = ShipsConfig.DeckCarry.MaxForce
	carry.Enabled = false
	carry.Parent = root
end

local function placeOnDeck(player: Player, character: Model)
	local model = sessionShip
	if not model then
		return
	end
	local root = character:WaitForChild("HumanoidRootPart", 10) :: BasePart?
	if not root or not character.Parent then
		return
	end
	ensureDeckCarry(root)
	local spawns = deckSpawns(model)
	if #spawns == 0 then
		return
	end
	local index = table.find(Players:GetPlayers(), player) or 1
	local spawn = spawns[(index - 1) % #spawns + 1]
	character:PivotTo(CFrame.new(spawn.WorldPosition) * model:GetPivot().Rotation)
end

local function onMember(player: Player)
	if handledMembers[player] then
		return
	end
	handledMembers[player] = true
	buildInputContext(player)
	player.CharacterAdded:Connect(function(character)
		task.defer(placeOnDeck, player, character)
	end)
	if player.Character then
		task.defer(placeOnDeck, player, player.Character)
	end
end

-- ===== Siklus =====

function ShipService:Init()
	shipsFolder = Instance.new("Folder")
	shipsFolder.Name = "Ships"
	shipsFolder.Parent = Workspace

	controlsFolder = Instance.new("Folder")
	controlsFolder.Name = ShipSimulation.ControlsFolder
	controlsFolder.Parent = ReplicatedStorage

	ShipSimulation.initialize()
end

function ShipService:Start()
	while not GameSessionService:GetSession() do
		task.wait(0.5)
	end
	sessionShip = spawnShip(ShipsConfig.DefaultShipId)

	GameSessionService.MemberJoined:Connect(onMember)
	for _, player in Players:GetPlayers() do
		if GameSessionService:IsMember(player) then
			onMember(player)
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		handledMembers[player] = nil
	end)

	-- Aksi non-prediksi pasca-simulasi: lepas kemudi mulus & respawn dermaga saat HP 0.
	RunService.PostSimulation:Connect(function()
		local model = sessionShip
		local hull = model and model.PrimaryPart
		if not model or not hull then
			return
		end
		local control = controlsFolder:FindFirstChild(model.Name)
		if not control then
			return
		end

		local leaveCount = (hull:GetAttribute("LeaveCount") or 0) :: number
		if leaveCount > (handledLeave[model] or 0) then
			handledLeave[model] = leaveCount
			dismountHelm(model)
		end

		local health = hull:GetAttribute("Health")
		local respawnCount = (control:GetAttribute("RespawnCount") or 0) :: number
		if type(health) == "number" and health <= 0 and hull:GetAttribute("RespawnHandled") == respawnCount then
			control:SetAttribute("RespawnCount", respawnCount + 1)
			print(`[Ship] {model.Name} tenggelam -> respawn di dermaga`)
		end
	end)
end

-- Kapal sesi saat ini (dipakai sistem lain: barrel, meriam, dsb.).
function ShipService:GetSessionShip(): Model?
	return sessionShip
end

-- ===== Alat uji (DevService) =====

-- Pindahkan kapal sesi ke `cframe` dan berhenti. Beda dari respawn: HP, stok, dan Treasure tidak berubah.
-- Menunggu sampai simulasi menerapkannya; false bila gagal.
function ShipService:MoveShip(cframe: CFrame): boolean
	local model = sessionShip
	local hull = model and model.PrimaryPart
	local control = model and controlsFolder:FindFirstChild(model.Name)
	if not hull or not control then
		return false
	end
	local count = ((control:GetAttribute("MoveCount") or 0) :: number) + 1
	control:SetAttribute("MoveCFrame", cframe)
	control:SetAttribute("MoveCount", count)
	local deadline = os.clock() + MOVE_TIMEOUT
	while hull:GetAttribute("MoveHandled") ~= count do
		if os.clock() > deadline then
			return false
		end
		task.wait()
	end
	return true
end

-- `ratio` 0..1 dari HP maksimum; 0 = tenggelam.
function ShipService:SetHealthRatio(ratio: number)
	local model = sessionShip
	local hull = model and model.PrimaryPart
	if model and hull then
		local stats = ShipsConfig.Stats[model:GetAttribute("ShipId") :: string] or ShipsConfig.Stats.StarterShip
		hull:SetAttribute("Health", stats.MaxHealth * ratio)
	end
end

function ShipService:PlaceOnDeck(player: Player)
	if player.Character then
		placeOnDeck(player, player.Character)
	end
end

return ShipService
