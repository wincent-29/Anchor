--!strict
-- MerchantService: merchant di Fortress & beberapa pulau besar (jual Treasure, beli barang, stok berkala).
-- Semua jenis merchant memakai kode yang sama; perbedaannya hanya data di MerchantConfig.
-- Kontrak: Workspace.World.Props > Model "Merchant" (Tag "Merchant")
--   Attribute "MerchantId" (kunci MerchantConfig.Merchants), "Stock_<Good>", "RestockAt" (waktu server),
--   "ShipNear" (hanya merchant yang membeli Treasure).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local MerchantTypes = require(ReplicatedStorage.Shared.Config.MerchantConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local TradeMath = require(ReplicatedStorage.GameShared.TradeMath)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local FortRestore = require(script.Parent.Parent.World.FortRestore)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)
local InventoryService = require(script.Parent.InventoryService)
local ShipService = require(script.Parent.ShipService)
local TreasureItemService = require(script.Parent.TreasureItemService)
local WorldService = require(script.Parent.WorldService)

local MerchantConfig = Config.Merchant

local MERCHANT_TAG = "Merchant"

type Good = MerchantTypes.Good
type Merchant = { Model: Model, Id: string, Stock: { [string]: number }, Island: Model? }
-- Cara memberikan satu jenis barang. Menambah Kind baru (mis. Tool, Garrison) = tambah 1 entri di GRANTERS.
type Granter = {
	room: (player: Player, good: Good) -> number, -- jumlah yang masih bisa diterima pemain
	give: (player: Player, good: Good, amount: number) -> (),
	fullError: string,
}

local GRANTERS: { [string]: Granter } = {
	Resource = {
		room = function(player, good)
			return InventoryService:GetEndpoint(player).room(good.Item)
		end,
		give = function(player, good, amount)
			InventoryService:GetEndpoint(player).change(good.Item, amount)
		end,
		fullError = "BagFull",
	},
}

local MerchantService = {}

local random = Random.new()
local merchants: { Merchant } = {}
local populated = false
local restockAt = 0

-- ===== Stok =====

local function restock(merchant: Merchant)
	for goodId, amount in MerchantConfig.Merchants[merchant.Id].Stock do
		merchant.Stock[goodId] = amount
		merchant.Model:SetAttribute(`Stock_{goodId}`, amount)
	end
	merchant.Model:SetAttribute("RestockAt", restockAt)
end

-- Isi ulang semua merchant dan mulai hitungan baru. Dipakai juga oleh DevService.
function MerchantService:RestockAll()
	restockAt = Workspace:GetServerTimeNow() + Config.Balancing.MerchantResetInterval
	for _, merchant in merchants do
		restock(merchant)
	end
end

-- ===== Penempatan =====

local function spawnMerchant(id: string, cframe: CFrame, island: Model?): Model
	local model = PropFactory.build("Merchant", cframe)
	model.Name = "Merchant"
	model:SetAttribute("MerchantId", id)
	local merchant: Merchant = { Model = model, Id = id, Stock = {}, Island = island }
	restock(merchant)
	table.insert(merchants, merchant)
	CollectionService:AddTag(model, MERCHANT_TAG)
	model.Parent = ContainerService:GetPropsFolder()
	return model
end

-- Merchant Fortress baru datang setelah Beacon Fortress menyala.
local function spawnAtFortress()
	local top = WorldService:GetFortressTop()
	local model = spawnMerchant(MerchantConfig.Fortress.Merchant, top * CFrame.new(MerchantConfig.Fortress.Offset))
	FortRestore.observe(WorldService:GetFortress(), function(restored)
		model.Parent = if restored then ContainerService:GetPropsFolder() else nil
	end)
end

local function populateIslands()
	if populated then
		return
	end
	populated = true
	local rules = MerchantConfig.Islands
	local candidates: { Model } = {}
	for _, island in WorldService:GetIslands() do
		local chance = rules.Chance[island:GetAttribute("IslandType") :: string] or 0
		if chance > 0 and #IslandSpots.list(island, "Merchant") > 0 then
			table.insert(candidates, island)
		end
	end
	random:Shuffle(candidates)

	local chosen: { Model } = {}
	local skipped: { Model } = {}
	for _, island in candidates do
		local chance = rules.Chance[island:GetAttribute("IslandType") :: string]
		if #chosen < rules.MaxPerMap and random:NextNumber() <= chance then
			table.insert(chosen, island)
		else
			table.insert(skipped, island)
		end
	end
	for _, island in skipped do
		if #chosen >= rules.MinPerMap then
			break
		end
		table.insert(chosen, island)
	end
	for _, island in chosen do
		spawnMerchant(rules.Merchant, IslandSpots.shuffled(island, "Merchant")[1], island)
	end
	print(`[Merchant] {#chosen} merchant pulau dari {#candidates} pulau yang memenuhi syarat`)
end

-- ===== Transaksi =====

local function isShipNear(merchant: Merchant): boolean
	local ship = ShipService:GetSessionShip()
	local hull = ship and ship.PrimaryPart
	return hull ~= nil
		and (hull.Position - merchant.Model:GetPivot().Position).Magnitude <= MerchantConfig.ShipSellDistance
end

local function isPlayerNear(player: Player, merchant: Merchant): boolean
	local reach = MerchantConfig.CloseDistance + MerchantConfig.DistanceTolerance
	return CharacterCheck.isNear(player, merchant.Model:GetPivot().Position, reach)
end

local function resolve(player: Player, model: Instance): (Merchant?, string?)
	for _, merchant in merchants do
		if merchant.Model == model then
			if isPlayerNear(player, merchant) then
				return merchant, nil
			end
			return nil, "TooFar"
		end
	end
	return nil, "Invalid"
end

-- request = { Merchant: Model, Entry: Configuration? (isi ReplicatedStorage.CrewTreasures; nil = jual semua) }.
function MerchantService:SellTreasure(player: Player, request: any): (boolean, string?)
	local merchant, problem = resolve(player, request.Merchant)
	if not merchant then
		return false, problem
	end
	if not MerchantConfig.Merchants[merchant.Id].BuysTreasure then
		return false, "Invalid"
	end
	local receivers = GameSessionService:GetMembers()
	local shipNear = isShipNear(merchant)
	local share, count = 0, 0
	local problemFound: string? = nil
	for _, entry in if request.Entry then { request.Entry } else TreasureItemService:GetSecured() do
		-- Peti yang dipegang ikut pembawanya; peti di dek ikut letak kapal.
		local holder = TreasureItemService:GetHolder(entry)
		if holder and not isPlayerNear(holder, merchant) then
			problemFound = problemFound or "HolderAway"
			continue
		elseif not holder and not shipNear then
			problemFound = "ShipAway"
			continue
		end
		local gold = TreasureItemService:Consume(entry)
		if gold then
			share += TradeMath.share(gold, #receivers)
			count += 1
		end
	end
	if count == 0 then
		return false, problemFound or "NoTreasure"
	end
	for _, receiver in receivers do
		GoldService:Add(receiver, share)
	end
	Net.event("GameNotify")
		:FireAllClients({ Type = "TreasureSold", Seller = player.DisplayName, Count = count, Share = share })
	return true, nil
end

-- request = { Merchant: Model, Good: string, Amount: number }. Jumlah dipotong sesuai stok, ruang, dan Gold.
function MerchantService:BuyGood(player: Player, request: any): (boolean, string?)
	local merchant, problem = resolve(player, request.Merchant)
	if not merchant then
		return false, problem
	end
	local goodId = request.Good
	local stock = merchant.Stock[goodId]
	if not stock then
		return false, "Invalid"
	end
	local good = MerchantConfig.Goods[goodId]
	local granter = GRANTERS[good.Kind]
	local price = TradeMath.price(merchant.Id, goodId)
	local room = granter.room(player, good)
	local affordable = if price > 0 then math.floor(GoldService:Get(player) / price) else math.huge
	if stock <= 0 then
		return false, "SoldOut"
	elseif room <= 0 then
		return false, granter.fullError
	elseif affordable <= 0 then
		return false, "NotEnoughGold"
	end

	local amount = math.min(request.Amount, stock, room, affordable)
	if not GoldService:Spend(player, amount * price) then
		return false, "NotEnoughGold"
	end
	merchant.Stock[goodId] = stock - amount
	merchant.Model:SetAttribute(`Stock_{goodId}`, stock - amount)
	granter.give(player, good, amount)
	Net.event("GameNotify")
		:FireClient(player, { Type = "GoodBought", Good = goodId, Amount = amount, Cost = amount * price })
	return true, nil
end

-- Semua Model merchant; Fortress selalu pertama.
function MerchantService:GetModels(): { Model }
	local models: { Model } = {}
	for _, merchant in merchants do
		table.insert(models, merchant.Model)
	end
	return models
end

-- ===== Siklus hidup =====

local function step()
	if Workspace:GetServerTimeNow() >= restockAt then
		MerchantService:RestockAll()
	end
	for _, merchant in merchants do
		if MerchantConfig.Merchants[merchant.Id].BuysTreasure then
			merchant.Model:SetAttribute("ShipNear", isShipNear(merchant))
		end
	end
end

-- Pulaunya diganti lewat panel DEV: merchant-nya ikut hilang.
local function dropStranded()
	for index = #merchants, 1, -1 do
		local island = merchants[index].Island
		if island and not island.Parent then
			merchants[index].Model:Destroy()
			table.remove(merchants, index)
		end
	end
end

function MerchantService:Init()
	WorldService.IslandsChanged:Connect(dropStranded)
	WorldService.MapReady:Connect(populateIslands)
end

function MerchantService:Start()
	spawnAtFortress()
	MerchantService:RestockAll()
	if WorldService:GetMapData() then
		populateIslands()
	end
	while true do
		Safe.call("Merchant", step)
		task.wait(MerchantConfig.ShipCheckInterval)
	end
end

return MerchantService
