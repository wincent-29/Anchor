--!strict
-- Satu pintu untuk Remote "CombatAction". Memvalidasi bentuk argumen klien lalu meneruskan ke service senjata.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local CannonService = require(script.Parent.CannonService)
local GameSessionService = require(script.Parent.GameSessionService)
local WeaponService = require(script.Parent.WeaponService)

local RATE_BURST = 10
local RATE_PER_SECOND = 6

type Handler = (player: Player, value: any) -> (boolean, string?)

local CombatActionService = {}

local limiter = RateLimiter.new(RATE_BURST, RATE_PER_SECOND)

local HANDLERS: { [string]: Handler } = {
	-- value = { Target: Vector3 (titik bidik), At: number (time() saat tombol ditekan) }.
	FireCannon = function(player, request)
		if
			type(request) ~= "table"
			or not Guard.isFiniteVector3(request.Target)
			or not Guard.isFiniteNumber(request.At)
		then
			return false, "Invalid"
		end
		return CannonService:Fire(player, request)
	end,
	LeaveCannon = function(player)
		return CannonService:Leave(player)
	end,
	-- value = { Target: Vector3, Enemy: Model? (musuh yang dibidik di layar pemain) }.
	FireWeapon = function(player, request)
		if type(request) ~= "table" or not Guard.isFiniteVector3(request.Target) then
			return false, "Invalid"
		end
		if request.Enemy ~= nil and (typeof(request.Enemy) ~= "Instance" or not request.Enemy:IsA("Model")) then
			return false, "Invalid"
		end
		return WeaponService:Fire(player, request)
	end,
	Swing = function(player)
		return WeaponService:Swing(player)
	end,
}

function CombatActionService:Start()
	Net.func("CombatAction").OnServerInvoke = function(player: Player, action: unknown, value: unknown)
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

return CombatActionService
