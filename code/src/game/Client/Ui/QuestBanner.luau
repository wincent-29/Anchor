--!strict
-- Tulisan besar quest di atas tengah layar, bergantian satu per satu. Tidak menerima input.
--   QuestBanner.push(teks)   QuestBanner.setHidden(bool): ada panel terbuka (yang mengantre menunggu)

local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Hud = require(script.Parent.Hud)
local QuestGui = require(script.Parent.QuestGui)

local BannerConfig = Config.GameHud.Quest.Banner
local FADE = TweenInfo.new(BannerConfig.FadeSeconds)

local QuestBanner = {}

local banner: CanvasGroup
local queue: { string } = {}
local running = false
local showing = false
local hidden = false

local function refresh()
	banner.Visible = showing and not hidden
end

local function run()
	while #queue > 0 do
		while hidden do
			task.wait(BannerConfig.GapSeconds)
		end
		Hud.setText(banner, table.remove(queue, 1) :: string)
		banner.GroupTransparency = 1
		showing = true
		refresh()
		TweenService:Create(banner, FADE, { GroupTransparency = 0 }):Play()
		if not GuiService.ReducedMotionEnabled then
			HudMotion.pop(banner, BannerConfig.Pop)
		end
		task.wait(BannerConfig.HoldSeconds)
		TweenService:Create(banner, FADE, { GroupTransparency = 1 }):Play()
		task.wait(BannerConfig.FadeSeconds)
		showing = false
		refresh()
		task.wait(BannerConfig.GapSeconds)
	end
	running = false
end

function QuestBanner.push(text: string)
	table.insert(queue, text)
	while #queue > BannerConfig.MaxQueue do
		table.remove(queue, 1)
	end
	if not running then
		running = true
		task.spawn(run)
	end
end

function QuestBanner.setHidden(value: boolean)
	if hidden ~= value then
		hidden = value
		refresh()
	end
end

function QuestBanner.start()
	banner = QuestGui.banner()
end

return QuestBanner
