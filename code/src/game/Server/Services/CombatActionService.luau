--!strict
-- Satu pintu untuk Remote "CombatAction". Memvalidasi bentuk argumen klien lalu meneruskan ke service senjata.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local ActionServer = require(script.Parent.Parent.ActionServer)
local CannonService = require(script.Parent.CannonService)
local WeaponService = require(script.Parent.WeaponService)

local CombatActionService = {}

local HANDLERS: { [string]: ActionServer.Handler } = {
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
	ActionServer.bind("CombatAction", HANDLERS)
end

return CombatActionService
