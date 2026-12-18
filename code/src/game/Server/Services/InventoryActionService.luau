--!strict
-- Satu pintu untuk Remote "InventoryAction". Memvalidasi argumen klien lalu meneruskan ke service terkait.
-- Menambah jenis tool baru = tambah entri di TOOL_ACTIONS.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local FoodService = require(script.Parent.FoodService)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)
local HotbarService = require(script.Parent.HotbarService)
local MerchantService = require(script.Parent.MerchantService)
local TransferService = require(script.Parent.TransferService)
local TreasureItemService = require(script.Parent.TreasureItemService)
local TreasureService = require(script.Parent.TreasureService)

local RATE_BURST = 12
local RATE_PER_SECOND = 8

type Handler = (player: Player, value: any) -> (boolean, string?)

local InventoryActionService = {}

local limiter = RateLimiter.new(RATE_BURST, RATE_PER_SECOND)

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
		if not Guard.isIntegerInRange(slot, 0, Config.Tools.HotbarSlots) then
			return false, "Invalid"
		end
		return HotbarService:Equip(player, slot)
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
	-- value = { Target: Instance, Take: boolean, Resource: string? (nil = semua) }.
	Transfer = function(player, request)
		if type(request) ~= "table" or typeof(request.Target) ~= "Instance" or type(request.Take) ~= "boolean" then
			return false, "Invalid"
		end
		if request.Resource ~= nil and not isResource(request.Resource) then
			return false, "Invalid"
		end
		return TransferService:Transfer(player, request)
	end,
	PlaceTreasure = function(player)
		return TreasureItemService:Place(player)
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
}

function InventoryActionService:Start()
	Net.func("InventoryAction").OnServerInvoke = function(player: Player, action: unknown, value: unknown)
		if not limiter:check(player) then
			return { Ok = false, Error = "Cooldown" }
		end
		local handler = if type(action) == "string" then HANDLERS[action] else nil
		if not handler or not GameSessionService:IsMember(player) then
			return { Ok = false, Error = "Invalid" }
		end
		if CharacterCheck.isSeated(player) then
			return { Ok = false, Error = "Busy" }
		end
		local ok, err = handler(player, value)
		return { Ok = ok, Error = err }
	end
end

return InventoryActionService
