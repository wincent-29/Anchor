--!strict
-- Paket tool kru AI: bisakah ia menembak. Cara bertarungnya: Duel. Semua Role membawa paket yang sama (AICrewConfig.Kit).

local Workspace = game:GetService("Workspace")

local Bag = require(script.Parent.Bag)
local Types = require(script.Parent.Types)

local Weapons = {}

-- Peluru di tas cukup untuk satu tembakan.
function Weapons.canShoot(crew: Types.Crew): boolean
	local ranged = crew.Ranged.Ranged
	return ranged ~= nil and Bag.get(crew, ranged.Ammo) >= ranged.AmmoPerShot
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
