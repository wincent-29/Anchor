--!strict
-- Layar yang butuh kursor mouse tetapi bukan panel item (Panels): Map, panel DEV. Selama ada yang terbuka, shiftlock
-- senjata (AimController) dilepas.

local Panels = require(script.Parent.Panels)

local Cursor = {}

local holders: { [string]: boolean } = {}

function Cursor.hold(name: string, on: boolean)
	holders[name] = if on then true else nil
end

function Cursor.isNeeded(): boolean
	return next(holders) ~= nil or not Panels.isFree()
end

return Cursor
