--!strict
-- Pesan singkat di bawah HUD sesi (dapat resource, Bag penuh, peta ditemukan). GREYBOX (Design Backlog GM-11).
-- Kontrak UI final: ScreenGui "FeedHud" > Frame "List" > TextLabel "Entry".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local Panels = require(script.Parent.Panels)

local FeedConfig = Config.GameHud.Feed
local FADE = TweenInfo.new(0.3)
local TOP = 128 -- jarak dari tepi atas (piksel)
local TOP_WITH_PANEL = 36 -- naik saat ada panel terbuka supaya tidak menutupi barisnya

local Feed = {}

local list: Frame? = nil
local entries: { TextLabel } = {}
local order = 0

local function getList(): Frame
	if list then
		return list
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "FeedHud"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 8 -- di atas panel item & Merchant supaya pesan error tetap terbaca di layar HP
	local frame = Instance.new("Frame")
	frame.Name = "List"
	frame.BackgroundTransparency = 1
	frame.AnchorPoint = Vector2.new(0.5, 0)
	frame.Size = UDim2.fromOffset(340, 90)
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 4)
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = frame
	frame.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	list = frame
	return frame
end

local function remove(entry: TextLabel)
	local index = table.find(entries, entry)
	if index then
		table.remove(entries, index)
		entry:Destroy()
	end
end

function Feed.push(text: string, color: Color3?)
	local frame = getList()
	frame.Position = UDim2.new(0.5, 0, 0, if Panels.isFree() then TOP else TOP_WITH_PANEL)
	order += 1
	local entry = Greybox.label("Entry", text, {
		Size = UDim2.new(1, 0, 0, 26),
		LayoutOrder = order,
		TextColor3 = color or Greybox.Colors.Text,
		TextStrokeTransparency = 0.4,
		BackgroundColor3 = Greybox.Colors.Panel,
		BackgroundTransparency = 0.3,
	}, frame)
	table.insert(entries, entry)
	while #entries > FeedConfig.MaxEntries do
		remove(entries[1])
	end
	task.delay(FeedConfig.Lifetime, function()
		if entry.Parent then
			TweenService
				:Create(entry, FADE, { TextTransparency = 1, TextStrokeTransparency = 1, BackgroundTransparency = 1 })
				:Play()
			task.wait(FADE.Time)
			remove(entry)
		end
	end)
end

return Feed
