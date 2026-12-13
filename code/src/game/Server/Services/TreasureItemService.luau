--!strict
-- TreasureItemService: Treasure fisik (peti) yang diangkat, dibawa, lalu diletakkan. Nilai Gold-nya tetap.
-- * Tidak punya kolisi, jadi banyak peti boleh bertumpuk di satu titik.
-- * Diletakkan di dek = dilas ke kapal; di darat = di-anchor. Keduanya bisa diangkat lagi.
-- * Peti di kapal ATAU sedang dipegang pemain = milik kru (masuk daftar harta untuk panel Merchant).
--   Diletakkan di darat = keluar dari daftar. Kapal tenggelam = peti di dek hilang.
-- Kontrak:
--   Workspace.World.Props > Model "Treasure" (Tag "Treasure", Attribute "TreasureId", "Gold") > "Root"
--     > ProximityPrompt "CarryPrompt".
--   Player Attribute "CarryingTreasure" (TreasureId atau nil).
--   ReplicatedStorage.CrewTreasures > Configuration per peti milik kru (Attribute "TreasureId", "Gold",
--     "HolderId" = UserId pembawa; nil = peti ada di dek kapal).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local HotbarService = require(script.Parent.HotbarService)
local ShipService = require(script.Parent.ShipService)

local TreasureConfig = Config.Treasure
local CarryConfig = TreasureConfig.Carry

local DISTANCE_TOLERANCE = 6 -- toleransi latensi di atas jarak prompt (studs)
local PROBE_HEIGHT = 3 -- awal raycast di atas pusat karakter (studs)

type Item = {
	Model: Model,
	TreasureId: string,
	Prompt: ProximityPrompt,
	Weld: Weld?,
	Entry: Configuration?, -- ada selama peti milik kru (di kapal atau dipegang)
	Holder: Player?,
	OnShip: boolean,
	SafeCFrame: CFrame, -- letak terakhir yang aman; relatif Hull bila OnShip
}
type Carry = { Item: Item, Humanoid: Humanoid, WalkSpeed: number, Connections: { RBXScriptConnection } }

local TreasureItemService = {}

local items: { Item } = {}
local carries: { [Player]: Carry } = {}
local crewList: Folder

local function hullOf(ship: Model?): BasePart?
	return if ship then ship.PrimaryPart else nil
end

local function detach(item: Item)
	if item.Weld then
		item.Weld:Destroy()
		item.Weld = nil
	end
end

-- Catat peti sebagai milik kru. `holder` = pembawanya; nil = di dek kapal.
local function claim(item: Item, holder: Player?)
	item.Holder = holder
	local entry = item.Entry
	if not entry then
		entry = Instance.new("Configuration")
		entry.Name = item.TreasureId
		entry:SetAttribute("TreasureId", item.TreasureId)
		entry:SetAttribute("Gold", TreasureConfig.Treasures[item.TreasureId].Gold)
		item.Entry = entry
	end
	entry:SetAttribute("HolderId", if holder then holder.UserId else nil)
	entry.Parent = crewList
end

local function disclaim(item: Item)
	item.Holder = nil
	if item.Entry then
		item.Entry:Destroy()
		item.Entry = nil
	end
end

-- Las peti ke `part` pada letak `offset` (relatif `part`). Sengaja `Weld`, bukan `WeldConstraint`: yang terakhir
-- mengunci letak fisika sebelum PivotTo di frame yang sama, sehingga peti tertinggal di letak lamanya.
local function weldTo(item: Item, part: BasePart, offset: CFrame)
	local root = item.Model.PrimaryPart :: BasePart
	local weld = Instance.new("Weld")
	weld.Part0 = part
	weld.Part1 = root
	weld.C0 = offset
	weld.C1 = root.CFrame:ToObjectSpace(item.Model:GetPivot())
	weld.Parent = root
	root.Anchored = false
	item.Weld = weld
end

-- Letakkan peti. `hull` = dilas ke kapal (tetap milik kru); nil = di-anchor di darat (bukan milik kru lagi).
local function settle(item: Item, cframe: CFrame, hull: BasePart?)
	detach(item)
	local root = item.Model.PrimaryPart :: BasePart
	root.Anchored = true
	item.Model:PivotTo(cframe)
	item.OnShip = hull ~= nil
	item.SafeCFrame = if hull then hull.CFrame:ToObjectSpace(cframe) else cframe
	item.Prompt.Enabled = true
	if not hull then
		disclaim(item)
		return
	end
	weldTo(item, hull, item.SafeCFrame)
	claim(item, nil)
end

-- Permukaan tempat meletakkan peti: di depan pemain, atau tepat di bawahnya bila depan kosong (tepi dek).
local function findSurface(root: BasePart): RaycastResult?
	local params = RaycastParams.new()
	params.IgnoreWater = true
	params.RespectCanCollide = true
	local excluded: { Instance } = { ContainerService:GetPropsFolder() }
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(excluded, player.Character)
		end
	end
	params.FilterDescendantsInstances = excluded
	local down = Vector3.new(0, -(PROBE_HEIGHT + CarryConfig.PlaceDrop), 0)
	local above = root.Position + Vector3.new(0, PROBE_HEIGHT, 0)
	return Workspace:Raycast(above + root.CFrame.LookVector * CarryConfig.PlaceForward, down, params)
		or Workspace:Raycast(above, down, params)
end

local function stopCarry(player: Player): Item?
	local carry = carries[player]
	if not carry then
		return nil
	end
	carries[player] = nil
	for _, connection in carry.Connections do
		connection:Disconnect()
	end
	carry.Humanoid.WalkSpeed = carry.WalkSpeed
	player:SetAttribute("CarryingTreasure", nil)
	return carry.Item
end

-- `force` = pembawa mati/keluar: bila tidak ada pijakan (mis. di laut) peti kembali ke letak aman terakhir.
local function release(player: Player, force: boolean): boolean
	local carry = carries[player]
	if not carry then
		return false
	end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local ship = ShipService:GetSessionShip()
	local hit = if root and root:IsA("BasePart") then findSurface(root) else nil
	if not hit and not force then
		return false
	end

	local item = carry.Item
	stopCarry(player)
	if hit and root and root:IsA("BasePart") then
		local hull = if ship and hit.Instance:IsDescendantOf(ship) then hullOf(ship) else nil
		local up = if hull then hull.CFrame.UpVector else Vector3.yAxis
		local look = root.CFrame.LookVector
		local facing = -(look - up * look:Dot(up)).Unit -- bagian depan peti menghadap pemain
		settle(item, CFrame.lookAlong(hit.Position, facing, up), hull)
		if hull then
			Net.event("GameNotify"):FireAllClients({ Type = "TreasureSecured", TreasureId = item.TreasureId })
		end
		return true
	end
	local hull = if item.OnShip then hullOf(ship) else nil
	settle(item, if hull then hull.CFrame * item.SafeCFrame else item.SafeCFrame, hull)
	return true
end

local function pickUp(player: Player, item: Item)
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or carries[player] or not item.Prompt.Enabled or humanoid.Sit then
		return
	end
	local reach = CarryConfig.ActivationDistance + DISTANCE_TOLERANCE
	if
		not GameSessionService:IsMember(player)
		or not CharacterCheck.isNear(player, item.Model:GetPivot().Position, reach)
	then
		return
	end

	HotbarService:Unequip(player)
	item.Prompt.Enabled = false
	detach(item)
	item.Model:PivotTo(root.CFrame * CarryConfig.HoldOffset)
	weldTo(item, root, CarryConfig.HoldOffset)
	claim(item, player)

	local walkSpeed = humanoid.WalkSpeed
	humanoid.WalkSpeed = walkSpeed * CarryConfig.SpeedMultiplier
	player:SetAttribute("CarryingTreasure", item.TreasureId)
	carries[player] = {
		Item = item,
		Humanoid = humanoid,
		WalkSpeed = walkSpeed,
		Connections = {
			humanoid.Died:Connect(function()
				release(player, true)
			end),
			-- Duduk di kemudi butuh dua tangan.
			humanoid.Seated:Connect(function(active)
				if active then
					release(player, true)
				end
			end),
		},
	}
end

-- ===== API Publik (server) =====

function TreasureItemService:Spawn(treasureId: string, cframe: CFrame): Item
	local info = TreasureConfig.Treasures[treasureId]
	local model = PropFactory.build("TreasureChest", cframe)
	model.Name = "Treasure"
	PropFactory.makeCarriable(model)
	model:SetAttribute("TreasureId", treasureId)
	model:SetAttribute("Gold", info.Gold)

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "CarryPrompt"
	prompt.ActionText = "Pick Up"
	prompt.ObjectText = `{info.DisplayName} ({info.Gold} Gold)`
	prompt.HoldDuration = CarryConfig.HoldDuration
	prompt.MaxActivationDistance = CarryConfig.ActivationDistance
	prompt.RequiresLineOfSight = false
	prompt.Parent = model.PrimaryPart

	local item: Item = {
		Model = model,
		TreasureId = treasureId,
		Prompt = prompt,
		Weld = nil,
		Entry = nil,
		Holder = nil,
		OnShip = false,
		SafeCFrame = cframe,
	}
	table.insert(items, item)
	prompt.Triggered:Connect(function(player)
		pickUp(player, item)
	end)
	CollectionService:AddTag(model, "Treasure")
	model.Parent = ContainerService:GetPropsFolder()
	return item
end

-- Daftar peti milik kru (di kapal atau sedang dipegang).
function TreasureItemService:GetSecured(): { Instance }
	return crewList:GetChildren()
end

-- Pembawa peti ini; nil = di dek kapal (atau entri tidak berlaku).
function TreasureItemService:GetHolder(entry: Instance): Player?
	for _, item in items do
		if item.Entry == entry then
			return item.Holder
		end
	end
	return nil
end

-- Ambil satu peti milik kru untuk dijual: petinya hilang, nilainya dikembalikan (nil = entri tidak berlaku lagi).
function TreasureItemService:Consume(entry: Instance): number?
	for index, item in items do
		if item.Entry == entry then
			if item.Holder then
				stopCarry(item.Holder)
			end
			table.remove(items, index)
			detach(item)
			disclaim(item)
			item.Model:Destroy()
			return TreasureConfig.Treasures[item.TreasureId].Gold
		end
	end
	return nil
end

-- Alat uji (DevService): munculkan peti langsung di tangan pemain.
function TreasureItemService:GiveTo(player: Player, treasureId: string): boolean
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or humanoid.Sit or carries[player] then
		return false
	end
	pickUp(player, TreasureItemService:Spawn(treasureId, root.CFrame))
	return true
end

function TreasureItemService:Place(player: Player): (boolean, string?)
	if not carries[player] then
		return false, "Invalid"
	end
	if not release(player, false) then
		return false, "NoGround"
	end
	return true, nil
end

-- Jatuhkan peti yang dibawa (pemain tumbang). Di laut peti kembali ke letak aman terakhir.
function TreasureItemService:Drop(player: Player)
	release(player, true)
end

-- ===== Siklus hidup =====

local function onShipSunk()
	for index = #items, 1, -1 do
		local item = items[index]
		if item.OnShip and not item.Holder then
			detach(item)
			disclaim(item)
			item.Model:Destroy()
			table.remove(items, index)
		end
	end
end

function TreasureItemService:Init()
	crewList = Instance.new("Folder")
	crewList.Name = "CrewTreasures"
	crewList.Parent = ReplicatedStorage

	local function watch(player: Player)
		-- Karakter dihapus tanpa mati (respawn paksa): peti jangan ikut terhapus.
		player.CharacterRemoving:Connect(function()
			release(player, true)
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		release(player, true)
	end)
end

function TreasureItemService:Start()
	local ship = ShipService:GetSessionShip()
	while not ship do
		task.wait(0.5)
		ship = ShipService:GetSessionShip()
	end
	local control = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder):WaitForChild(ship.Name)
	control:GetAttributeChangedSignal("RespawnCount"):Connect(onShipSunk)
end

return TreasureItemService
