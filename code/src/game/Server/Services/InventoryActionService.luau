--!strict
-- Satu pintu untuk Remote "InventoryAction". Memvalidasi argumen klien lalu meneruskan ke service terkait.
-- Menambah jenis tool baru = tambah entri di TOOL_ACTIONS.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local FoodService = require(script.Parent.FoodService)
local GameSessionService = require(script.Parent.GameSessionService)
local HotbarService = require(script.Parent.HotbarService)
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
		local ok, err = handler(player, value)
		return { Ok = ok, Error = err }
	end
end

return InventoryActionService
