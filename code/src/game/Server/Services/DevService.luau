--!strict
-- DevService: pelaksana panel developer (DevPanelController). Hanya untuk pemain yang lolos DevAccess.
-- Menambah alat baru = tambah 1 entri di HANDLERS + 1 tombol di DevPanelController. Angka: DevConfig.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local FlySimulation = require(ReplicatedStorage.GameShared.FlySimulation)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local NoCooldown = require(ReplicatedStorage.GameShared.NoCooldown)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local ActionServer = require(script.Parent.Parent.ActionServer)
local DevAccess = require(script.Parent.Parent.DevAccess)
local BilgeTestShip = require(script.Parent.Parent.World.BilgeTestShip)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local IslandDress = require(script.Parent.Parent.World.IslandDress)
local IslandLayout = require(script.Parent.Parent.World.IslandLayout)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local SeaFinder = require(script.Parent.Parent.World.SeaFinder)
local SeatExit = require(script.Parent.Parent.World.SeatExit)
local SpotEditor = require(script.Parent.Parent.World.SpotEditor)
local WalkSpeed = require(script.Parent.Parent.World.WalkSpeed)
local AggressiveWaveService = require(script.Parent.AggressiveWaveService)
local BeaconService = require(script.Parent.BeaconService)
local CombatService = require(script.Parent.CombatService)
local ContainerService = require(script.Parent.ContainerService)
local CrewAiService = require(script.Parent.CrewAiService)
local EnemyGalleryService = require(script.Parent.EnemyGalleryService)
local EnemyShipGalleryService = require(script.Parent.EnemyShipGalleryService)
local EnemyService = require(script.Parent.EnemyService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local FleetService = require(script.Parent.FleetService)
local FortBuildService = require(script.Parent.FortBuildService)
local FortGateService = require(script.Parent.FortGateService)
local FortGuardService = require(script.Parent.FortGuardService)
local FortressService = require(script.Parent.FortressService)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)
local HotbarService = require(script.Parent.HotbarService)
local HullService = require(script.Parent.HullService)
local InventoryService = require(script.Parent.InventoryService)
local IslandContentService = require(script.Parent.IslandContentService)
local IslandQuestService = require(script.Parent.IslandQuestService)
local LifeService = require(script.Parent.LifeService)
local MerchantService = require(script.Parent.MerchantService)
local ShipOrderService = require(script.Parent.ShipOrderService)
local ShipService = require(script.Parent.ShipService)
local ShowcaseService = require(script.Parent.ShowcaseService)
local StorageService = require(script.Parent.StorageService)
local ToolPickupService = require(script.Parent.ToolPickupService)
local TreasureItemService = require(script.Parent.TreasureItemService)
local TreasureService = require(script.Parent.TreasureService)
local WorldService = require(script.Parent.WorldService)

local DevConfig = Config.Dev
local ResourcesConfig = Config.Resources

local FLY_PRIORITY = 1500 -- di atas kontrol karakter, di bawah kemudi kapal
local FLY_KEYS = { Up = Enum.KeyCode.Space, Down = Enum.KeyCode.LeftControl }
local MERCHANT_OFFSET = CFrame.new(0, 0, -6) -- berdiri di samping merchant, bukan di atasnya
local ENEMY_OFFSET = CFrame.new(0, 0, -20) -- musuh uji muncul di depan pemain
local RAY_HEIGHT = 200 -- awal raycast pencari pijakan (studs)

local DevService = {}

local walkSpeeds: { [Player]: number } = {}
local godMode: { [Player]: boolean } = {}
local islandIndex: { [Player]: number } = {}
local merchantIndex: { [Player]: number } = {}
local markIndex = 0

-- ===== Persiapan pemain =====

local function buildFlyInput(player: Player)
	local context = Instance.new("InputContext")
	context.Name = FlySimulation.Name
	context.Priority = FLY_PRIORITY
	context.Sink = true -- Space tidak ikut melompat
	context.Enabled = false
	for name, keyCode in FLY_KEYS do
		local action = Instance.new("InputAction")
		action.Name = name
		action.Type = Enum.InputActionType.Bool
		local binding = Instance.new("InputBinding")
		binding.KeyCode = keyCode
		binding.Parent = action
		action.Parent = context
	end
	context.Parent = player
end

local function onCharacter(player: Player, character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	local humanoid = character:WaitForChild("Humanoid", 10)
	local attachment = root and root:WaitForChild("RootAttachment", 10)
	if not root or not humanoid or not humanoid:IsA("Humanoid") or not attachment then
		return
	end
	local force = Instance.new("LinearVelocity")
	force.Name = FlySimulation.Name
	force.Attachment0 = attachment :: Attachment
	force.RelativeTo = Enum.ActuatorRelativeTo.World
	force.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	force.MaxForce = DevConfig.FlyMaxForce
	force.Enabled = false
	force.Parent = root

	if walkSpeeds[player] then
		WalkSpeed.setBase(humanoid, walkSpeeds[player])
	end
	humanoid.HealthChanged:Connect(function(health)
		if godMode[player] and not CharacterCheck.isDown(player) and health > 0 and health < humanoid.MaxHealth then
			humanoid.Health = humanoid.MaxHealth
		end
	end)
end

local function setGodMode(player: Player, on: boolean)
	godMode[player] = on
	player:SetAttribute("DevGodMode", on)
end

local function onPlayer(player: Player)
	local allowed = DevAccess.isAllowed(player)
	player:SetAttribute("DevAccess", allowed)
	if not allowed then
		return
	end
	setGodMode(player, DevConfig.OnByDefault.GodMode)
	player:SetAttribute(NoCooldown.Attribute, DevConfig.OnByDefault.NoCooldown)
	player:SetAttribute(FreeResources.Attribute, DevConfig.OnByDefault.FreeResources)
	FlySimulation.initialize()
	buildFlyInput(player)
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	if player.Character then
		task.spawn(onCharacter, player, player.Character)
	end
end

-- ===== Pindah posisi =====

-- Lepas dari kursi dulu: memindahkan karakter yang duduk akan menyeret kapal.
local function standUp(player: Player): BasePart?
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid then
		return nil
	end
	local seat = humanoid.SeatPart
	if seat then
		SeatExit.eject(seat)
		humanoid.Sit = false
		task.wait()
	end
	return root
end

-- Berdiri di pijakan teratas di sekitar `position`.
local function teleport(player: Player, position: Vector3): (boolean, string?)
	local root = standUp(player)
	if not root then
		return false, "NoCharacter"
	end
	local params = RaycastParams.new()
	params.IgnoreWater = true
	params.RespectCanCollide = true
	params.FilterDescendantsInstances = { player.Character :: Instance }
	local hit = Workspace:Raycast(position + Vector3.new(0, RAY_HEIGHT, 0), Vector3.new(0, -RAY_HEIGHT * 2, 0), params)
	local ground = if hit then hit.Position else position
	local target = ground + Vector3.new(0, DevConfig.TeleportHeight, 0)
	pcall(player.RequestStreamAroundAsync, player, target)
	if not root.Parent then
		return false, "NoCharacter"
	end
	root.AssemblyLinearVelocity = Vector3.zero;
	(player.Character :: Model):PivotTo(CFrame.new(target) * root.CFrame.Rotation)
	return true, nil
end

local function boardShip(player: Player): (boolean, string?)
	local ship = ShipService:GetSessionShip()
	if not ship or not standUp(player) then
		return false, "NoShip"
	end
	pcall(player.RequestStreamAroundAsync, player, ship:GetPivot().Position)
	ShipService:PlaceOnDeck(player)
	return true, nil
end

local function moveShipNear(position: Vector3, facing: Vector3?): (boolean, string?)
	local ship = ShipService:GetSessionShip()
	if not ship then
		return false, "NoShip"
	end
	local spot = SeaFinder.find(position, ship:GetExtentsSize(), facing)
	if not spot then
		return false, "NoSea"
	end
	return ShipService:MoveShip(spot), "NoShip"
end

-- Pulau urut dari layer terdalam; Final Island selalu terakhir.
local function sortedIslands(): { Model }
	local islands = WorldService:GetIslands()
	local function rank(island: Model): number
		local layer = island:GetAttribute("Layer") :: number
		return if island:GetAttribute("IslandType") == "Final" then math.huge else layer
	end
	table.sort(islands, function(a, b)
		if rank(a) ~= rank(b) then
			return rank(a) < rank(b)
		end
		return a.Name < b.Name
	end)
	return islands
end

local function centerOf(land: Model): Vector3
	return (land.PrimaryPart :: BasePart).Position
end

-- Pulau yang sedang dipijak pemain; `fortress` = Fortress ikut dihitung.
local function islandUnder(position: Vector3, fortress: boolean?): Model?
	local lands = WorldService:GetIslands()
	if fortress then
		table.insert(lands, WorldService:GetFortress())
	end
	for _, island in lands do
		local ground = island.PrimaryPart :: BasePart
		local point = ground.CFrame:PointToObjectSpace(position)
		if math.abs(point.X) <= ground.Size.X / 2 and math.abs(point.Z) <= ground.Size.Z / 2 then
			return island
		end
	end
	return nil
end

-- Contoh pulau di bawah laut: XZ-nya bisa sama dengan pulau di peta, jadi diperiksa lewat ketinggian dulu.
local function landUnder(position: Vector3): Model?
	for _, model in ShowcaseService:GetIslands() do
		local ground = model.PrimaryPart :: BasePart
		if (ground.Position - position).Magnitude < ground.Size.Magnitude then
			return model
		end
	end
	local gallery = EnemyGalleryService:GetLand()
	if gallery then
		local ground = gallery.PrimaryPart :: BasePart
		if (ground.Position - position).Magnitude < ground.Size.Magnitude then
			return gallery
		end
	end
	return islandUnder(position, true)
end

local function islandOnMap(prefabId: string): Model?
	for _, island in WorldService:GetIslands() do
		if island:GetAttribute("PrefabId") == prefabId then
			return island
		end
	end
	return nil
end

-- Sasaran Finish Step & Restart Quest: pulau ber-quest yang dipijak, atau yang terakhir dipilih di panel.
local function questIsland(player: Player): Model?
	local root = CharacterCheck.aliveRoot(player)
	local land = root and landUnder(root.Position)
	if land and IslandQuestService:HasQuest(land:GetAttribute("PrefabId") :: string) then
		return land
	end
	local chosen = player:GetAttribute("DevQuestIsland")
	return if chosen then islandOnMap(chosen :: string) else nil
end

local TELEPORTS: { [string]: (player: Player) -> (boolean, string?) } = {
	Fortress = function(player)
		return teleport(player, centerOf(WorldService:GetFortress()))
	end,
	Ship = boardShip,
	NextIsland = function(player)
		local islands = sortedIslands()
		if #islands == 0 then
			return false, "NoIsland"
		end
		local index = (islandIndex[player] or 0) % #islands + 1
		islandIndex[player] = index
		return teleport(player, centerOf(islands[index]))
	end,
	-- Bergiliran; yang pertama selalu merchant Fortress.
	NextMerchant = function(player)
		local models = MerchantService:GetModels()
		local index = (merchantIndex[player] or 0) % #models + 1
		merchantIndex[player] = index
		return teleport(player, (models[index]:GetPivot() * MERCHANT_OFFSET).Position)
	end,
	NearestMark = function(player)
		local root = CharacterCheck.aliveRoot(player)
		local mark = root and TreasureService:GetNearestMark(root.Position)
		if not mark then
			return false, "NoMark"
		end
		return teleport(player, mark.Position)
	end,
}

-- ===== Item =====

local function endpointOf(player: Player, target: string): Stacks.Endpoint
	return if target == "Ship" then StorageService:GetEndpoint() else InventoryService:GetEndpoint(player)
end

local function isTarget(value: any): boolean
	return value == "Bag" or value == "Ship"
end

-- ===== Daftar perintah =====

local HANDLERS: { [string]: ActionServer.Handler } = {
	-- value = kecepatan; 0 = berhenti terbang.
	Fly = function(player, speed)
		local limits = DevConfig.FlySpeed
		if speed ~= 0 and not Guard.isNumberInRange(speed, limits.Min, limits.Max) then
			return false, "Invalid"
		end
		player:SetAttribute(FlySimulation.SpeedAttribute, speed)
		local context = player:FindFirstChild(FlySimulation.Name)
		if context and context:IsA("InputContext") then
			context.Enabled = speed > 0
		end
		return true, nil
	end,
	WalkSpeed = function(player, speed)
		local limits = DevConfig.WalkSpeed
		local _, humanoid = CharacterCheck.aliveRoot(player)
		if not humanoid or not Guard.isNumberInRange(speed, limits.Min, limits.Max) then
			return false, "Invalid"
		end
		walkSpeeds[player] = speed
		WalkSpeed.setBase(humanoid, speed)
		return true, nil
	end,
	NoCooldown = function(player, enabled)
		player:SetAttribute(NoCooldown.Attribute, enabled == true)
		return true, nil
	end,
	FreeResources = function(player, enabled)
		player:SetAttribute(FreeResources.Attribute, enabled == true)
		return true, nil
	end,
	GodMode = function(player, enabled)
		setGodMode(player, enabled == true)
		return true, nil
	end,
	Heal = function(player)
		local _, humanoid = CharacterCheck.aliveRoot(player)
		if not humanoid then
			return false, "NoCharacter"
		end
		humanoid.Health = humanoid.MaxHealth
		return true, nil
	end,

	-- Tumbang, bangkit, dan respawn tanpa menunggu timer.
	Down = function(player)
		return LifeService:Down(player), "NoCharacter"
	end,
	Revive = function(player)
		return LifeService:Revive(player), "NotDown"
	end,
	Respawn = function(player)
		player:LoadCharacterAsync()
		return true, nil
	end,

	-- value = { Layer: number, Final: boolean, Travel: boolean }.
	Progress = function(player, request)
		local layerCount = Workspace:GetAttribute("MapLayerCount") :: number?
		if type(request) ~= "table" or not layerCount or not Guard.isIntegerInRange(request.Layer, 1, layerCount) then
			return false, "Invalid"
		end
		local final = request.Final == true
		local layer = if final then layerCount else request.Layer
		BeaconService:SetProgress(layer, final)
		if not request.Travel then
			return true, nil
		end
		if layer == 1 then
			if not ShipService:MoveShip(ShipService:GetDockCFrame()) then
				return false, "NoShip"
			end
			return boardShip(player)
		end
		for _, island in sortedIslands() do
			local isFinal = island:GetAttribute("IslandType") == "Final"
			if isFinal == final and island:GetAttribute("Layer") == layer then
				local moved, err = moveShipNear(centerOf(island))
				if not moved then
					return false, err
				end
				return boardShip(player)
			end
		end
		return false, "NoIsland"
	end,
	Teleport = function(player, place)
		local action = if type(place) == "string" then TELEPORTS[place] else nil
		if not action then
			return false, "Invalid"
		end
		return action(player)
	end,

	-- value = { Target: "Bag" | "Ship", Resource: string, Amount: number }.
	GiveItem = function(player, request)
		local limits = DevConfig.ItemAmount
		if
			type(request) ~= "table"
			or not isTarget(request.Target)
			or not Guard.isOneOf(request.Resource, ResourcesConfig.Order)
			or not Guard.isIntegerInRange(request.Amount, limits.Min, limits.Max)
		then
			return false, "Invalid"
		end
		local endpoint = endpointOf(player, request.Target)
		local amount = math.min(request.Amount, endpoint.room(request.Resource))
		if amount <= 0 then
			return false, "Full"
		end
		endpoint.change(request.Resource, amount)
		return true, nil
	end,
	ClearItems = function(player, target)
		if not isTarget(target) then
			return false, "Invalid"
		end
		local endpoint = endpointOf(player, target)
		for _, resource in ResourcesConfig.Order do
			endpoint.change(resource, -endpoint.get(resource))
		end
		return true, nil
	end,
	GiveTreasure = function(player, treasureId)
		if type(treasureId) ~= "string" or not Config.Treasure.Treasures[treasureId] then
			return false, "Invalid"
		end
		return TreasureItemService:GiveTo(player, treasureId), "HandsFull"
	end,

	GiveGold = function(player, amount)
		local limits = DevConfig.GoldAmount
		if not Guard.isIntegerInRange(amount, limits.Min, limits.Max) then
			return false, "Invalid"
		end
		GoldService:Add(player, amount)
		return true, nil
	end,

	CallShip = function(player)
		local root = CharacterCheck.aliveRoot(player)
		if not root then
			return false, "NoCharacter"
		end
		return moveShipNear(root.Position)
	end,
	DockShip = function()
		return ShipService:MoveShip(ShipService:GetDockCFrame()), "NoShip"
	end,
	-- Ganti kapal kru (shipId = kunci ShipsConfig.Stats); pemain langsung dipindah ke deknya di dermaga.
	ChangeShip = function(player, shipId)
		if type(shipId) ~= "string" or not Config.Ships.Stats[shipId] then
			return false, "Invalid"
		end
		if not ShipService:ChangeShip(shipId) then
			return false, "SameShip"
		end
		return boardShip(player)
	end,
	-- Komponen kapal: satu set lengkap (Config.ShipParts).
	ShipSet = function(_, setId)
		local set = type(setId) == "string" and Config.ShipParts.Sets[setId]
		if not set then
			return false, "Invalid"
		end
		if not ShipService:GetSessionShip() then
			return false, "NoShip"
		end
		ShipService:SetParts(set.Parts)
		return true, nil
	end,
	-- Kapal greybox berbilge di dekat kapal kru; pemain langsung dipindah ke deknya.
	BilgeTestShip = function(player)
		local ship = ShipService:GetSessionShip()
		if not ship then
			return false, "NoShip"
		end
		local model = BilgeTestShip.build()
		local beside = ship:GetPivot() * CFrame.new(0, 0, -DevConfig.TestShipDistance)
		local spot = SeaFinder.find(beside.Position, model:GetExtentsSize())
		if not spot then
			model:Destroy()
			return false, "NoSea"
		end
		return teleport(player, ShipService:LaunchTestShip(model, BilgeTestShip.ShipId, spot))
	end,
	ShipHealth = function(_, ratio)
		if not Guard.isNumberInRange(ratio, 0, 1) then
			return false, "Invalid"
		end
		ShipService:SetHealthRatio(ratio)
		return true, nil
	end,

	-- Tool langsung masuk Hotbar dan dipegang. Unlimited Slots: tool yang sudah dimiliki cukup dipegang, dan
	-- cooldown skill dikosongkan karena slot tambahan berbagi cooldown.
	GiveTool = function(player, toolId)
		if type(toolId) ~= "string" or not Config.Tools.Tools[toolId] then
			return false, "Invalid"
		end
		local unlimited = player:GetAttribute(EquippedTool.UnlimitedAttribute) == true
		if not unlimited or not HotbarService:FindSlot(player, toolId) then
			local ok, err = ToolPickupService:Give(player, toolId)
			if not ok then
				return false, err
			end
		end
		local slot = HotbarService:FindSlot(player, toolId)
		if slot and player:GetAttribute("EquippedSlot") ~= slot then
			HotbarService:Equip(player, slot)
		end
		local root = CharacterCheck.aliveRoot(player)
		if unlimited and root then
			MoveSimulation.refill(root, EquippedTool.cooldownSlot(player))
			root:SetAttribute("SkillReadyAt", 0) -- Slash Dash (DashSkillSimulation)
		end
		return true, nil
	end,
	UnlimitedSlots = function(player, on)
		if type(on) ~= "boolean" then
			return false, "Invalid"
		end
		HotbarService:SetUnlimited(player, on)
		return true, nil
	end,
	ResetTools = function(player)
		HotbarService:Reset(player)
		return true, nil
	end,

	Showcase = function(player, prefabId)
		if type(prefabId) ~= "string" then
			return false, "Invalid"
		end
		local arrival = ShowcaseService:Open(prefabId)
		if not arrival then
			return false, "Invalid"
		end
		return teleport(player, arrival)
	end,
	EnemyGallery = function(player)
		return teleport(player, EnemyGalleryService:Open())
	end,
	EnemyShipGallery = function(player)
		return teleport(player, EnemyShipGalleryService:Open())
	end,
	ShipGallerySlot = function(_, request)
		return EnemyShipGalleryService:SetCompareSlot(request)
	end,
	ShipGallerySwap = function()
		return EnemyShipGalleryService:SwapCompareSlots()
	end,
	SpawnEnemy = function(player, enemyId)
		local root = CharacterCheck.aliveRoot(player)
		local island = root and landUnder(root.Position)
		if not root or not island then
			return false, "NotOnIsland"
		end
		if type(enemyId) ~= "string" or not Config.Enemies.Land[enemyId] then
			return false, "Invalid"
		end
		local ground = island.PrimaryPart :: BasePart
		local point = (root.CFrame * ENEMY_OFFSET).Position
		if not landUnder(point) then
			point = ground.Position -- di depan pemain sudah laut
		end
		EnemyService:Spawn(enemyId, CFrame.new(point), island)
		return true, nil
	end,
	-- value = kunci EnemiesConfig.Ships.
	SpawnEnemyShip = function(_, shipId)
		if type(shipId) ~= "string" or not Config.Enemies.Ships[shipId] then
			return false, "Invalid"
		end
		local ship = ShipService:GetSessionShip()
		if not ship then
			return false, "NoShip"
		end
		return EnemyShipService:SpawnNear(ship:GetPivot().Position, shipId), "NoSea"
	end,
	-- Kapal sekutu. value = kunci ShipOrders.Fleet.Captains; nil = kapten berikutnya.
	AddAlly = function(_, captainId)
		if captainId ~= nil and type(captainId) ~= "string" then
			return false, "Invalid"
		end
		return FleetService:Add(captainId)
	end,
	ClearAllies = function()
		FleetService:Clear()
		return true, nil
	end,
	AllyHealth = function(_, ratio)
		if not Guard.isFiniteNumber(ratio) then
			return false, "Invalid"
		end
		FleetService:SetHealthRatio(math.clamp(ratio, 0.01, 1))
		return FleetService:Count() > 0, "NoAlly"
	end,
	SinkAlly = function()
		return FleetService:SinkOne(), "NoAlly"
	end,
	-- Tanda kru di pulau berikutnya dalam layer yang terbuka.
	MarkNextIsland = function()
		local islands: { Model } = {}
		for _, island in sortedIslands() do
			if (island:GetAttribute("Layer") :: number) <= WorldProgress.unlockedLayer() then
				table.insert(islands, island)
			end
		end
		if #islands == 0 then
			return false, "NoIsland"
		end
		markIndex = markIndex % #islands + 1
		return ShipOrderService:SetMark(centerOf(islands[markIndex]))
	end,
	-- Siap tempur dalam satu tombol: stok, 2 kru AI, 2 kapal sekutu, dan beberapa kapal musuh di dekat kapal.
	FleetBattle = function(player)
		local ship = ShipService:GetSessionShip()
		if not ship then
			return false, "NoShip"
		end
		local storage = StorageService:GetEndpoint()
		for _, resource in { "Wood", "Cannonball" } do
			storage.change(resource, math.min(DevConfig.FleetBattle.Supplies, storage.room(resource)))
		end
		for index = CrewAiService:CountAboard() + 1, DevConfig.FleetBattle.Crew do
			CrewAiService:Spawn(Config.AICrew.RoleOrder[index], player)
		end
		for _ = FleetService:Count() + 1, Config.ShipOrders.Fleet.MaxShips do
			FleetService:Add(nil)
		end
		local found = false
		for _, shipId in DevConfig.FleetBattle.Enemies do
			found = EnemyShipService:SpawnNear(ship:GetPivot().Position, shipId) or found
		end
		return found, "NoSea"
	end,
	KillEnemies = function()
		for _, model in CombatService:GetModels("Enemy") do
			CombatService:Damage(model, math.huge, { Position = model:GetPivot().Position })
		end
		return true, nil
	end,
	SpawnCrewAi = function(player, roleId)
		if type(roleId) ~= "string" then
			return false, "Invalid"
		end
		return CrewAiService:Spawn(roleId, player, true)
	end,
	ClearCrewAi = function()
		CrewAiService:Clear()
		return true, nil
	end,
	DownCrewAi = function()
		CrewAiService:DamageAll(math.huge)
		return true, nil
	end,
	ForceWave = function()
		return AggressiveWaveService:Force(), "WaveRunning"
	end,
	SkipWaveSafe = function()
		return AggressiveWaveService:SkipSafe(), "WaveNotSafe"
	end,
	ResetWave = function()
		AggressiveWaveService:Reset()
		return true, nil
	end,
	FortressHealth = function(_, ratio)
		if not Guard.isNumberInRange(ratio, 0, 1) then
			return false, "Invalid"
		end
		FortressService:SetHealthRatio(ratio)
		return true, nil
	end,
	-- Kembali ke awal sesi: Beacon padam, hiasan terbengkalai, tembok retak, gerbang hancur.
	FortAbandoned = function()
		BeaconService:SetProgress(1, false)
		FortressService:ResetToStart()
		FortGateService:ResetToStart()
		return true, nil
	end,
	-- value = true: semua bangunan Fortress level tertinggi; false: kosong lagi.
	FortSites = function(_, max)
		FortBuildService:SetAll(max == true)
		return true, nil
	end,
	-- value = true / false: buka / tutup semua gerbang; nil: perbaiki semua.
	FortGates = function(_, open)
		FortGateService:SetAll(if type(open) == "boolean" then open else nil)
		return true, nil
	end,
	-- value = true: tambah guard uji; false: hapus guard uji (guard dari quest tetap).
	TestGuards = function(_, add)
		return FortGuardService:SetTest(add == true), "GuardsFull"
	end,
	DownGuards = function()
		FortGuardService:DamageAll(math.huge)
		return true, nil
	end,
	-- Beberapa musuh darat mendarat di salah satu sisi pantai, acak.
	BeachRaid = function()
		local raid = Config.Enemies.Siege.BeachRaid
		local fortress = WorldService:GetFortress()
		local side = CFrame.Angles(0, math.random(0, 3) * math.pi / 2, 0)
		for index = 1, raid.Count do
			local offset = (index - (raid.Count + 1) / 2) * raid.Spread + raid.Distance / 4
			EnemyService:Spawn(
				raid.EnemyId,
				WorldService:GetFortressTop() * side * CFrame.new(offset, 0, -raid.Distance),
				fortress
			)
		end
		return true, nil
	end,
	-- Satu Raider Sloop menyerang Fortress dari arah acak, tanpa wave.
	RaidFortress = function()
		local center = centerOf(WorldService:GetFortress()) * Vector3.new(1, 0, 1)
		local start = math.random() * 2 * math.pi
		for index = 0, 7 do
			local angle = start + index * math.pi / 4
			local point = center + Vector3.new(math.cos(angle), 0, math.sin(angle)) * DevConfig.FortRaiderDistance
			if EnemyShipService:IsOpenSea(point) then
				local id = Config.AggressiveWave.ShipId
				local raider = EnemyShipService:SpawnRaider(id, point, center, Config.Enemies.Ships[id].Health)
				raider.TargetFortress = true
				return true, nil
			end
		end
		return false, "NoSea"
	end,
	-- value = true: state & skor otak kelompok tampil di atas kepala NPC.
	SquadStates = function(_, shown)
		Workspace:SetAttribute("DevSquadStates", shown == true)
		return true, nil
	end,
	-- value = true: musuh diam (tidak mengejar & menyerang).
	FreezeEnemies = function(_, frozen)
		Workspace:SetAttribute("DevEnemiesFrozen", frozen == true)
		return true, nil
	end,
	-- value = jumlah damage ke satu bagian hull acak; 0 = tutup semua lubang.
	HullDamage = function(_, amount)
		if not Guard.isNumberInRange(amount, 0, DevConfig.HullDamageMax) then
			return false, "Invalid"
		end
		if amount == 0 then
			HullService:RepairAll()
		else
			HullService:DamageRandom(amount)
		end
		return true, nil
	end,

	RevealMaps = function(player)
		TreasureService:RevealAll(player)
		return true, nil
	end,
	-- value = { Action: "Add" | "Remove" | "Print", Kind: string? }. Berlaku untuk pulau yang dipijak.
	SpawnPoint = function(player, request)
		local root = CharacterCheck.aliveRoot(player)
		local island = root and islandUnder(root.Position)
		if not root or not island then
			return false, "NotOnIsland"
		end
		if type(request) ~= "table" then
			return false, "Invalid"
		end
		if request.Action == "Print" then
			SpotEditor.print(island)
			return true, nil
		end
		if not Guard.isOneOf(request.Kind, IslandSpots.Kinds) then
			return false, "Invalid"
		elseif request.Action == "Add" then
			return SpotEditor.add(island, request.Kind, root.Position)
		elseif request.Action == "Remove" then
			return SpotEditor.removeNearest(island, request.Kind, root.Position)
		end
		return false, "Invalid"
	end,
	ShowSpawnPoints = function(player, shown)
		SpotEditor.show(if shown == true then WorldService:GetIslands() else {})
		player:SetAttribute("DevSpawnPoints", shown == true)
		return true, nil
	end,
	-- value = ukuran kru pura-pura; 0 = ukuran asli. Isi pulau & kapal Roaming langsung dibagi ulang.
	CrewSize = function(_, size)
		local limits = DevConfig.CrewSize
		if size ~= 0 and not Guard.isIntegerInRange(size, limits.Min, limits.Max) then
			return false, "Invalid"
		end
		GameSessionService:SetCrewSizeOverride(if size == 0 then nil else size)
		IslandContentService:Populate()
		EnemyShipService:Repopulate()
		return true, nil
	end,
	-- Pulau dua wujud (Havenbrook) di bawah pemain: rusak <-> dibangun lagi.
	ToggleRebuilt = function(player)
		local root = CharacterCheck.aliveRoot(player)
		local island = root and landUnder(root.Position)
		if not island or not Config.IslandPlans.Dress[island:GetAttribute("PrefabId") :: string] then
			return false, "NotOnIsland"
		end
		island:SetAttribute("Restored", not IslandDress.isRebuilt(island))
		return true, nil
	end,
	-- Quest pulau di bawah pemain, atau yang dipilih di panel: selesaikan langkah sekarang / ulang dari awal.
	QuestSkip = function(player)
		local island = questIsland(player)
		if not island then
			return false, "NoQuestIsland"
		end
		return IslandQuestService:Skip(island, player), "NoQuest"
	end,
	QuestRestart = function(player)
		local island = questIsland(player)
		if not island then
			return false, "NoQuestIsland"
		end
		IslandQuestService:Reset(island)
		return true, nil
	end,
	-- Main dari awal: pulau itu dipastikan ada di peta & layernya terbuka, quest-nya diulang, dan pemain berdiri di kapal
	-- di laut lepas menghadap pulaunya. value = PrefabId.
	QuestIsland = function(player, prefabId)
		if type(prefabId) ~= "string" or not IslandQuestService:HasQuest(prefabId) then
			return false, "Invalid"
		end
		local island = islandOnMap(prefabId)
		if not island then
			island = WorldService:SwapIsland(prefabId)
			if not island then
				return false, "NotOnMap"
			end
			IslandContentService:Refill(island)
		end
		local layer = island:GetAttribute("Layer") :: number
		if layer > WorldProgress.unlockedLayer() then
			BeaconService:SetProgress(layer, false)
		end
		IslandQuestService:Reset(island)
		player:SetAttribute("DevQuestIsland", prefabId)

		local ground = island.PrimaryPart :: BasePart
		local arrival = (IslandLayout.arrivalOffset(prefabId) or Vector3.zAxis) * Vector3.new(1, 0, 1)
		local distance = math.max(ground.Size.X, ground.Size.Z) / 2 + DevConfig.QuestSailDistance
		local start = (ground.CFrame * CFrame.new(arrival.Unit * distance)).Position
		local ok, err = moveShipNear(start, ground.Position)
		if not ok then
			return false, err
		end
		return boardShip(player)
	end,
	RerollIslands = function()
		IslandContentService:Populate()
		return true, nil
	end,
	RestockMerchants = function()
		MerchantService:RestockAll()
		return true, nil
	end,
	RefillContainers = function()
		ContainerService:RefillAll()
		return true, nil
	end,
}

function DevService:Start()
	Players.PlayerAdded:Connect(onPlayer)
	Players.PlayerRemoving:Connect(function(player)
		walkSpeeds[player], godMode[player], islandIndex[player] = nil, nil, nil
		merchantIndex[player] = nil
	end)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end

	ActionServer.bind("DevAction", HANDLERS, function(player)
		return if DevAccess.isAllowed(player) then nil else "NoAccess"
	end)
end

return DevService
