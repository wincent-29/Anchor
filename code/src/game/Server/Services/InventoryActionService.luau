--!strict
-- Satu pintu untuk Remote "InventoryAction". Memvalidasi argumen klien lalu meneruskan ke service terkait.
-- Menambah jenis tool baru = tambah entri di TOOL_ACTIONS.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local ActionServer = require(script.Parent.Parent.ActionServer)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local BlacksmithService = require(script.Parent.BlacksmithService)
local FoodService = require(script.Parent.FoodService)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)
local HotbarService = require(script.Parent.HotbarService)
local MerchantService = require(script.Parent.MerchantService)
local TransferService = require(script.Parent.TransferService)
local CarryService = require(script.Parent.CarryService)
local CrewAiService = require(script.Parent.CrewAiService)
local ToolPickupService = require(script.Parent.ToolPickupService)
local TreasureService = require(script.Parent.TreasureService)

type Handler = ActionServer.Handler

local InventoryActionService = {}

local TOOL_ACTIONS: { [string]: Handler } = {
	Shovel = function(player, tool)
		return TreasureService:Dig(player, tool)
	end,
}

local function isResource(value: any): boolean
	return Guard.isOneOf(value, Config.Resources.Order)
end

local HANDLERS: { [string]: Handler } = {
	Equip = function(player, slot)
		if not Guard.isIntegerInRange(slot, 0, EquippedTool.slotCount(player)) then
			return false, "Invalid"
		end
		return HotbarService:Equip(player, slot)
	end,
	-- value = nomor slot yang ditarik keluar dari Hotbar.
	DropTool = function(player, slot)
		if not Guard.isIntegerInRange(slot, 1, EquippedTool.slotCount(player)) then
			return false, "Invalid"
		end
		return ToolPickupService:Drop(player, slot)
	end,
	-- value = { From: number, To: number } untuk tukar posisi slot Hotbar.
	SwapSlot = function(player, request)
		local count = EquippedTool.slotCount(player)
		if
			type(request) ~= "table"
			or not Guard.isIntegerInRange(request.From, 1, count)
			or not Guard.isIntegerInRange(request.To, 1, count)
		then
			return false, "Invalid"
		end
		return HotbarService:SwapSlots(player, request.From, request.To)
	end,
	UseTool = function(player)
		local tool = HotbarService:GetEquipped(player)
		local action = tool and TOOL_ACTIONS[tool.Kind]
		if not tool or not action then
			return false, "NoTool"
		end
		return action(player, tool)
	end,
	Eat = function(player)
		return FoodService:Eat(player)
	end,
	-- value = Model kru AI.
	FeedCrew = function(player, model)
		if typeof(model) ~= "Instance" or not model:IsA("Model") then
			return false, "Invalid"
		end
		return FoodService:FeedCrew(player, model)
	end,
	-- value = { Target: Instance, Take: boolean, Resource: string? (nil = semua), Amount: number? (nil = sebanyak muat) }.
	Transfer = function(player, request)
		if type(request) ~= "table" or typeof(request.Target) ~= "Instance" or type(request.Take) ~= "boolean" then
			return false, "Invalid"
		end
		if request.Resource ~= nil and not isResource(request.Resource) then
			return false, "Invalid"
		end
		if request.Amount ~= nil and not Guard.isIntegerInRange(request.Amount, 1, 9999) then
			return false, "Invalid"
		end
		return TransferService:Transfer(player, request)
	end,
	PlaceCarried = function(player)
		return CarryService:Place(player)
	end,
	-- value = Model benda bawaan (Treasure / Quest Key Item) dari menu 2 opsi tombol E.
	PickUpCarry = function(player, model)
		if typeof(model) ~= "Instance" or not model:IsA("Model") then
			return false, "Invalid"
		end
		return CarryService:PickUpByModel(player, model)
	end,
	OrderCrewCarry = function(player, model)
		if typeof(model) ~= "Instance" or not model:IsA("Model") then
			return false, "Invalid"
		end
		return CrewAiService:OrderCarry(player, model)
	end,
	-- value = { Merchant: Model, Entry: Configuration? (nil = jual semua) }.
	SellTreasure = function(player, request)
		if type(request) ~= "table" or typeof(request.Merchant) ~= "Instance" then
			return false, "Invalid"
		end
		if request.Entry ~= nil and typeof(request.Entry) ~= "Instance" then
			return false, "Invalid"
		end
		return MerchantService:SellTreasure(player, request)
	end,
	-- value = { Merchant: Model, Good: string, Amount: number }.
	BuyGood = function(player, request)
		if
			type(request) ~= "table"
			or typeof(request.Merchant) ~= "Instance"
			or not Guard.isOneOf(request.Good, Config.Merchant.GoodsOrder)
			or not Guard.isOneOf(request.Amount, Config.Merchant.BuyAmounts)
		then
			return false, "Invalid"
		end
		return MerchantService:BuyGood(player, request)
	end,
	-- value = { Target: Player, Amount: number }.
	GiveGold = function(player, request)
		if type(request) ~= "table" or typeof(request.Target) ~= "Instance" or not request.Target:IsA("Player") then
			return false, "Invalid"
		end
		return GoldService:Give(player, request)
	end,
	-- value = { Blacksmith: Model, Slot: number }.
	UpgradeTool = function(player, request)
		if
			type(request) ~= "table"
			or typeof(request.Blacksmith) ~= "Instance"
			or not Guard.isIntegerInRange(request.Slot, 1, EquippedTool.slotCount(player))
		then
			return false, "Invalid"
		end
		return BlacksmithService:Upgrade(player, request)
	end,
}

function InventoryActionService:Start()
	ActionServer.bind("InventoryAction", HANDLERS, function(player)
		if not GameSessionService:IsMember(player) then
			return "Invalid"
		end
		return if CharacterCheck.isSeated(player) then "Busy" else nil
	end)
end

return InventoryActionService
