--!strict
-- Hanya satu panel item yang terbuka pada satu waktu (Backpack, Merchant, ...).

local Panels = {}

local current: string? = nil
local closeActive: (() -> ())? = nil

-- Panggil saat panel dibuka; panel lain yang sedang terbuka ditutup lewat `close` miliknya.
function Panels.opened(name: string, close: () -> ())
	if current ~= name then
		Panels.closeCurrent()
	end
	current, closeActive = name, close
end

function Panels.closed(name: string)
	if current == name then
		current, closeActive = nil, nil
	end
end

function Panels.closeCurrent()
	if closeActive then
		closeActive()
	end
end

function Panels.isFree(): boolean
	return current == nil
end

return Panels
