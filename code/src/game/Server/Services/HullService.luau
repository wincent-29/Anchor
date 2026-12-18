--!strict
-- HullService: kerusakan per bagian hull, lubang air, kebocoran (DOT), tambal dengan Wood, dan pemulihan HP kapal.
-- Damage meriam/musuh lewat CombatService (tim "Crew") -> bagian terdekat dari titik kena (merembet bila penuh).
-- HP kapal selalu berkurang penuh lewat ShipService:ChangeHealth; lubang hanya menentukan bocor & tambal.
-- Kontrak: Kapal > Part "HullHole" (Tag "HullHole", Attribute Level & Section, anak Part "HullHoleSide" dan
--   ProximityPrompt "RepairPrompt" + ParticleEmitter "Splash").
-- Status HUD: ReplicatedStorage > Configuration "ShipHull" (Attribute Holes, Levels, Recovering).
-- Pesan gagal: Remote GameNotify { Type = "RepairFailed", Error = "NoWood" }.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CombatService = require(script.Parent.CombatService)
local GameSessionService = require(script.Parent.GameSessionService)
local InventoryService = require(script.Parent.InventoryService)
local ShipService = require(script.Parent.ShipService)

local HullConfig = Config.Hull
local Visual = HullConfig.Visual
local WOOD = "Wood"
local EPSILON = 1e-3

local HullService = {}

local ship: Model
local hull: BasePart
local control: Configuration?
local status: Configuration
local sections: { any } = {} -- ShipsConfig.HullSection
local sectionHealth = 1
local damage: { number } = {} -- kerusakan tiap bagian 0..sectionHealth
local holeParts: { [number]: BasePart } = {}
local lastHealth = 0
local lastDamageTime = 0
local recovering = false

local function unitHealth(): number
	return sectionHealth / HullConfig.HoleLevels
end

local function levelOf(index: number): number
	local value = damage[index] or 0
	if value <= EPSILON then
		return 0
	end
	return math.min(HullConfig.HoleLevels, math.ceil(value / unitHealth() - EPSILON))
end

local function totalLevels(): (number, number)
	local holes, levels = 0, 0
	for index = 1, #sections do
		local level = levelOf(index)
		if level > 0 then
			holes += 1
			levels += level
		end
	end
	return holes, levels
end

local function publishStatus()
	local holes, levels = totalLevels()
	status:SetAttribute("Holes", holes)
	status:SetAttribute("Levels", levels)
	status:SetAttribute("Recovering", recovering)
end

local function respawnCount(): number
	local value = control and control:GetAttribute("RespawnCount")
	return if type(value) == "number" then value else 0
end

-- Catat HP sekarang sebagai acuan deteksi kerusakan dari luar (kandas dsb.).
local function syncHealth()
	local health = ShipService:GetHealth()
	lastHealth = health
end

local function changeHealth(delta: number)
	ShipService:ChangeHealth(delta)
	syncHealth()
end

-- ===== Tampilan lubang =====

local function discDiameter(level: number): number
	return Visual.DiscBaseDiameter + (level - 1) * Visual.DiscStepDiameter
end

local function weld(part: BasePart, offset: CFrame)
	local joint = Instance.new("Weld")
	joint.Part0 = hull
	joint.Part1 = part
	joint.C0 = offset
	joint.Parent = part
	part.CFrame = hull.CFrame * offset
end

local function newDisc(name: string): Part
	local disc = Instance.new("Part")
	disc.Name = name
	disc.Shape = Enum.PartType.Cylinder
	disc.Material = Enum.Material.SmoothPlastic
	disc.Color = Visual.Color
	disc.Anchored = false
	disc.CanCollide = false
	disc.CanQuery = false
	disc.CanTouch = false
	disc.CastShadow = false
	disc.Massless = true
	return disc
end

local function applyLevel(disc: BasePart, level: number)
	local diameter = discDiameter(level)
	disc.Size = Vector3.new(Visual.DiscThickness, diameter, diameter)
	disc:SetAttribute("Level", level)
	local side = disc:FindFirstChild("HullHoleSide")
	if side and side:IsA("BasePart") then
		local sideDiameter = diameter * Visual.SideDiscScale
		side.Size = Vector3.new(Visual.DiscThickness, sideDiameter, sideDiameter)
	end
	local splash = disc:FindFirstChild("Splash")
	if splash and splash:IsA("ParticleEmitter") then
		splash.Rate = Visual.SplashRateBase + Visual.SplashRatePerLevel * level
		local speed = Visual.SplashSpeedBase + Visual.SplashSpeedPerLevel * level
		splash.Speed = NumberRange.new(speed * 0.7, speed)
	end
end

local refreshSection: (index: number) -> ()

local function onRepairTriggered(player: Player, index: number)
	if not GameSessionService:IsMember(player) or CharacterCheck.isSeated(player) then
		return
	end
	local disc = holeParts[index]
	local level = levelOf(index)
	if not disc or level <= 0 then
		return
	end
	if
		not CharacterCheck.isNear(
			player,
			disc.Position,
			HullConfig.Repair.ActivationDistance + HullConfig.Repair.DistanceTolerance
		)
	then
		return
	end

	local perLevel = HullConfig.Repair.WoodPerLevel
	local fixed = math.min(level, math.floor(InventoryService:GetAmount(player, WOOD) / perLevel))
	if fixed <= 0 then
		Net.event("GameNotify"):FireClient(player, { Type = "RepairFailed", Error = "NoWood" })
		return
	end
	if not InventoryService:Remove(player, WOOD, fixed * perLevel) then
		return
	end
	-- Pemain lain bisa menambal bagian yang sama selama kita menunggu; jangan melebihi level sekarang.
	local current = levelOf(index)
	fixed = math.min(fixed, current)
	damage[index] = (current - fixed) * unitHealth()
	PlayerDataService:IncrementStat(player, "Repairs", fixed)
	refreshSection(index)
	publishStatus()
end

local function buildHole(index: number, level: number)
	local section = sections[index]
	local disc = newDisc("HullHole")
	disc:SetAttribute("Section", index)
	CollectionService:AddTag(disc, "HullHole")

	-- Sumbu silinder = X; diputar 90 derajat di Z agar sumbu = atas dan cakram rebah di dek.
	local deckOffset = CFrame.new(section.Hole + Vector3.new(0, Visual.DiscLift + Visual.DiscThickness / 2, 0))
		* CFrame.Angles(0, 0, math.pi / 2)
	weld(disc, deckOffset)

	local side = newDisc("HullHoleSide")
	local outward = if section.Center.X < 0 then -1 else 1
	weld(
		side,
		CFrame.new(
			section.Center.X + outward * (Visual.DiscLift + Visual.DiscThickness / 2),
			section.Center.Y + Visual.SideDiscHeight,
			section.Center.Z
		)
	)
	side.Parent = disc

	-- Sumbu X cakram setelah diputar = atas dunia, jadi "Right" = semburan ke atas.
	local splash = Instance.new("ParticleEmitter")
	splash.Name = "Splash"
	splash.EmissionDirection = Enum.NormalId.Right
	splash.Color = ColorSequence.new(Visual.SplashColor)
	splash.Lifetime = NumberRange.new(0.5, 0.9)
	splash.SpreadAngle = Vector2.new(22, 22)
	splash.Acceleration = Vector3.new(0, -28, 0)
	splash.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(1, 0.1),
	})
	splash.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	splash.LightEmission = 0.3
	splash.Parent = disc

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "RepairPrompt"
	prompt.ActionText = "Repair"
	prompt.ObjectText = "Hole"
	prompt.KeyboardKeyCode = HullConfig.Repair.Key
	prompt.HoldDuration = HullConfig.Repair.HoldDuration
	prompt.MaxActivationDistance = HullConfig.Repair.ActivationDistance
	prompt.RequiresLineOfSight = false
	prompt.Parent = disc
	prompt.Triggered:Connect(function(player)
		onRepairTriggered(player, index)
	end)

	applyLevel(disc, level)
	disc.Parent = ship
	holeParts[index] = disc
end

refreshSection = function(index: number)
	local level = levelOf(index)
	local existing = holeParts[index]
	if level <= 0 then
		if existing then
			existing:Destroy()
			holeParts[index] = nil
		end
		return
	end
	if existing then
		applyLevel(existing, level)
	else
		buildHole(index, level)
	end
end

local function refreshAll()
	for index = 1, #sections do
		refreshSection(index)
	end
	publishStatus()
end

-- ===== Damage =====

-- Urutan bagian dari yang pusatnya terdekat ke `localPoint`.
local function orderedByDistance(localPoint: Vector3): { number }
	local order: { number } = {}
	for index = 1, #sections do
		order[index] = index
	end
	table.sort(order, function(a, b)
		return (sections[a].Center - localPoint).Magnitude < (sections[b].Center - localPoint).Magnitude
	end)
	return order
end

local function spreadDamage(localPoint: Vector3, amount: number)
	local remaining = amount
	for _, index in orderedByDistance(localPoint) do
		if remaining <= 0 then
			break
		end
		local take = math.min(sectionHealth - damage[index], remaining)
		if take > 0 then
			damage[index] += take
			remaining -= take
		end
	end
end

-- true bila kapal tenggelam karena damage ini.
local function applyHit(worldPosition: Vector3, amount: number): boolean
	local before = respawnCount()
	spreadDamage(hull.CFrame:PointToObjectSpace(worldPosition), amount)
	lastDamageTime = os.clock()
	changeHealth(-amount)
	local sunk = respawnCount() > before
	if sunk then
		table.clear(damage)
		for index = 1, #sections do
			damage[index] = 0
		end
	end
	refreshAll()
	return sunk
end

function HullService:DamageRandom(amount: number)
	if #sections == 0 or amount <= 0 then
		return
	end
	local section = sections[math.random(1, #sections)]
	applyHit(hull.CFrame:PointToWorldSpace(section.Center), amount)
end

-- Lubang yang terbuka, tingkat tertinggi dulu. Position = tempat menambal, lokal Hull.
function HullService:GetHoles(): { { Index: number, Level: number, Position: Vector3 } }
	local holes = {}
	for index, section in sections do
		local level = levelOf(index)
		if level > 0 then
			table.insert(holes, { Index = index, Level = level, Position = section.Hole })
		end
	end
	table.sort(holes, function(a, b)
		return if a.Level == b.Level then a.Index < b.Index else a.Level > b.Level
	end)
	return holes
end

-- Turunkan lubang satu tingkat (kru AI). Biaya Wood diurus pemanggil; false bila sudah tertutup.
function HullService:Patch(index: number): boolean
	local level = levelOf(index)
	if level <= 0 then
		return false
	end
	damage[index] = (level - 1) * unitHealth()
	refreshSection(index)
	publishStatus()
	return true
end

function HullService:RepairAll()
	for index = 1, #sections do
		damage[index] = 0
	end
	refreshAll()
end

-- ===== Bocor & pemulihan =====

local function tick(dt: number)
	local health, maxHealth = ShipService:GetHealth()
	if health < lastHealth - EPSILON then
		lastDamageTime = os.clock() -- kerusakan dari luar HullService (mis. kandas)
	end

	local _, levels = totalLevels()
	if levels > 0 then
		recovering = false
		lastDamageTime = os.clock()
		local before = respawnCount()
		changeHealth(-(levels * HullConfig.LeakPerLevel * dt))
		if respawnCount() > before then
			HullService:RepairAll()
		end
	else
		health, maxHealth = ShipService:GetHealth()
		recovering = health < maxHealth - EPSILON and os.clock() - lastDamageTime >= HullConfig.Recovery.Delay
		if recovering then
			changeHealth(HullConfig.Recovery.HealthPerSecond * dt)
		else
			lastHealth = health
		end
	end
	publishStatus()
end

function HullService:Init()
	status = Instance.new("Configuration")
	status.Name = "ShipHull"
	status:SetAttribute("Holes", 0)
	status:SetAttribute("Levels", 0)
	status:SetAttribute("Recovering", false)
	status.Parent = ReplicatedStorage
end

function HullService:Start()
	local found = ShipService:GetSessionShip()
	while not found do
		task.wait(0.5)
		found = ShipService:GetSessionShip()
	end
	ship = found
	local primary = ship.PrimaryPart
	while not primary do
		task.wait(0.2)
		primary = ship.PrimaryPart
	end
	hull = primary

	local stats = ShipService:GetStats()
	sections = stats.Sections
	sectionHealth = stats.SectionHealth
	for index = 1, #sections do
		damage[index] = 0
	end

	local controls = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder)
	local shipControl = controls:WaitForChild(ship.Name)
	if shipControl:IsA("Configuration") then
		control = shipControl
		shipControl:GetAttributeChangedSignal("RespawnCount"):Connect(function()
			HullService:RepairAll()
			syncHealth()
		end)
	end
	syncHealth()
	lastDamageTime = os.clock() - HullConfig.Recovery.Delay

	CombatService:Register(ship, {
		Team = "Crew",
		Damage = function(amount, hit)
			return applyHit(hit.Position, amount)
		end,
	})

	local last = os.clock()
	while ship.Parent do
		task.wait(HullConfig.TickInterval)
		local now = os.clock()
		tick(now - last)
		last = now
	end
end

return HullService
