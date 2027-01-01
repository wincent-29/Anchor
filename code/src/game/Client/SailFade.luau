--!strict
-- Layar kapal (Model "Sail", semua Hull & set) tembus pandang hanya di layar pemain ini, supaya pandangan juru mudi & juru
-- meriam tidak tertutup layar kapalnya sendiri.
--   local fade = SailFade.new()
--   fade:set(ship, 0.85)   -- membuat layar kapal itu tembus pandang; kapal sebelumnya dikembalikan
--   fade:set(nil, 0)       -- mengembalikan semuanya

local SailFade = {}
SailFade.__index = SailFade

type Data = { _parts: { BasePart } }
export type SailFade = typeof(setmetatable({} :: Data, SailFade))

function SailFade.new(): SailFade
	return setmetatable({ _parts = {} } :: Data, SailFade)
end

function SailFade.set(self: SailFade, ship: Instance?, transparency: number)
	for _, part in self._parts do
		part.LocalTransparencyModifier = 0
	end
	table.clear(self._parts)
	local sail = if ship then ship:FindFirstChild("Sail") else nil
	for _, part in if sail then sail:GetDescendants() else {} do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = transparency
			table.insert(self._parts, part)
		end
	end
end

return SailFade
