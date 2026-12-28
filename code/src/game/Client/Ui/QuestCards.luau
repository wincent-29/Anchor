--!strict
-- Kartu tujuan quest: "Main" (misi pulau) dan "Side" (satu quest sampingan). QuestController menentukan isinya.
--   QuestCards.set("Main", view | nil)   nil = kartu menyingkir
--   QuestCards.setHidden(bool)           ada panel terbuka: sembunyikan seketika tanpa mengubah isi

local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Hud = require(script.Parent.Hud)
local QuestGui = require(script.Parent.QuestGui)

local QuestConfig = Config.GameHud.Quest
local CardConfig = QuestConfig.Cards
local Colors = QuestConfig.Colors

local HOME = UDim2.fromScale(0.5, 0.5)
local SLIDE_IN = TweenInfo.new(CardConfig.SlideSeconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local SLIDE_OUT = TweenInfo.new(CardConfig.SlideSeconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

export type View = {
	Entry: Instance, -- pemilik kartu; entri lain di tempat yang sama ikut berdenyut
	Title: string,
	Step: string,
	Objective: string,
	Progress: string,
	Time: string,
	Urgent: boolean,
	Done: boolean,
}
type Slot = { Name: string, Root: any, Body: any, Shown: boolean, Entry: Instance?, StepKey: string, Token: number }

local QuestCards = {}

local cards: Frame
local slots: { [string]: Slot } = {}

-- Posisi di luar layar: kartu PC masuk dari kanan, kartu HP dari kiri.
local function away(): UDim2
	if GuiService.ReducedMotionEnabled then
		return HOME
	end
	local side = if Hud.isCompact() then -1 else 1
	return HOME + UDim2.fromOffset(side * CardConfig.SlideDistance, 0)
end

local function slideIn(slot: Slot)
	slot.Token += 1
	slot.Shown = true
	if not slot.Root.Visible then
		slot.Root.Visible = true
		slot.Body.GroupTransparency = 1
		slot.Body.Position = away()
	end
	TweenService:Create(slot.Body, SLIDE_IN, { GroupTransparency = 0, Position = HOME }):Play()
end

local function slideOut(slot: Slot)
	slot.Token += 1
	slot.Shown = false
	slot.Entry = nil
	local token = slot.Token
	TweenService:Create(slot.Body, SLIDE_OUT, { GroupTransparency = 1, Position = away() }):Play()
	task.delay(CardConfig.SlideSeconds, function()
		if slot.Token == token then
			slot.Root.Visible = false
		end
	end)
end

local function fill(slot: Slot, view: View)
	local body = slot.Body
	body.Title.Text = view.Title
	body.Step.Text = view.Step
	body.Objective.Text = view.Objective
	body.Objective.TextColor3 = if view.Done then Colors.Done else Colors.Text
	body.Progress.Text = view.Progress
	body.Progress.TextXAlignment = if Hud.isCompact() then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left
	body.Time.Text = view.Time
	body.Time.TextColor3 = if view.Urgent then Colors.Urgent else Colors.Text
	body.Accent.BackgroundColor3 = if view.Done then Colors.Done else Colors[slot.Name]
end

function QuestCards.set(name: string, view: View?)
	local slot = slots[name]
	if not view then
		if slot.Shown then
			slideOut(slot)
		end
		return
	end
	-- Angka dan waktu tidak ikut: hanya langkah atau tujuan baru yang berdenyut.
	local stepKey = `{view.Step}|{view.Objective}`
	local isNew = slot.Entry ~= view.Entry or slot.StepKey ~= stepKey
	slot.Entry, slot.StepKey = view.Entry, stepKey
	fill(slot, view)
	if not slot.Shown then
		slideIn(slot)
	elseif isNew and not GuiService.ReducedMotionEnabled then
		HudMotion.pop(slot.Body, CardConfig.StepPop)
	end
end

function QuestCards.setHidden(hidden: boolean)
	cards.Visible = not hidden
end

function QuestCards.start()
	cards = QuestGui.cards()
	for _, name in { "Main", "Side" } do
		local root = Hud.find(cards, name)
		slots[name] = {
			Name = name,
			Root = root,
			Body = Hud.find(root, "Body"),
			Shown = false,
			Entry = nil,
			StepKey = "",
			Token = 0,
		}
	end
end

return QuestCards
