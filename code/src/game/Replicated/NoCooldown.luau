--!strict
-- Alat uji "No Cooldown" di panel DEV, BERSAMA (dibaca simulasi di server & klien).
-- Kontrak: Player > Attribute "DevNoCooldown" (bool), hanya ditulis DevService.
-- Berlaku untuk skill tool, isi ulang meriam, dan jeda makan. Tempo serangan biasa (UseCooldown) tidak ikut.

local NoCooldown = {}

NoCooldown.Attribute = "DevNoCooldown"

function NoCooldown.isOn(player: Player): boolean
	return player:GetAttribute(NoCooldown.Attribute) == true
end

-- Lama cooldown yang berlaku untuk pemain ini (0 bila alat uji menyala).
function NoCooldown.seconds(player: Player, seconds: number): number
	return if NoCooldown.isOn(player) then 0 else seconds
end

return NoCooldown
