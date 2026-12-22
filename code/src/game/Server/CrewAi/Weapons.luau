--!strict
-- Paket tool kru AI: kapan menembak, kapan memukul. Semua Role membawa paket yang sama (AICrewConfig.Kit).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local Bag = require(script.Parent.Bag)
local Types = require(script.Parent.Types)

local Weapons = {}

-- Peluru di tas cukup untuk satu tembakan.
function Weapons.canShoot(crew: Types.Crew): boolean
	local ranged = crew.Ranged.Ranged
	return ranged ~= nil and Bag.get(crew, ranged.Ammo) >= ranged.AmmoPerShot
end

-- Dalam jangkauan pukul = Cutlass (hemat peluru); lebih jauh = Flintlock selama ada peluru.
function Weapons.pick(crew: Types.Crew, distance: number): ToolsTypes.ToolInfo
	local melee = crew.Melee.Melee
	local inReach = crew.Body.Mode == "Land" and melee ~= nil and distance <= melee.Range
	return if not inReach and Weapons.canShoot(crew) then crew.Ranged else crew.Melee
end

-- Tidak terhalang daratan atau bangunan pulau.
function Weapons.clearShot(origin: Vector3, target: Vector3): boolean
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	if not landmasses then
		return true
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { landmasses }
	params.RespectCanCollide = true
	return Workspace:Raycast(origin, target - origin, params) == nil
end

return Weapons
