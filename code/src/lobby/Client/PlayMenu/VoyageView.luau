--!strict
-- "Choose Your Waters": kartu mode, pilihan siapa yang boleh masuk, dan ukuran kru.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Kit = require(script.Parent.Kit)
local State = require(script.Parent.State)
local Text = require(script.Parent.Text)

local CrewConfig = Config.Crew

local VoyageView = {}

local modeList: GuiObject
local picker: GuiObject
local selected: GuiObject
local sizeLabel: TextLabel
local minus: GuiButton
local plus: GuiButton
local shownMode: string? = nil
local shownSize: number? = nil

local function islandCount(mode: string): number
	local total = 0
	for _, count in (Config.Modes.Modes :: any)[mode].IslandQuota do
		total += count
	end
	return total
end

-- Penjelasan mode (dipakai kartu & menu Mode di Staging).
function VoyageView.modeTip(mode: string): string
	local info = (Config.Modes.Modes :: any)[mode]
	local profile = State.Profile
	local lines = { mode, Text.ModeFlavor[mode], string.format(Text.ModeRings, islandCount(mode), info.LayerCount) }
	if State.isModeLocked(mode) then
		table.insert(lines, Text.ModeLocked)
		return Kit.tip(lines)
	end
	local record = if profile then (profile.Stats.Modes :: any)[mode] else nil
	if record and record.Played > 0 then
		table.insert(lines, string.format(Text.ModeRecord, record.Won, record.Played))
	else
		table.insert(lines, Text.ModeNoRecord)
	end
	if info.UnlocksLateGameOnWin and profile and not profile.UnlockedLateGame then
		table.insert(lines, Text.ModeUnlocks)
	end
	return Kit.tip(lines)
end

-- Ubah satu pengaturan: lewat server bila sudah punya kru, selain itu cukup pilihan sementara.
local function change(ctx: Kit.Context, key: string, value: any)
	if not State.canEdit() then
		ctx.Toast(Text.HostOnly)
	elseif State.mine() then
		ctx.Send("UpdateSettings", { [key] = value })
	else
		(State.Draft :: any)[key] = value
		ctx.Render()
	end
end

local function atMin(): boolean
	local mine = State.mine()
	local floor = math.max(CrewConfig.MinMaxPlayers, if mine then #mine.Members else 1)
	return State.settings().MaxPlayers <= floor
end

local function atMax(): boolean
	return State.settings().MaxPlayers >= CrewConfig.DefaultMaxPlayers
end

local function sizeTip(atLimit: () -> boolean, normal: string, limitText: string): () -> string
	return function()
		if not State.canEdit() then
			return Text.HostOnly
		end
		return if atLimit() then limitText else normal
	end
end

function VoyageView.bind(board: Instance, ctx: Kit.Context)
	local page = Kit.find(board, "VoyagePage")
	modeList = Kit.find(page, "ModeList")
	for _, mode in Config.Modes.Order do
		local card = Kit.find(modeList, `{mode}Card`)
		Kit.onClick(card, function()
			return VoyageView.modeTip(mode)
		end, function()
			if State.isModeLocked(mode) then
				HudMotion.pop(Kit.find(card, "LockIcon"))
				ctx.Toast(Text.ModeLocked)
			elseif State.settings().Mode ~= mode then
				change(ctx, "Mode", mode)
			end
		end)
	end

	picker = Kit.find(page, "VisibilityPicker")
	selected = Kit.find(picker, "Selected")
	for _, visibility in CrewConfig.Visibilities do
		Kit.onClick(Kit.find(picker, `{visibility}Button`), Kit.tip(Text.VisibilityTip[visibility]), function()
			if State.settings().Visibility ~= visibility then
				change(ctx, "Visibility", visibility)
			end
		end)
	end

	local size = Kit.find(page, "CrewSizePicker")
	sizeLabel = Kit.find(size, "MaxPlayersLabel")
	minus = Kit.find(size, "MinusButton")
	plus = Kit.find(size, "PlusButton")
	for button, step in { [minus] = -1, [plus] = 1 } :: { [GuiButton]: number } do
		local tip = if step < 0
			then sizeTip(atMin, Text.SizeDown, Text.SizeMin)
			else sizeTip(atMax, Text.SizeUp, Text.SizeMax)
		Kit.onClick(button, tip, function()
			change(ctx, "MaxPlayers", State.settings().MaxPlayers + step)
		end)
	end
end

function VoyageView.playIntro()
	HudMotion.staggerIn(modeList, Config.Ui.Motion.ContentDelay)
end

-- Denyut tombol "+" sebagai petunjuk saat slot tertutup diklik.
function VoyageView.hintSize()
	HudMotion.pop(plus)
end

function VoyageView.render()
	local settings = State.settings()
	for _, mode in Config.Modes.Order do
		local card = Kit.find(modeList, `{mode}Card`)
		local locked = State.isModeLocked(mode)
		local isSelected = settings.Mode == mode
		card.ArtLocked.Visible = locked
		card.ArtSelected.Visible = isSelected and not locked
		card.ArtDefault.Visible = not isSelected and not locked
		card.LockIcon.Visible = locked
		card.ModeInfo.Text = if locked then Text.ModeLockedShort else string.format(Text.ModeInfo, islandCount(mode))
		if isSelected and shownMode ~= nil and shownMode ~= mode then
			HudMotion.pop(card, Config.Ui.PlayMenu.SelectPop)
		end
	end
	shownMode = settings.Mode

	for _, visibility in CrewConfig.Visibilities do
		local button = Kit.find(picker, `{visibility}Button`)
		local isSelected = settings.Visibility == visibility
		Kit.setSegment(button, isSelected)
		if isSelected then
			HudMotion.slideTo(selected, button.Position)
		end
	end

	sizeLabel.Text = tostring(settings.MaxPlayers)
	if shownSize ~= nil and shownSize ~= settings.MaxPlayers then
		HudMotion.pop(sizeLabel)
	end
	shownSize = settings.MaxPlayers
	local canEdit = State.canEdit()
	Kit.setEnabled(minus, canEdit and not atMin())
	Kit.setEnabled(plus, canEdit and not atMax())
end

return VoyageView
