--!strict
-- ShipService (server): spawn kapal sesi di dermaga Fort, kru naik ke dek, kemudi (Helm), Push Ship, respawn.
-- Gerak kapal sendiri ada di GameShared/ShipSimulation (simulasi bersama Server Authority).
-- Kontrak (Design Backlog SH-02 & GM-03):
--   Workspace > Folder "Ships" > Model "Ship_<n>" (clone ServerStorage.Assets.Ships.<ShipId>, Tag "Ship")
--     Part "Hull" (+ Attachment "ShipCenter", LinearVelocity "ShipVelocity", AlignOrientation "ShipOrientation",
--     AlignPosition "ShipFloat", Attachment "BowProbe", "PushPort", "PushStarboard"), Seat "HelmSeat",
--     Part "Deck" > Attachment "DeckSpawn1..n".
--   ReplicatedStorage > Folder "ShipControls" > Configuration "Ship_<n>" (HelmUserId, PushCount, RespawnCount,
--     DockCFrame, MoveCount, MoveCFrame, Health, MaxHealth, Auto* = autopilot, lihat ShipSimulation).
--   Player > InputContext "ShipControls" (aktif hanya untuk juru mudi).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipPartsTypes = require(ReplicatedStorage.Shared.Config.ShipPartsConfig)
local ShipsTypes = require(ReplicatedStorage.Shared.Config.ShipsConfig)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local Interaction = require(script.Parent.Parent.Interaction)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local SeatExit = require(script.Parent.Parent.World.SeatExit)
local Seabed = require(script.Parent.Parent.World.Seabed)
local ShipLadders = require(script.Parent.Parent.World.ShipLadders)
local ShipParts = require(script.Parent.Parent.World.ShipParts)
local ShipPhysics = require(script.Parent.Parent.World.ShipPhysics)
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

local REPLACE_DELAY = 0.5 -- detik kapal lama masih ada, supaya sistem lain sempat memindahkan isinya
local MOVE_TIMEOUT = 2 -- detik menunggu simulasi memindahkan kapal

local ShipService = {}
ShipService.Critical = true

local sunkEvent = Instance.new("BindableEvent")
-- () kapal sesi tenggelam: kembali ke dermaga dengan HP penuh. Sistem lain mengosongkan stok, lubang, dan Treasure.
ShipService.Sunk = sunkEvent.Event

local replacedEvent = Instance.new("BindableEvent")
-- (old: Model) kapal sesi diganti kapal lain (ChangeShip); GetSessionShip & GetStats sudah memberi kapal baru. `old`
-- dihapus sesaat kemudian: pindahkan apa pun yang menempel padanya.
ShipService.Replaced = replacedEvent.Event

local partsChangedEvent = Instance.new("BindableEvent")
-- () komponen kapal sesi diganti (SetParts).
ShipService.PartsChanged = partsChangedEvent.Event

local helmTakenEvent = Instance.new("BindableEvent")
-- (player) kemudi baru saja diduduki pemain.
ShipService.HelmTaken = helmTakenEvent.Event

local shipsFolder: Folder
local controlsFolder: Folder
local sessionShip: Model? = nil
local testShip: Model? = nil -- kapal uji panel DEV; berlayar sendiri, tanpa HP & stok
local equippedParts: ShipPartsTypes.Parts = {} -- komponen pilihan kru; ikut pindah saat kapalnya diganti
local shipCount = 0
local lastPush: { [Model]: number } = {}
local handledLeave: { [Model]: number } = {}
local strandedTime = 0 -- lama memaksa berlayar saat kandas yang belum dihitung jadi damage (dtk)

local function sessionControl(): Configuration?
	local control = sessionShip and controlsFolder:FindFirstChild(sessionShip.Name)
	return if control and control:IsA("Configuration") then control else nil
end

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

local function addPrompt(
	parent: Instance,
	name: string,
	action: string,
	object: string,
	reach: number,
	hold: number?
): ProximityPrompt
	return Prompts.create(parent, {
		Name = name,
		ActionText = action,
		ObjectText = object,
		HoldDuration = hold or 0,
		MaxActivationDistance = reach,
	})
end

local function onHelmChanged(model: Model, seat: Seat, control: Configuration, prompt: ProximityPrompt)
	local previous = (control:GetAttribute("HelmUserId") or 0) :: number
	local occupant = seat.Occupant
	local player = occupant and Players:GetPlayerFromCharacter(occupant.Parent)
	-- Hanya anggota kru sesi yang boleh memegang kemudi.
	if occupant and (not player or not GameSessionService:IsMember(player)) then
		SeatExit.eject(seat)
		return
	end
	local userId = if player then player.UserId else 0
	if userId == previous then
		return
	end
	if previous ~= 0 then
		setHelmContext(previous, false)
		-- Tunda sejenak sebelum mengaktifkan kembali Jump agar tombol Space yang baru dilepas tidak memicu lompatan.
		task.delay(ShipsConfig.JumpRestoreDelay, function()
			if control.Parent and control:GetAttribute("HelmUserId") ~= previous then
				setJumpEnabled(previous, true)
			end
		end)
	end
	control:SetAttribute("HelmUserId", userId)
	if userId ~= 0 then
		setJumpEnabled(userId, false)
		setHelmContext(userId, true)
		helmTakenEvent:Fire(player)
	end
	prompt.Enabled = occupant == nil
	print(`[Ship] {model.Name} juru mudi: {if player then player.Name else "-"}`)
end

local function dismountHelm(model: Model)
	local seat = model:FindFirstChild("HelmSeat")
	if seat and seat:IsA("Seat") and model.PrimaryPart then
		SeatExit.leave(seat, model.PrimaryPart)
	end
end

local function wireShip(model: Model, control: Configuration)
	local hull = model.PrimaryPart :: BasePart
	local seat = model:FindFirstChild("HelmSeat") :: Seat

	-- Kemudi: matikan auto-sit sentuhan & tabrakan kursi agar berdiri di tempat mulus tanpa tersangkut/lompat.
	seat.CanTouch = false
	seat.CanCollide = false
	handledLeave[model] = 0

	local helmPrompt = addPrompt(seat, "HelmPrompt", "Take the Helm", "Helm", ShipsConfig.HelmPromptDistance)
	helmPrompt.Triggered:Connect(function(player)
		local _, humanoid = CharacterCheck.aliveRoot(player)
		if
			seat.Occupant
			or not humanoid
			or not Interaction.canUse(player, seat.Position, ShipsConfig.HelmPromptDistance)
		then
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
		if attachment and attachment:IsA("Attachment") then
			local prompt = addPrompt(
				attachment,
				"PushPrompt",
				"Push Ship",
				"Stranded",
				ShipsConfig.Push.ActivationDistance,
				ShipsConfig.Push.HoldDuration
			)
			prompt.Enabled = false
			prompt.Triggered:Connect(function(player)
				local now = os.clock()
				if
					not Interaction.canUse(player, attachment.WorldPosition, ShipsConfig.Push.ActivationDistance)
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

-- `dock` = tempat muncul sekaligus tempat kembali. `model` belum berada di Workspace.
local function launchShip(model: Model, shipId: string, dock: CFrame): Model
	shipCount += 1
	local name = `Ship_{shipCount}`

	local control = Instance.new("Configuration")
	control.Name = name
	control:SetAttribute("HelmUserId", 0)
	control:SetAttribute("PushCount", 0)
	control:SetAttribute("RespawnCount", 0)
	control:SetAttribute("MoveCount", 0)
	control:SetAttribute("DockCFrame", dock)
	local maxHealth = (ShipsConfig.Stats[shipId] or ShipsConfig.Stats.StarterShip).MaxHealth
	control:SetAttribute("Health", maxHealth)
	control:SetAttribute("MaxHealth", maxHealth)
	control.Parent = controlsFolder

	model.Name = name
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model:PivotTo(dock)
	local hull = model.PrimaryPart :: BasePart
	ShipPhysics.attach(hull, dock)
	Seabed.ignoreShip(model)
	local _, yaw = dock:ToOrientation()
	hull:SetAttribute("TargetSpeed", 0)
	hull:SetAttribute("Anchored", true)
	hull:SetAttribute("Yaw", yaw)
	hull:SetAttribute("PushHandled", 0)
	hull:SetAttribute("RespawnHandled", 0)
	hull:SetAttribute("MoveHandled", 0)
	CollectionService:AddTag(model, ShipSimulation.Tag)
	wireShip(model, control)
	ShipLadders.wire(model)
	model.Parent = shipsFolder
	return model
end

local function statsOf(shipId: any): ShipsTypes.ShipStats
	return ShipsConfig.Stats[if type(shipId) == "string" then shipId else ShipsConfig.DefaultShipId]
		or ShipsConfig.Stats[ShipsConfig.DefaultShipId]
end

-- Titik sandar kapal ini di dermaga Fort.
local function dockFor(shipId: any): CFrame
	return WorldService:GetDockCFrame() * CFrame.new(statsOf(shipId).DockShift)
end

local function spawnShip(shipId: string): Model?
	local template = AssetStore.find("Ships", shipId)
	if not template then
		warn(`[Ship] Template kapal tidak ditemukan: ServerStorage.Assets.Ships.{shipId}`)
		return nil
	end
	local model = template:Clone()
	if next(equippedParts) then
		ShipParts.dress(model, shipId, equippedParts)
	end
	return launchShip(model, shipId, dockFor(shipId))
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
	if RunService:IsStudio() then
		ShipParts.warnMissingLiveries()
	end
end

function ShipService:Start()
	while not GameSessionService:GetSession() do
		task.wait(0.5)
	end
	sessionShip = spawnShip(ShipsConfig.DefaultShipId)

	GameSessionService:OnMember(onMember)

	-- Aksi non-prediksi pasca-simulasi: lepas kemudi mulus & kerusakan karena memaksa berlayar saat kandas.
	RunService.PostSimulation:Connect(function(dt: number)
		for ship, handled in handledLeave do
			local shipHull = ship.PrimaryPart
			local leaveCount = if shipHull then (shipHull:GetAttribute("LeaveCount") or 0) :: number else 0
			if leaveCount > handled then
				handledLeave[ship] = leaveCount
				dismountHelm(ship)
			end
		end

		local hull = sessionShip and sessionShip.PrimaryPart
		if not hull then
			return
		end

		if
			hull:GetAttribute("Grounded") == true
			and hull:GetAttribute("Speed") == 0
			and ((hull:GetAttribute("TargetSpeed") or 0) :: number) > 0
		then
			strandedTime += dt
			if strandedTime >= ShipsConfig.Grounding.DamageInterval then
				ShipService:ChangeHealth(-ShipsConfig.Grounding.DamagePerSecond * strandedTime)
				strandedTime = 0
			end
		end
	end)
end

-- Tunggu kapal sesi muncul (dipakai saat Start sistem lain).
function ShipService:WaitForShip(): (Model, BasePart)
	while not sessionShip do
		task.wait(0.5)
	end
	local model = sessionShip :: Model
	return model, model.PrimaryPart :: BasePart
end

-- Kapal sesi saat ini (dipakai sistem lain: barrel, meriam, dsb.).
function ShipService:GetSessionShip(): Model?
	return sessionShip
end

-- Stat kapal sesi (Config.Ships.Stats).
function ShipService:GetStats(): ShipsTypes.ShipStats
	return statsOf(sessionShip and sessionShip:GetAttribute("ShipId"))
end

-- Meriam yang dipakai kapal sesi: komponen pilihan kru, atau bawaan kapalnya.
function ShipService:GetCannonId(): string
	return equippedParts.Cannon or ShipService:GetStats().CannonId
end

-- Ganti komponen kapal sesi (Config.ShipParts). Slot yang tidak diisi kembali ke bawaan kapalnya.
function ShipService:SetParts(parts: ShipPartsTypes.Parts)
	equippedParts = table.clone(parts)
	if sessionShip then
		ShipParts.dress(sessionShip, sessionShip:GetAttribute("ShipId") :: string, equippedParts)
	end
	partsChangedEvent:Fire()
end

-- Tempat kapal sesi bersandar di dermaga Fort.
function ShipService:GetDockCFrame(): CFrame
	return dockFor(sessionShip and sessionShip:GetAttribute("ShipId"))
end

-- Ganti kapal sesi: kapal baru menunggu di dermaga dengan HP penuh, dan yang sedang di kapal lama ikut pindah.
-- false bila cetakannya tidak ada atau kapal itu sudah dipakai.
function ShipService:ChangeShip(shipId: string): boolean
	local old = sessionShip
	local oldHull = old and old.PrimaryPart
	if not old or not oldHull or old:GetAttribute("ShipId") == shipId or not ShipsConfig.Stats[shipId] then
		return false
	end
	local aboard: { Player } = {}
	for _, player in GameSessionService:GetMembers() do
		local root = CharacterCheck.aliveRoot(player)
		if root and ShipSimulation.isAboard(old, oldHull, root.Position) then
			table.insert(aboard, player)
		end
	end
	local new = spawnShip(shipId)
	if not new then
		return false
	end
	-- Keduanya bersandar di tempat yang sama: kapal lama berhenti bertabrakan supaya tidak mendorong yang baru.
	CollectionService:RemoveTag(old, ShipSimulation.Tag)
	for _, part in old:GetDescendants() do
		if part:IsA("BasePart") then
			part.CanCollide = false
		end
	end
	dismountHelm(old)
	handledLeave[old], lastPush[old] = nil, nil
	strandedTime = 0
	sessionShip = new
	replacedEvent:Fire(old)
	task.wait(REPLACE_DELAY) -- pemain sudah berdiri dari kursi kemudi & meriam
	for _, player in aboard do
		ShipService:PlaceOnDeck(player)
	end
	local control = controlsFolder:FindFirstChild(old.Name)
	old:Destroy()
	if control then
		control:Destroy()
	end
	return true
end

function ShipService:GetHealth(): (number, number)
	local control = sessionControl()
	if not control then
		return 0, 0
	end
	return control:GetAttribute("Health") :: number, control:GetAttribute("MaxHealth") :: number
end

-- Satu-satunya pintu mengubah HP kapal (negatif = rusak). HP habis = tenggelam: kapal kembali ke dermaga dengan
-- HP penuh dan sinyal Sunk menyala. true bila tenggelam karena perubahan ini.
function ShipService:ChangeHealth(delta: number): boolean
	local control = sessionControl()
	if not control then
		return false
	end
	local maxHealth = control:GetAttribute("MaxHealth") :: number
	local health = math.clamp((control:GetAttribute("Health") :: number) + delta, 0, maxHealth)
	local sunk = health <= 0
	if sunk then
		control:SetAttribute("RespawnCount", ((control:GetAttribute("RespawnCount") or 0) :: number) + 1)
		health = maxHealth
		print(`[Ship] {control.Name} tenggelam -> respawn di dermaga`)
	end
	control:SetAttribute("Health", health)
	if sunk then
		sunkEvent:Fire()
	end
	return sunk
end

-- ===== Autopilot (ShipOrderService) =====

-- Pemain yang memegang kemudi.
function ShipService:GetHelmsman(): Player?
	local control = sessionControl()
	local userId = if control then (control:GetAttribute("HelmUserId") or 0) :: number else 0
	return if userId ~= 0 then Players:GetPlayerByUserId(userId) else nil
end

-- Turunkan juru mudi dengan mulus (menyerahkan kemudi ke autopilot).
function ShipService:ReleaseHelm()
	if sessionShip then
		dismountHelm(sessionShip)
	end
end

-- Arah (yaw) & kecepatan tujuan. Berlaku ApplyDelay kemudian di server dan klien sekaligus; tidak dipakai selama ada
-- juru mudi.
function ShipService:SetAutopilot(yaw: number, speed: number)
	local control = sessionControl()
	local hull = sessionShip and sessionShip.PrimaryPart
	if not control or not hull then
		return
	end
	local now = time()
	local previousYaw, previousSpeed: number
	if control:GetAttribute("AutoOn") == true then
		local prefix = if now >= ((control:GetAttribute("AutoAt") or 0) :: number) then "Auto" else "AutoPrev"
		previousYaw = control:GetAttribute(`{prefix}Yaw`) :: number
		previousSpeed = control:GetAttribute(`{prefix}Speed`) :: number
	else
		previousYaw = (hull:GetAttribute("Yaw") or yaw) :: number
		previousSpeed = (hull:GetAttribute("TargetSpeed") or 0) :: number
	end
	control:SetAttribute("AutoPrevYaw", previousYaw)
	control:SetAttribute("AutoPrevSpeed", previousSpeed)
	control:SetAttribute("AutoYaw", yaw)
	control:SetAttribute("AutoSpeed", speed)
	control:SetAttribute("AutoAt", now + Config.ShipOrders.ApplyDelay)
	control:SetAttribute("AutoOn", true)
end

function ShipService:ClearAutopilot()
	local control = sessionControl()
	if control then
		control:SetAttribute("AutoOn", false)
	end
end

-- Kandas: dorong kapal mundur, sama seperti prompt Push Ship.
function ShipService:PushOff()
	local control = sessionControl()
	if control then
		control:SetAttribute("PushCount", ((control:GetAttribute("PushCount") or 0) :: number) + 1)
	end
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

-- Luncurkan `model` sebagai kapal kedua yang bisa dikemudikan (menggantikan kapal uji sebelumnya). Kapal sesi tidak
-- berubah. Mengembalikan titik di deknya.
function ShipService:LaunchTestShip(model: Model, shipId: string, cframe: CFrame): Vector3
	local previous = testShip
	if previous then
		local control = controlsFolder:FindFirstChild(previous.Name)
		dismountHelm(previous)
		handledLeave[previous] = nil
		previous:Destroy()
		if control then
			control:Destroy()
		end
	end
	local launched = launchShip(model, shipId, cframe)
	testShip = launched
	local spawn = deckSpawns(launched)[1]
	return if spawn then spawn.WorldPosition else cframe.Position
end

-- `ratio` 0..1 dari HP maksimum; 0 = tenggelam.
function ShipService:SetHealthRatio(ratio: number)
	local control = sessionControl()
	if control then
		local health = control:GetAttribute("Health") :: number
		ShipService:ChangeHealth((control:GetAttribute("MaxHealth") :: number) * ratio - health)
	end
end

-- Titik di dek tempat pemain pertama muncul (dunia); nil bila kapal belum siap.
function ShipService:GetDeckSpot(): Vector3?
	local spawn = if sessionShip then deckSpawns(sessionShip)[1] else nil
	return if spawn then spawn.WorldPosition else nil
end

function ShipService:PlaceOnDeck(player: Player)
	if player.Character then
		placeOnDeck(player, player.Character)
	end
end

return ShipService
