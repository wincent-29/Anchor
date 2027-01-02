--!strict
-- CarryService: benda yang diangkat dengan dua tangan, dibawa, lalu diletakkan (Treasure, Beacon Gem, lentera).
-- Selama membawa: jalan melambat dan tidak bisa menyerang, sprint, atau skill (semuanya membaca Attribute pemain "Carrying").
-- Jatuh saat tumbang, duduk, mati, atau keluar game.
--   local item = CarryService:Add({ Model, Prompt, Key, Speed, HoldOffset, Distance, ... })
--     Model lewat PropFactory.makeCarriable, PrimaryPart = titik alasnya; Prompt = tombol mengangkat milik pemanggil
--   CarryService:PickUp(player, item)  ;  :Place(player) (tombol Place)  ;  :Drop(player) (paksa)
--   CarryService:MoveTo(item, cframe) : lepaskan dari pembawanya & letakkan di darat  ;  :Remove(item) : hapus modelnya
--   CarryService:Separate(item) : geser ke tempat kosong terdekat bila menimpa benda bawaan lain
-- Benda bawaan tidak bisa saling menumpuk: Place ditolak ("Occupied"), Drop mencari tempat kosong terdekat (GameShared/CarrySpot).
-- Kontrak: Player Attribute "Carrying" (Key benda, atau nil).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Interaction = require(script.Parent.Parent.Interaction)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CarrySpot = require(ReplicatedStorage.GameShared.CarrySpot)
local Placement = require(ReplicatedStorage.GameShared.Placement)
local WalkSpeed = require(script.Parent.Parent.World.WalkSpeed)
local ContainerService = require(script.Parent.ContainerService)
local HotbarService = require(script.Parent.HotbarService)
local ShipService = require(script.Parent.ShipService)

local CarryConfig = Config.Treasure.Carry
local ATTRIBUTE = "Carrying"

export type Options = {
	Model: Model,
	Prompt: ProximityPrompt,
	Key: string,
	Speed: number, -- pengali kecepatan jalan
	HoldOffset: CFrame, -- relatif badan pemain
	Distance: number, -- MaxActivationDistance prompt-nya
	-- Tempat yang boleh dipakai meletakkan. Kosong = di mana saja, termasuk dek kapal.
	CanRest: ((hit: RaycastResult) -> boolean)?,
	-- Letak bila dijatuhkan paksa di tempat yang tidak boleh (mis. laut). Kosong = letak aman terakhir.
	Home: CFrame?,
	Taken: ((player: Player) -> ())?,
	-- `hull` = lambung kapal tempatnya dilas; `returned` = kembali ke Home / letak aman terakhir.
	Rested: ((hull: BasePart?, returned: boolean) -> ())?,
}
export type Dropoff = {
	Point: Vector3,
	Radius: number,
	Deliver: (player: Player) -> boolean,
}
export type Item = {
	Options: Options,
	Model: Model,
	Weld: Weld?,
	Holder: Player?,
	NpcHolder: BasePart?,
	OwnerPlayer: Player?,
	Dropoffs: { Dropoff },
	OnShip: boolean,
	SafeCFrame: CFrame, -- letak terakhir yang aman; relatif Hull bila OnShip
}
type Carry = { Item: Item, Humanoid: Humanoid, Connections: { RBXScriptConnection } }

local CarryService = {}

local carries: { [Player]: Carry } = {}
local items: { [Item]: true } = {}

local function hullOf(ship: Model?): BasePart?
	return if ship then ship.PrimaryPart else nil
end

local function detach(item: Item)
	if item.Weld then
		item.Weld:Destroy()
		item.Weld = nil
	end
end

-- Letakkan benda. `hull` = dilas ke kapal; nil = di-anchor di darat.
local function settle(item: Item, cframe: CFrame, hull: BasePart?, returned: boolean)
	detach(item)
	local root = item.Model.PrimaryPart :: BasePart
	root.Anchored = true
	item.Model:PivotTo(cframe)
	item.OnShip = hull ~= nil
	item.SafeCFrame = if hull then hull.CFrame:ToObjectSpace(cframe) else cframe
	if hull then
		item.Weld = Placement.weld(item.Model, hull, item.SafeCFrame)
	end
	item.Options.Prompt.Enabled = true
	local rested = item.Options.Rested
	if rested then
		rested(hull, returned)
	end
end

-- Kapal sesi yang diinjak `hit`; nil = darat.
local function hullUnder(hit: RaycastResult): BasePart?
	local ship = ShipService:GetSessionShip()
	return if ship and hit.Instance:IsDescendantOf(ship) then hullOf(ship) else nil
end

local function freeSpot(item: Item, cframe: CFrame): CarrySpot.Spot?
	return CarrySpot.free(item.Model, cframe, { ContainerService:GetPropsFolder() }, item.Options.CanRest)
end

local function settleSafe(item: Item)
	local home = item.Options.Home
	if home then
		settle(item, home, nil, true)
		return
	end
	local hull = if item.OnShip then hullOf(ShipService:GetSessionShip()) else nil
	local cframe = if hull then hull.CFrame * item.SafeCFrame else item.SafeCFrame
	-- Tempat asalnya mungkin sudah diisi benda lain. Penuh semua: tetap di sana, lebih baik menumpuk daripada hilang.
	local spot = if CarrySpot.blocked(item.Model, cframe) then freeSpot(item, cframe) else nil
	if spot then
		settle(item, spot.CFrame, hullUnder(spot.Hit), true)
	else
		settle(item, cframe, hull, true)
	end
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
	WalkSpeed.setFactor(carry.Humanoid, "Carry", nil)
	player:SetAttribute(ATTRIBUTE, nil)
	carry.Item.Holder = nil
	carry.Item.Model:SetAttribute(CarrySpot.Holder, nil)
	return carry.Item
end

-- `force` = pembawa tumbang / keluar: digeser ke tempat kosong terdekat, dan bila tidak ada pijakan (mis. di laut)
-- benda kembali ke letak amannya.
local function release(player: Player, force: boolean): (boolean, string?)
	local carry = carries[player]
	if not carry then
		return false, "Invalid"
	end
	local item = carry.Item
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local spot = if root and root:IsA("BasePart")
		then CarrySpot.find(root.CFrame, { ContainerService:GetPropsFolder() }, item.Options.CanRest)
		else nil
	if spot and CarrySpot.blocked(item.Model, spot.CFrame) then
		if not force then
			return false, "Occupied"
		end
		spot = freeSpot(item, spot.CFrame)
	end
	if not spot and not force then
		return false, "NoGround"
	end
	stopCarry(player)
	if spot then
		settle(item, spot.CFrame, hullUnder(spot.Hit), false)
	else
		settleSafe(item)
	end
	return true, nil
end

-- Syarat tempat milik benda tertentu (barang quest) hanya diketahui server: kirim hasilnya untuk bayangan di klien.
local function publishRest()
	for player, carry in carries do
		local canRest = carry.Item.Options.CanRest
		local root = if canRest then CharacterCheck.aliveRoot(player) else nil
		if canRest and root then
			for index, point in CarrySpot.points(root.CFrame) do
				local hit = Placement.below(point, CarryConfig.PlaceDrop, { ContainerService:GetPropsFolder() })
				carry.Item.Model:SetAttribute(CarrySpot.NoRest[index], hit ~= nil and not canRest(hit))
			end
		end
	end
end

-- ===== API Publik (server) =====

function CarryService:Add(options: Options): Item
	local item: Item = {
		Options = options,
		Model = options.Model,
		Weld = nil,
		Holder = nil,
		NpcHolder = nil,
		OwnerPlayer = nil,
		Dropoffs = {},
		OnShip = false,
		SafeCFrame = options.Model:GetPivot(),
	}
	items[item] = true
	CarrySpot.register(options.Model)
	-- Prompt CarryPrompt / QuestCarryPrompt membuka menu 2 opsi di klien (Carry sendiri / Order Crew AI),
	-- lalu klien mengirim aksi PickUpCarry atau OrderCrewCarry ke InventoryActionService.
	return item
end

function CarryService:FindByModel(model: Model): Item?
	for item in items do
		if item.Model == model then
			return item
		end
	end
	return nil
end

function CarryService:AddDropoff(item: Item, point: Vector3, radius: number, deliver: (player: Player) -> boolean)
	table.insert(item.Dropoffs, { Point = point, Radius = radius, Deliver = deliver })
end

function CarryService:PickUpByModel(player: Player, model: Model): (boolean, string?)
	local item = CarryService:FindByModel(model)
	if not item then
		return false, "Unavailable"
	end
	if carries[player] then
		return false, "HandsFull"
	end
	if not CarryService:PickUp(player, item) then
		return false, "Unavailable"
	end
	return true, nil
end

function CarryService:IsCarrying(player: Player): boolean
	return carries[player] ~= nil
end

function CarryService:PickUp(player: Player, item: Item): boolean
	local options = item.Options
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or carries[player] or item.Holder or item.NpcHolder or not options.Prompt.Enabled then
		return false
	end
	if not Interaction.canUse(player, item.Model:GetPivot().Position, options.Distance) then
		return false
	end

	HotbarService:Unequip(player)
	options.Prompt.Enabled = false
	detach(item)
	item.Model:PivotTo(root.CFrame * options.HoldOffset)
	item.Weld = Placement.weld(item.Model, root, options.HoldOffset)
	item.Holder = player
	item.Model:SetAttribute(CarrySpot.Holder, player.UserId)

	WalkSpeed.setFactor(humanoid, "Carry", options.Speed)
	player:SetAttribute(ATTRIBUTE, options.Key)
	carries[player] = {
		Item = item,
		Humanoid = humanoid,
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
	if options.Taken then
		options.Taken(player)
	end
	return true
end

function CarryService:Place(player: Player): (boolean, string?)
	return release(player, false)
end

-- Jatuhkan yang dibawa (pemain tumbang). Di laut benda kembali ke letak amannya.
function CarryService:Drop(player: Player)
	release(player, true)
end

-- NPC (Crew AI) mengangkat benda bawaan atas perintah `ownerPlayer`.
function CarryService:PickUpNpc(npcRoot: BasePart, item: Item, ownerPlayer: Player): boolean
	local options = item.Options
	if not items[item] or item.Holder or item.NpcHolder or not options.Prompt.Enabled then
		return false
	end
	options.Prompt.Enabled = false
	detach(item)
	item.Model:PivotTo(npcRoot.CFrame * options.HoldOffset)
	item.Weld = Placement.weld(item.Model, npcRoot, options.HoldOffset)
	item.NpcHolder = npcRoot
	item.OwnerPlayer = ownerPlayer
	item.Model:SetAttribute(CarrySpot.Holder, -1)
	if options.Taken then
		options.Taken(ownerPlayer)
	end
	return true
end

-- NPC meletakkan benda di dek kapal pada tempat kosong terdekat.
function CarryService:PlaceNpcOnShip(item: Item, hull: BasePart, deckPoint: Vector3): boolean
	if not items[item] or not item.NpcHolder then
		return false
	end
	item.NpcHolder = nil
	item.OwnerPlayer = nil
	item.Model:SetAttribute(CarrySpot.Holder, nil)
	local base = CFrame.new(deckPoint) * hull.CFrame.Rotation
	local spot = if CarrySpot.blocked(item.Model, base) then freeSpot(item, base) else nil
	if spot then
		settle(item, spot.CFrame, hullUnder(spot.Hit) or hull, false)
	else
		settle(item, base, hull, false)
	end
	return true
end

-- NPC menjatuhkan benda (tumbang / batal).
function CarryService:DropNpc(item: Item)
	if not items[item] or not item.NpcHolder then
		return
	end
	local npcRoot = item.NpcHolder
	item.NpcHolder = nil
	item.OwnerPlayer = nil
	item.Model:SetAttribute(CarrySpot.Holder, nil)
	local spot = if npcRoot.Parent
		then CarrySpot.find(npcRoot.CFrame, { ContainerService:GetPropsFolder() }, item.Options.CanRest)
		else nil
	if spot and CarrySpot.blocked(item.Model, spot.CFrame) then
		spot = freeSpot(item, spot.CFrame)
	end
	if spot then
		settle(item, spot.CFrame, hullUnder(spot.Hit), false)
	else
		settleSafe(item)
	end
end

-- Pindahkan benda ke `cframe` di darat, juga saat sedang dibawa.
function CarryService:MoveTo(item: Item, cframe: CFrame)
	if item.Holder then
		stopCarry(item.Holder)
	elseif item.NpcHolder then
		item.NpcHolder = nil
		item.OwnerPlayer = nil
		item.Model:SetAttribute(CarrySpot.Holder, nil)
	end
	settle(item, cframe, nil, true)
end

function CarryService:Separate(item: Item)
	local cframe = item.Model:GetPivot()
	local spot = if CarrySpot.blocked(item.Model, cframe) then freeSpot(item, cframe) else nil
	if spot then
		settle(item, spot.CFrame, hullUnder(spot.Hit), true)
	end
end

function CarryService:Remove(item: Item)
	if item.Holder then
		stopCarry(item.Holder)
	elseif item.NpcHolder then
		item.NpcHolder = nil
		item.OwnerPlayer = nil
		item.Model:SetAttribute(CarrySpot.Holder, nil)
	end
	items[item] = nil
	detach(item)
	item.Model:Destroy()
end

-- Kapal sesi diganti: muatan di dek lama pindah ke tempat kosong di sekitar titik muncul dek yang baru.
local function moveCargo()
	local hull = hullOf(ShipService:GetSessionShip())
	local deck = ShipService:GetDeckSpot()
	if not hull or not deck then
		return
	end
	for item in items do
		if item.OnShip and not item.Holder then
			local spot = freeSpot(item, CFrame.new(deck) * hull.CFrame.Rotation)
			if spot then
				settle(item, spot.CFrame, hullUnder(spot.Hit), true)
			else
				settle(item, CFrame.new(deck) * hull.CFrame.Rotation, hull, true)
			end
		end
	end
end

-- ===== Siklus hidup =====

function CarryService:Init()
	local function watch(player: Player)
		-- Karakter dihapus tanpa mati (respawn paksa): bendanya jangan ikut terhapus.
		player.CharacterRemoving:Connect(function()
			release(player, true)
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	ShipService.Replaced:Connect(moveCargo)
	RunService.Heartbeat:Connect(publishRest)
	Players.PlayerRemoving:Connect(function(player)
		release(player, true)
	end)
end

return CarryService
