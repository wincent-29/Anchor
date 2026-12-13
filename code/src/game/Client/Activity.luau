--!strict
-- Aktivitas kapal yang sedang dilakukan pemain lokal (Helm, Cannon, Repair, ...). Selama aktif, hanya input milik
-- aktivitas itu yang diteruskan GameInput. Diisi ActivityController; daftar & aturannya di Config.GameHud.Activity.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local ActivityConfig = Config.GameHud.Activity

local Activity = {}

local current: string? = nil
local changed = Instance.new("BindableEvent")
Activity.Changed = changed.Event -- tanpa argumen; baca Activity.current()

function Activity.current(): string?
	return current
end

function Activity.set(name: string?)
	if name ~= current then
		current = name
		changed:Fire()
	end
end

function Activity.allowsInput(action: string): boolean
	if not current then
		return true
	end
	return table.find(ActivityConfig.AlwaysInputs, action) ~= nil
		or table.find(ActivityConfig.List[current].Inputs, action) ~= nil
end

-- true bila ScreenGui ini boleh tampil sekarang.
function Activity.showsHud(guiName: string): boolean
	return current == nil
		or table.find(ActivityConfig.SecondaryHud, guiName) == nil
		or table.find(ActivityConfig.List[current].Hud, guiName) ~= nil
end

return Activity
