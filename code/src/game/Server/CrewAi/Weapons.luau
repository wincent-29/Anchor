--!strict
-- Paket tool kru AI: bisakah ia menembak. Cara bertarungnya: Duel. Semua Role membawa paket yang sama (AICrewConfig.Kit).

local Bag = require(script.Parent.Bag)
local Types = require(script.Parent.Types)

local Weapons = {}

-- Peluru di tas cukup untuk satu tembakan.
function Weapons.canShoot(crew: Types.Crew): boolean
	local ranged = crew.Ranged.Ranged
	return ranged ~= nil and Bag.get(crew, ranged.Ammo) >= ranged.AmmoPerShot
end

return Weapons
