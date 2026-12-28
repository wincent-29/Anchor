--!strict
-- EnemyFactory: membangun model greybox musuh (darat & kapal) dan menyiapkan folder + CollisionGroup.
-- Kontrak (dibaca subagent C & EnemyController):
--   Workspace > World > Folder "Enemies" > Model musuh. Tag "Enemy" (darat) / "EnemyShip" (kapal).
--   Attribute Model: EnemyId, DisplayName, Health, MaxHealth, Attacking (hanya darat), Layer.
--   Darat: Part "HumanoidRootPart" (tak terlihat), "Body" (warna Config; memerah saat Attacking), "Head", Humanoid.
--   Darat bermodel: cetakan ServerStorage.Assets.Enemies.<EnemyId> (perakit: assets/generators/EnemyRigs.luau) = badan R15
--   ber-Motor6D + Model "Weapon"; tanpa "Body" (EnemyController memakai Highlight). Belum ada cetakan = greybox di atas.
--   Kapal greybox: PrimaryPart "Hull" + Mast, Sail, Deck, Cannon (dilas, Massless). Kapal bermodel: cetakan
--   ServerStorage.Assets.EnemyShips.<definition.Model atau ShipId> (perakit: assets/generators/EnemyShips.luau), Attachment "Muzzle" di Hull.

local CollectionService = game:GetService("CollectionService")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemiesTypes = require(ReplicatedStorage.Shared.Config.EnemiesConfig)
local LayerValue = require(script.Parent.Parent.World.LayerValue)

local EnemiesConfig = Config.Enemies
local LandSpawn = EnemiesConfig.LandSpawn
local ShipSpawn = EnemiesConfig.ShipSpawn

local EnemyFactory = {}

EnemyFactory.LandTag = "Enemy"
EnemyFactory.ShipTag = "EnemyShip"
EnemyFactory.LandGroup = "Enemy"
EnemyFactory.CrewGroup = "CrewAi"
EnemyFactory.GateGroup = "FortGate"

local groupsReady = false

-- Musuh darat dan kru AI tidak saling dorong; kru AI menembus gerbang Fortress (hanya musuh & pemain yang tertahan). Kapal musuh tidak butuh grup: semua partnya CanCollide = false (kapal pemain aman
-- dari lontaran) tetapi tetap di grup Default, karena grup yang mengabaikan Default juga mengabaikan raycast peluru.
function EnemyFactory.ensureCollisionGroups()
	if groupsReady then
		return
	end
	groupsReady = true
	local land, crew, gate = EnemyFactory.LandGroup, EnemyFactory.CrewGroup, EnemyFactory.GateGroup
	for _, group in { land, crew, gate } do
		PhysicsService:RegisterCollisionGroup(group)
	end
	PhysicsService:CollisionGroupSetCollidable(land, land, false)
	PhysicsService:CollisionGroupSetCollidable(crew, crew, false)
	PhysicsService:CollisionGroupSetCollidable(crew, land, false)
	PhysicsService:CollisionGroupSetCollidable(crew, gate, false)
end

-- Folder tempat semua musuh (di luar Landmasses agar kapal tidak menganggapnya daratan).
function EnemyFactory.folder(): Folder
	local world = Workspace:FindFirstChild("World")
	if not world then
		world = Instance.new("Folder")
		world.Name = "World"
		world.Parent = Workspace
	end
	local folder = world:FindFirstChild("Enemies")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "Enemies"
		folder.Parent = world
	end
	return folder :: Folder
end

-- HP x pengali layer (layer tanpa angka memakai layer di bawahnya) x pengali ukuran kru (CrewScaling.enemyHealth).
function EnemyFactory.scaledHealth(
	base: number,
	layer: number,
	crewMultiplier: number,
	layerHealth: { [number]: number }?
): number
	return math.ceil(base * LayerValue.get(layerHealth or EnemiesConfig.LayerHealth, layer, 1) * crewMultiplier)
end

local function part(name: string, size: Vector3, color: Color3, group: string): Part
	local result = Instance.new("Part")
	result.Name = name
	result.Size = size
	result.Color = color
	result.Material = Enum.Material.SmoothPlastic
	result.TopSurface = Enum.SurfaceType.Smooth
	result.BottomSurface = Enum.SurfaceType.Smooth
	result.CanCollide = false
	result.CanTouch = false
	result.Massless = true
	result.CollisionGroup = group
	return result
end

local function weld(root: BasePart, other: BasePart, offset: CFrame)
	local joint = Instance.new("Weld")
	joint.Part0 = root
	joint.Part1 = other
	joint.C0 = offset
	joint.Parent = other
end

local function findTemplate(folderName: string, id: string): Model?
	local assets = ServerStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild(folderName)
	local template = folder and folder:FindFirstChild(id)
	return if template and template:IsA("Model") and template.PrimaryPart then template else nil
end

-- Cetakan model jadi; nil = masih greybox.
function EnemyFactory.template(enemyId: string): Model?
	return findTemplate("Enemies", enemyId)
end

-- Tinggi pusat HumanoidRootPart dari tanah.
function EnemyFactory.rootHeight(enemyId: string, definition: EnemiesTypes.LandEnemy): number
	if definition.Height and EnemyFactory.template(enemyId) then
		return definition.Height * LandSpawn.RigRootRatio
	end
	return definition.BodySize.Y / 2
end

-- Greybox: satu balok badan + kepala.
local function greybox(enemyId: string, definition: EnemiesTypes.LandEnemy, position: Vector3, yaw: number): Model
	local model = Instance.new("Model")
	model.Name = enemyId
	local group = EnemyFactory.LandGroup
	local bodySize = definition.BodySize
	local rootSize = Vector3.new(LandSpawn.RootSize.X, math.min(LandSpawn.RootSize.Y, bodySize.Y), LandSpawn.RootSize.Z)
	local root = part("HumanoidRootPart", rootSize, definition.Color, group)
	root.Transparency = 1
	root.CanCollide = true
	root.Massless = false

	local body = part("Body", bodySize, definition.Color, group)
	local headSize = LandSpawn.HeadSize
	local head = part("Head", Vector3.one * headSize, definition.HeadColor, group)

	local center = position + Vector3.new(0, bodySize.Y / 2 + LandSpawn.SpawnLift, 0)
	local rootCFrame = CFrame.new(center) * CFrame.Angles(0, yaw, 0)
	root.CFrame = rootCFrame
	body.CFrame = rootCFrame
	head.CFrame = rootCFrame * CFrame.new(0, bodySize.Y / 2 + headSize / 2, 0)
	weld(root, body, CFrame.identity)
	weld(root, head, CFrame.new(0, bodySize.Y / 2 + headSize / 2, 0))
	root.Parent = model
	body.Parent = model
	head.Parent = model
	if definition.ArmorColor then
		local plate = LandSpawn.ArmorPlate
		local size =
			Vector3.new(bodySize.X + plate.Outset * 2, bodySize.Y * plate.Height, bodySize.Z + plate.Outset * 2)
		local chest = part("Armor", size, definition.ArmorColor, group)
		local offset = CFrame.new(0, (bodySize.Y - size.Y) / 2 + plate.Outset, 0)
		chest.CFrame = rootCFrame * offset
		weld(root, chest, offset)
		chest.Parent = model
	end
	model.PrimaryPart = root
	return model
end

-- Salinan cetakan, berdiri di `position`.
local function rigged(template: Model, position: Vector3, yaw: number, height: number): Model
	local model = template:Clone()
	local root = model.PrimaryPart :: BasePart
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.CollisionGroup = EnemyFactory.LandGroup
			descendant.Anchored = false
			descendant.CanCollide = descendant == root
			descendant.Massless = descendant ~= root
		end
	end
	model:PivotTo(CFrame.new(position + Vector3.new(0, height + LandSpawn.SpawnLift, 0)) * CFrame.Angles(0, yaw, 0))
	return model
end

-- Musuh yang akan bergerak: sendi dikembalikan ke posisi diam (cetakannya disimpan dalam pose memegang senjata, dipakai
-- patung galeri), karena klip dihitung dari sana. Mengembalikan false bila belum punya animasi.
function EnemyFactory.prepareAnimation(model: Model, enemyId: string): boolean
	if not Config.EnemyAnimations.Sets[enemyId] or not EnemyFactory.template(enemyId) then
		return false
	end
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("Motor6D") then
			local rest = descendant:GetAttribute("Rest")
			if typeof(rest) == "CFrame" then
				descendant.C0 = rest
			end
		end
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	Instance.new("Animator").Parent = humanoid
	model:SetAttribute("SpawnedAt", Workspace:GetServerTimeNow())
	return true
end

-- Musuh darat. `position` = titik tanah; hasil belum diberi Parent.
function EnemyFactory.land(
	enemyId: string,
	definition: EnemiesTypes.LandEnemy,
	position: Vector3,
	yaw: number,
	maxHealth: number,
	layer: number
): Model
	local template = EnemyFactory.template(enemyId)
	local rootHeight = EnemyFactory.rootHeight(enemyId, definition)
	local model = if template
		then rigged(template, position, yaw, rootHeight)
		else greybox(enemyId, definition, position, yaw)
	local root = model.PrimaryPart :: BasePart

	local humanoid = Instance.new("Humanoid")
	humanoid.RigType = Enum.HumanoidRigType.R15
	humanoid.RequiresNeck = false
	humanoid.BreakJointsOnDeath = false
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.NameDisplayDistance = 0
	humanoid.HealthDisplayDistance = 0
	humanoid.MaxHealth = LandSpawn.HumanoidHealth
	humanoid.Health = LandSpawn.HumanoidHealth
	humanoid.WalkSpeed = definition.WalkSpeed
	humanoid.HipHeight = rootHeight - root.Size.Y / 2
	humanoid.Parent = model

	model:SetAttribute("EnemyId", enemyId)
	model:SetAttribute("DisplayName", definition.DisplayName)
	model:SetAttribute("Health", maxHealth)
	model:SetAttribute("MaxHealth", maxHealth)
	model:SetAttribute("Attacking", false)
	model:SetAttribute("Layer", layer)
	CollectionService:AddTag(model, EnemyFactory.LandTag)
	return model
end

local function greyboxShip(shipId: string, definition: EnemiesTypes.ShipEnemy, cframe: CFrame): Model
	local model = Instance.new("Model")
	model.Name = shipId
	local group = "Default"
	local size = ShipSpawn.HullSize

	local hull = part("Hull", size, definition.Color, group)
	hull.Material = Enum.Material.Wood
	hull.Massless = false
	hull.CFrame = cframe
	hull.Parent = model
	model.PrimaryPart = hull

	local function attach(name: string, partSize: Vector3, color: Color3, offset: CFrame)
		local extra = part(name, partSize, color, group)
		extra.Material = Enum.Material.Wood
		extra.CFrame = cframe * offset
		extra.Parent = model
		weld(hull, extra, offset)
	end

	local deckY = size.Y / 2 + 0.2
	attach("Deck", Vector3.new(size.X - 1, 0.4, size.Z - 2), ShipSpawn.DeckColor, CFrame.new(0, deckY, 0))
	attach("Mast", Vector3.new(1, 18, 1), ShipSpawn.MastColor, CFrame.new(0, deckY + 9, -2))
	attach("Sail", Vector3.new(8, 10, 0.3), ShipSpawn.SailColor, CFrame.new(0, deckY + 11, -2.6))
	local halfX = size.X / 2
	for _, side in { -1, 1 } do
		for _, z in { -5, 5 } do
			attach(
				"Cannon",
				Vector3.new(1.4, 1.4, 3),
				ShipSpawn.CannonColor,
				CFrame.new(side * (halfX - 0.4), deckY + 1, z)
			)
		end
	end
	return model
end

-- Kapal musuh; haluan -Z. `cframe` = pose Hull awal. Fisika dipasang pemanggil (ShipPhysics.attach).
function EnemyFactory.ship(
	shipId: string,
	definition: EnemiesTypes.ShipEnemy,
	cframe: CFrame,
	maxHealth: number,
	layer: number
): (Model, BasePart)
	local template = findTemplate("EnemyShips", definition.Model or shipId)
	local model: Model
	if template then
		model = template:Clone()
		model:PivotTo(cframe)
	else
		model = greyboxShip(shipId, definition, cframe)
	end

	model:SetAttribute("EnemyId", shipId)
	model:SetAttribute("DisplayName", definition.DisplayName)
	model:SetAttribute("Health", maxHealth)
	model:SetAttribute("MaxHealth", maxHealth)
	model:SetAttribute("Layer", layer)
	CollectionService:AddTag(model, EnemyFactory.ShipTag)
	return model, model.PrimaryPart :: BasePart
end

return EnemyFactory
