--!strict
-- Pesan singkat di bawah minimap (dapat resource, Bag penuh, peta ditemukan). Pindah ke tepi layar saat ada panel terbuka.
-- Kontrak UI: ScreenGui "FeedHud" > Frame "List" > CanvasGroup "EntryTemplate" (TextLabel "Label", Frame "Accent").

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Hud = require(script.Parent.Hud)
local Panels = require(script.Parent.Panels)

local FeedConfig = Config.GameHud.Feed
local FADE = TweenInfo.new(0.3)

local Feed = {}

local entries: { CanvasGroup } = {}
local order = 0

local function remove(entry: CanvasGroup)
	local index = table.find(entries, entry)
	if index then
		table.remove(entries, index)
		entry:Destroy()
	end
end

-- `color` = garis penanda di kiri pesan (tier tool, jenis resource, Gold).
function Feed.push(text: string, color: Color3?)
	local list = Hud.find(Hud.screen("FeedHud"), "List")
	Hud.variant(list, if Panels.isFree() then nil else "Panel")
	order += 1
	local entry = Hud.clone(Hud.find(list, "EntryTemplate"), "Entry", list) :: CanvasGroup
	entry.LayoutOrder = order
	Hud.setText(entry, text)
	local accent = entry:FindFirstChild("Accent") :: Frame
	if color then
		accent.BackgroundColor3 = color
		accent.Visible = true
	end
	entry.GroupTransparency = 1
	TweenService:Create(entry, FADE, { GroupTransparency = 0 }):Play()
	table.insert(entries, entry)
	while #entries > FeedConfig.MaxEntries do
		remove(entries[1])
	end
	task.delay(FeedConfig.Lifetime, function()
		if entry.Parent then
			TweenService:Create(entry, FADE, { GroupTransparency = 1 }):Play()
			task.wait(FADE.Time)
			remove(entry)
		end
	end)
end

return Feed
