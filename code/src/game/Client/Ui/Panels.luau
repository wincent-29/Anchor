--!strict
-- Hanya satu panel item yang terbuka pada satu waktu (Backpack, Merchant, ...).

local Panels = {}

local current: string? = nil
local closeCurrent: (() -> ())? = nil

-- Panggil saat panel dibuka; panel lain yang sedang terbuka ditutup lewat `close` miliknya.
function Panels.opened(name: string, close: () -> ())
	if current and current ~= name and closeCurrent then
		closeCurrent()
	end
	current, closeCurrent = name, close
end

function Panels.closed(name: string)
	if current == name then
		current, closeCurrent = nil, nil
	end
end

function Panels.isFree(): boolean
	return current == nil
end

return Panels
