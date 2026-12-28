--!strict
-- Bentuk GREYBOX untuk HUD quest pulau. Bila ScreenGui bernama sama sudah ada di StarterGui (UI final), itu yang dipakai.
-- Kontrak UI:
--   ScreenGui "QuestHud" > Frame "Cards" > Frame "Main", "Side" > CanvasGroup "Body" > Frame "Accent",
--     TextLabel "Title", "Step", "Objective", "Progress", "Time"
--   ScreenGui "QuestMarkerHud" (ScreenInsets None) > CanvasGroup "Main", "Side" > Frame "Pointer", "Diamond", TextLabel "Distance"
--   ScreenGui "QuestBannerHud" > CanvasGroup "Banner" > TextLabel "Label"
-- Letak & ukuran PC / HP lewat Attribute yang dibaca Ui/Hud (Fit, CompactPosition, ...); letak luarnya di Config.GameHud.Quest.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local Hud = require(script.Parent.Hud)

local QuestConfig = Config.GameHud.Quest
local CardConfig = QuestConfig.Cards
local MarkerConfig = QuestConfig.Marker
local BannerConfig = QuestConfig.Banner

local LEFT, RIGHT = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right
local TOP = Enum.TextYAlignment.Top
local MIN_TEXT = 8

local QuestGui = {}

type Box = { number } -- x, y, lebar, tinggi

local function attributes(object: Instance, values: { [string]: any })
	for name, value in values do
		object:SetAttribute(name, value)
	end
end

local function group(name: string, props: { [string]: any }, parent: Instance): CanvasGroup
	local object = Instance.new("CanvasGroup")
	object.Name = name
	object.BorderSizePixel = 0
	object.BackgroundTransparency = 1
	for key, value in props do
		(object :: any)[key] = value
	end
	object.Parent = parent
	return object
end

local function corner(parent: Instance)
	local object = Instance.new("UICorner")
	object.CornerRadius = UDim.new(0, 6)
	object.Parent = parent
end

local function text(name: string, size: number, align: Enum.TextXAlignment, parent: Instance, pc: Box, phone: Box)
	local label = Greybox.label(name, "", {
		Position = UDim2.fromOffset(pc[1], pc[2]),
		Size = UDim2.fromOffset(pc[3], pc[4]),
		TextXAlignment = align,
		TextWrapped = true,
	}, parent)
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = size
	limit.MinTextSize = MIN_TEXT
	limit.Parent = label
	attributes(label, {
		CompactPosition = UDim2.fromOffset(phone[1], phone[2]),
		CompactSize = UDim2.fromOffset(phone[3], phone[4]),
	})
	return label
end

local function buildCard(name: string, order: number, parent: Instance)
	local size, phone = CardConfig.Size, CardConfig.CompactSize
	local slot = Greybox.frame(name, {
		Size = UDim2.fromOffset(size.X, size.Y),
		BackgroundTransparency = 1,
		LayoutOrder = order,
		Visible = false,
	}, parent)
	attributes(slot, { CompactSize = UDim2.fromOffset(phone.X, phone.Y) })
	local body = group("Body", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = CardConfig.BackColor,
		BackgroundTransparency = CardConfig.BackTransparency,
	}, slot)
	corner(body)
	Greybox.frame("Accent", { Size = UDim2.new(0, 4, 1, 0), BackgroundColor3 = QuestConfig.Colors[name] }, body)
	-- HP: angka & waktu di kolom kanan supaya kartunya pendek.
	text("Title", 16, LEFT, body, { 12, 7, size.X - 84, 20 }, { 12, 4, phone.X - 72, 18 }).Font = Enum.Font.GothamBold
	text("Step", 12, RIGHT, body, { size.X - 68, 7, 58, 20 }, { phone.X - 60, 4, 52, 18 }).TextTransparency = 0.25
	local objective = text("Objective", 14, LEFT, body, { 12, 29, size.X - 22, 36 }, { 12, 23, phone.X - 78, 35 })
	objective.TextYAlignment = TOP
	text("Progress", 15, LEFT, body, { 12, 69, 100, 20 }, { phone.X - 60, 22, 52, 18 })
	text("Time", 16, RIGHT, body, { size.X - 110, 69, 100, 20 }, { phone.X - 60, 40, 52, 18 }).Font =
		Enum.Font.GothamBold
end

local function buildCards(gui: ScreenGui)
	local size, phone = CardConfig.Size, CardConfig.CompactSize
	local cards = Greybox.frame("Cards", {
		AnchorPoint = CardConfig.Anchor,
		Position = CardConfig.Position,
		Size = UDim2.fromOffset(size.X, size.Y * 2 + CardConfig.Gap),
		BackgroundTransparency = 1,
	}, gui)
	attributes(cards, {
		Fit = true,
		CompactAnchor = CardConfig.CompactAnchor,
		CompactPosition = CardConfig.CompactPosition,
		CompactSize = UDim2.fromOffset(phone.X, phone.Y * 2 + CardConfig.Gap),
		CompactScale = CardConfig.CompactScale,
	})
	local list = Instance.new("UIListLayout")
	list.Padding = UDim.new(0, CardConfig.Gap)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = cards
	buildCard("Main", 1, cards)
	buildCard("Side", 2, cards)
end

local function outline(parent: Instance, thickness: number)
	local stroke = Instance.new("UIStroke")
	stroke.Color = QuestConfig.Colors.Outline
	stroke.Thickness = thickness
	stroke.Parent = parent
end

local function buildMarkers(gui: ScreenGui)
	local size, center = MarkerConfig.Size, MarkerConfig.Center
	for _, name in { "Side", "Main" } do -- Main digambar di atas Side
		local marker = group(name, {
			AnchorPoint = center / size,
			Size = UDim2.fromOffset(size.X, size.Y),
			ZIndex = if name == "Main" then 2 else 1,
			Visible = false,
		}, gui)
		-- Ujung penunjuk arah: wadahnya diputar, ujungnya selalu di atas wadah.
		local pointer = Greybox.frame("Pointer", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromOffset(center.X, center.Y),
			Size = UDim2.fromOffset(MarkerConfig.PointerRadius * 2, MarkerConfig.PointerRadius * 2),
			BackgroundTransparency = 1,
			Visible = false,
		}, marker)
		for _, info in { { "Tip", pointer, MarkerConfig.TipSize }, { "Diamond", marker, MarkerConfig.DiamondSize } } do
			local isTip = info[1] == "Tip"
			local shape = Instance.new("Frame")
			shape.Name = info[1] :: string
			shape.AnchorPoint = Vector2.new(0.5, 0.5)
			shape.Position = if isTip then UDim2.fromScale(0.5, 0) else UDim2.fromOffset(center.X, center.Y)
			shape.Size = UDim2.fromOffset(info[3] :: number, info[3] :: number)
			shape.Rotation = 45
			shape.BackgroundColor3 = QuestConfig.Colors[name]
			shape.BorderSizePixel = 0
			shape.ZIndex = if isTip then 1 else 2
			outline(shape, 1.5)
			shape.Parent = info[2] :: Instance
		end
		local label = Greybox.label("Distance", "", {
			Position = UDim2.fromOffset(0, size.Y - 18),
			Size = UDim2.fromOffset(size.X, 17),
			Font = Enum.Font.GothamBold,
			TextScaled = false,
			TextSize = 14,
			ZIndex = 3,
		}, marker)
		outline(label, 2)
	end
end

local function buildBanner(gui: ScreenGui)
	local banner = group("Banner", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = BannerConfig.Position,
		Size = UDim2.fromOffset(BannerConfig.Size.X, BannerConfig.Size.Y),
		BackgroundColor3 = CardConfig.BackColor,
		BackgroundTransparency = CardConfig.BackTransparency,
		Visible = false,
	}, gui)
	corner(banner)
	attributes(banner, {
		Fit = true,
		CompactPosition = BannerConfig.CompactPosition,
		CompactSize = UDim2.fromOffset(BannerConfig.CompactSize.X, BannerConfig.CompactSize.Y),
		CompactScale = BannerConfig.CompactScale,
	})
	local label = Greybox.label("Label", "", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, -24, 1, -14),
		Font = Enum.Font.GothamBold,
		TextColor3 = QuestConfig.Colors.Main,
	}, banner)
	outline(label, 2)
end

local function screen(name: string, build: (gui: ScreenGui) -> (), props: { [string]: any }): ScreenGui
	if not StarterGui:FindFirstChild(name) then
		local gui = Greybox.screen(name, props)
		build(gui)
		gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	end
	return Hud.screen(name)
end

function QuestGui.cards(): Frame
	local gui = screen("QuestHud", buildCards, { ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets })
	return Hud.find(gui, "Cards")
end

-- Koordinatnya sama dengan Camera:WorldToViewportPoint. Digambar di belakang HUD lain.
function QuestGui.markers(): ScreenGui
	return screen("QuestMarkerHud", buildMarkers, { ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = -1 })
end

function QuestGui.banner(): CanvasGroup
	local gui = screen("QuestBannerHud", buildBanner, {
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
		DisplayOrder = 2,
	})
	return Hud.find(gui, "Banner")
end

return QuestGui
