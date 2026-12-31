--!strict
-- TreasureItemService: Treasure fisik (peti) yang diangkat, dibawa, lalu diletakkan (CarryService). Nilai Gold-nya tetap.
-- * Tidak punya kolisi, tetapi tidak bisa ditaruh menimpa peti lain (GameShared/CarrySpot).
-- * Diletakkan di dek = dilas ke kapal; di darat = di-anchor. Keduanya bisa diangkat lagi.
-- * Peti di kapal ATAU sedang dipegang pemain = milik kru (masuk daftar harta untuk panel Merchant).
--   Diletakkan di darat = keluar dari daftar. Kapal tenggelam = peti di dek hilang.
-- Kontrak:
--   Workspace.World.Props > Model "Treasure" (Tag "Treasure", Attribute "TreasureId", "Gold") > "Root"
--     > ProximityPrompt "CarryPrompt".
--   ReplicatedStorage.CrewTreasures > Configuration per peti milik kru (Attribute "TreasureId", "Gold",
--     "HolderId" = UserId pembawa; nil = peti ada di dek kapal).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local CarryService = require(script.Parent.CarryService)
local ContainerService = require(script.Parent.ContainerService)
local ShipService = require(script.Parent.ShipService)

local TreasureConfig = Config.Treasure
local CarryConfig = TreasureConfig.Carry

type Item = {
	Carry: CarryService.Item,
	TreasureId: string,
	Entry: Configuration?, -- ada selama peti milik kru (di kapal atau dipegang)
}

local TreasureItemService = {}

local items: { Item } = {}
local crewList: Folder

-- Catat peti sebagai milik kru. `holder` = pembawanya; nil = di dek kapal.
local function claim(item: Item, holder: Player?)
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
	if item.Entry then
		item.Entry:Destroy()
		item.Entry = nil
	end
end

-- ===== API Publik (server) =====

-- `inHand` = langsung diangkat setelah ini.
function TreasureItemService:Spawn(treasureId: string, cframe: CFrame, inHand: boolean?): Item
	local info = TreasureConfig.Treasures[treasureId]
	local model = PropFactory.build("TreasureChest", cframe)
	model.Name = "Treasure"
	PropFactory.makeCarriable(model)
	model:SetAttribute("TreasureId", treasureId)
	model:SetAttribute("Gold", info.Gold)

	local prompt = Prompts.create(model.PrimaryPart, {
		Name = "CarryPrompt",
		ActionText = "Pick Up",
		ObjectText = `{info.DisplayName} ({info.Gold} Gold)`,
		HoldDuration = CarryConfig.HoldDuration,
		MaxActivationDistance = CarryConfig.ActivationDistance,
	})

	local item: Item
	item = {
		Carry = CarryService:Add({
			Model = model,
			Prompt = prompt,
			Key = treasureId,
			Speed = CarryConfig.SpeedMultiplier,
			HoldOffset = CarryConfig.HoldOffset,
			Distance = CarryConfig.ActivationDistance,
			Taken = function(player)
				claim(item, player)
			end,
			Rested = function(hull, returned)
				if not hull then
					disclaim(item) -- di darat bukan milik kru lagi
					return
				end
				claim(item, nil)
				if not returned then
					Net.event("GameNotify"):FireAllClients({ Type = "TreasureSecured", TreasureId = treasureId })
				end
			end,
		}),
		TreasureId = treasureId,
		Entry = nil,
	}
	table.insert(items, item)
	CollectionService:AddTag(model, "Treasure")
	model.Parent = ContainerService:GetPropsFolder()
	if not inHand then
		CarryService:Separate(item.Carry) -- peti lain mungkin sudah ditaruh di titik munculnya
	end
	return item
end

-- Hapus peti yang belum jadi milik kru (quest pulau diulang).
function TreasureItemService:Discard(item: Item)
	local index = table.find(items, item)
	if index and not item.Entry then
		table.remove(items, index)
		CarryService:Remove(item.Carry)
	end
end

-- Daftar peti milik kru (di kapal atau sedang dipegang).
function TreasureItemService:GetSecured(): { Instance }
	return crewList:GetChildren()
end

-- Pembawa peti ini; nil = di dek kapal (atau entri tidak berlaku).
function TreasureItemService:GetHolder(entry: Instance): Player?
	for _, item in items do
		if item.Entry == entry then
			return item.Carry.Holder
		end
	end
	return nil
end

-- Ambil satu peti milik kru untuk dijual: petinya hilang, nilainya dikembalikan (nil = entri tidak berlaku lagi).
function TreasureItemService:Consume(entry: Instance): number?
	for index, item in items do
		if item.Entry == entry then
			table.remove(items, index)
			CarryService:Remove(item.Carry)
			disclaim(item)
			return TreasureConfig.Treasures[item.TreasureId].Gold
		end
	end
	return nil
end

-- Alat uji (DevService): munculkan peti langsung di tangan pemain.
function TreasureItemService:GiveTo(player: Player, treasureId: string): boolean
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or humanoid.Sit or CarryService:IsCarrying(player) then
		return false
	end
	return CarryService:PickUp(player, TreasureItemService:Spawn(treasureId, root.CFrame, true).Carry)
end

-- ===== Siklus hidup =====

local function onShipSunk()
	for index = #items, 1, -1 do
		local item = items[index]
		if item.Carry.OnShip and not item.Carry.Holder then
			disclaim(item)
			CarryService:Remove(item.Carry)
			table.remove(items, index)
		end
	end
end

function TreasureItemService:Init()
	ShipService.Sunk:Connect(onShipSunk)
	crewList = Instance.new("Folder")
	crewList.Name = "CrewTreasures"
	crewList.Parent = ReplicatedStorage
end

return TreasureItemService
