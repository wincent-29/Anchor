--!strict
-- Shop Lobby (Design Backlog LB-07): panggung 3D + panel Style C. TAMPILAN TIDAK DIBANGUN DI SINI: StarterGui.ShopMenu
-- dirakit di Studio (skrip perakit: code/assets/ui/builders/ShopMenu.luau) dan disambung berdasarkan NAMA.
-- Kontrak nama:
--   ScreenGui "ShopMenu" > Frame "Shop" (Attribute KeepWorldVisible) >
--     Frame "DragArea" (area putar/zoom)
--     Frame "TopLeft" > ImageButton "CloseButton"
--     Frame "TopCenter" > Frame "TitlePlaque" > TextLabel "Title"; Frame "Tabs" > ImageButton "<Tab>Tab"
--       (Attribute Tab; ImageLabel "Highlight", TextLabel "Label")
--     Frame "TopRight" > Frame "PearlCard" > TextLabel "Amount"; Frame "BlackPearlCard" > TextLabel "Amount",
--       ImageButton "BuyButton"
--     Frame "ListPanel" > Frame "Categories", ScrollingFrame "ItemGrid", TextLabel "TabSoon"
--     Frame "DetailPanel" > TextLabel "ItemName", "ItemTags", "Flavor", "Hint"; Frame "Stats";
--       ImageButton "BuyButton" > TextLabel "Label", ImageLabel "PriceIcon"
--     Frame "BottomCenter" > ImageButton "ViewToggle" > TextLabel "Label"; TextLabel "ControlsHint"
--   Folder "Templates" > ImageButton "ItemCard" (ImageLabel "Art", ViewportFrame "Preview", TextLabel "NameLabel",
--     "SubLabel", Frame "Badge" > TextLabel "Label"), ImageButton "MoreCard", TextButton "Chip", Frame "StatRow"
--     (TextLabel "Label", "Value")
-- Gambar kartu terpilih/biasa diambil dari Attribute "ArtDefault"/"ArtSelected" pada template ItemCard.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local Modules = script.Parent.Parent.Shop
local CardView = require(Modules.CardView)
local Catalog = require(Modules.Catalog)
local Stage = require(Modules.Stage)
local Text = require(Modules.Text)

local LobbyHudController = require(script.Parent.LobbyHudController)

local ShopConfig = Config.Shop
local MenuConfig = Config.Ui.PlayMenu

local EDGE_CONTAINERS = { "TopLeft", "TopCenter", "TopRight", "ListPanel", "DetailPanel", "BottomCenter" }

local ShopController = {}

local gui: ScreenGui
local shop: GuiObject
local templates: Instance
local ui: { [string]: any } = {}

local state = {
	Tab = "Ship",
	Category = ShopConfig.DefaultCategory :: string,
	ItemId = nil :: string?,
	WholeShip = false,
	Profile = nil :: Types.PlayerProfile?,
}

local function find(parent: Instance, name: string): any
	return parent:WaitForChild(name)
end

local function formatAmount(amount: number): string
	local digits = tostring(math.abs(math.floor(amount + 0.5)))
	local formatted = digits:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
	return (if amount < 0 then "-" else "") .. formatted
end

local function setSegment(button: any, selected: boolean)
	button.Highlight.Visible = selected
	button.Label.TextColor3 = if selected then MenuConfig.SegmentSelected else MenuConfig.SegmentIdle
	local outline = button.Label:FindFirstChild("Outline")
	if outline then
		outline.Enabled = selected
	end
end

local function clearList(list: Instance)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

local function controlsHint(): string
	local preferred = UserInputService.PreferredInput
	if preferred == Enum.PreferredInput.Touch then
		return Text.ControlsTouch
	elseif preferred == Enum.PreferredInput.Gamepad then
		return Text.ControlsGamepad
	end
	return Text.ControlsMouse
end

-- ===== Panggung =====

local function showOnStage(keepView: boolean?)
	local item = state.ItemId and Catalog.byId(state.ItemId)
	if item then
		Stage.show(Catalog.model(item, state.WholeShip), keepView)
	else
		Stage.show(nil)
	end
	ui.ViewLabel.Text = if state.WholeShip then Text.ViewPart else Text.ViewShip
end

-- ===== Panel detail =====

local function renderDetail()
	local item = state.ItemId and Catalog.byId(state.ItemId)
	ui.DetailPanel.Visible = item ~= nil
	ui.BottomCenter.Visible = item ~= nil
	if not item then
		return
	end
	ui.ItemName.Text = item.DisplayName
	ui.ItemTags.Text = Text.Tags:format(Text.Categories[item.Category] or item.Category, item.Tier):upper()
	ui.Flavor.Text = item.Flavor

	clearList(ui.Stats)
	for index, line in Catalog.statLines(item) do
		local row = find(templates, "StatRow"):Clone()
		row.LayoutOrder = index
		row.Label.Text = line.Label
		row.Value.Text = line.Value
		row.Parent = ui.Stats
	end

	local owned = Catalog.isOwned(item)
	ui.BuyLabel.Text = if owned then Text.Owned else Text.Buy:format(formatAmount(item.Price))
	ui.PriceIcon.Visible = not owned
	ui.BuyArt.ImageColor3 = if owned then MenuConfig.DisabledTint else Color3.new(1, 1, 1)
	ui.Hint.Text = if item.Starter
		then Text.StarterOwned .. " " .. Text.OwnedHint
		elseif owned then Text.OwnedHint
		else ""
end

-- ===== Daftar item =====

local renderList: () -> ()

local function selectItem(id: string)
	if state.ItemId == id then
		return
	end
	state.ItemId = id
	for _, card in ui.ItemGrid:GetChildren() do
		if card:IsA("GuiButton") and card:GetAttribute("ItemId") then
			local selected = card:GetAttribute("ItemId") == id
			local art = card:FindFirstChild("Art") :: ImageLabel?
			local image = card:GetAttribute(if selected then "ArtSelected" else "ArtDefault")
			if art and type(image) == "string" then
				art.Image = image
			end
			if selected then
				HudMotion.pop(card, MenuConfig.SelectPop)
			end
		end
	end
	HudMotion.crossFade(ui.DetailPanel, renderDetail)
	showOnStage(false)
end

local function makeCard(item: any, order: number): GuiButton
	local card = find(templates, "ItemCard"):Clone()
	card.Name = item.Id
	card.LayoutOrder = order
	card:SetAttribute("ItemId", item.Id)
	card.NameLabel.Text = item.DisplayName
	local owned = Catalog.isOwned(item)
	card.SubLabel.Text = if owned then Text.Owned else formatAmount(item.Price)
	card.Badge.Visible = Catalog.isEquipped(item)
	card.Badge.Label.Text = Text.Equipped
	CardView.fill(card.Preview, Catalog.model(item, false))
	HudMotion.bindButton(card)
	card.Activated:Connect(function()
		selectItem(item.Id)
	end)
	return card
end

function renderList()
	clearList(ui.ItemGrid)
	local items = Catalog.items(state.Category)
	for index, item in items do
		makeCard(item, index).Parent = ui.ItemGrid
	end
	local more = find(templates, "MoreCard"):Clone()
	more.LayoutOrder = #items + 1
	more.NameLabel.Text = Text.MoreSoon
	more.SubLabel.Text = Text.MoreSoonSub
	more.Parent = ui.ItemGrid
	HudMotion.bindHover(more, Text.MoreSoonSub)

	for _, chip in ui.Categories:GetChildren() do
		if chip:IsA("TextButton") then
			local selected = chip.Name == state.Category
			chip.BackgroundColor3 = if selected
				then chip:GetAttribute("SelectedColor")
				else chip:GetAttribute("IdleColor")
			chip.TextColor3 = if selected then MenuConfig.SegmentSelected else MenuConfig.SegmentIdle
		end
	end

	-- Pilih item pertama kategori ini (atau kosongkan panggung bila belum ada item).
	state.ItemId = nil
	local first = items[1]
	if first then
		selectItem(first.Id)
	else
		renderDetail()
		Stage.show(nil)
	end
	HudMotion.staggerIn(ui.ItemGrid, 0)
end

local function selectCategory(category: string)
	if state.Category == category then
		return
	end
	state.Category = category
	state.WholeShip = false
	renderList()
end

local function selectTab(tab: string)
	state.Tab = tab
	for _, button in ui.Tabs:GetDescendants() do
		if button:IsA("GuiButton") then
			setSegment(button, button:GetAttribute("Tab") == tab)
		end
	end
	local ship = tab == "Ship"
	ui.Categories.Visible = ship
	ui.ItemGrid.Visible = ship
	ui.TabSoon.Visible = not ship
	ui.TabSoon.Text = (Text.TabSoon :: any)[tab] or ""
	ui.DetailPanel.Visible = ship and state.ItemId ~= nil
	ui.BottomCenter.Visible = ship and state.ItemId ~= nil
end

-- ===== Buka / tutup =====

local function open()
	if Stage.isActive() then
		return
	end
	HudMotion.screenTransition(function()
		Stage.enter()
		HudMotion.openModal(shop)
		ui.ControlsHint.Text = controlsHint()
		selectTab(state.Tab)
		renderList()
	end)
end

local function close()
	if not Stage.isActive() then
		return
	end
	HudMotion.screenTransition(function()
		HudMotion.closeModal(shop)
		Stage.leave()
	end)
end

local function renderCurrency(profile: Types.PlayerProfile)
	state.Profile = profile
	if ui.PearlAmount then
		ui.PearlAmount.Text = formatAmount(profile.Currencies.Pearl or 0)
		ui.BlackPearlAmount.Text = formatAmount(profile.Currencies.BlackPearl or 0)
	end
end

-- ===== Wiring =====

local function wire()
	gui = find(Players.LocalPlayer:WaitForChild("PlayerGui"), "ShopMenu")
	shop = find(gui, "Shop")
	templates = find(gui, "Templates")
	-- Folder di ScreenGui tetap ikut tergambar: simpan template di luar PlayerGui.
	templates.Parent = script

	for _, name in EDGE_CONTAINERS do
		ui[name] = find(shop, name)
		HudMotion.autoScale(ui[name])
	end
	local top = ui.TopCenter
	find(find(top, "TitlePlaque"), "Title").Text = Text.Title
	ui.Tabs = find(top, "Tabs")
	ui.Categories = find(ui.ListPanel, "Categories")
	ui.ItemGrid = find(ui.ListPanel, "ItemGrid")
	ui.TabSoon = find(ui.ListPanel, "TabSoon")
	for _, name in { "ItemName", "ItemTags", "Flavor", "Hint", "Stats" } do
		ui[name] = find(ui.DetailPanel, name)
	end
	local buy = find(ui.DetailPanel, "BuyButton")
	ui.BuyLabel = find(buy, "Label")
	ui.BuyArt = find(buy, "Art")
	ui.PriceIcon = find(buy, "PriceIcon")
	local toggle = find(ui.BottomCenter, "ViewToggle")
	ui.ViewLabel = find(toggle, "Label")
	ui.ControlsHint = find(ui.BottomCenter, "ControlsHint")
	ui.PearlAmount = find(find(ui.TopRight, "PearlCard"), "Amount")
	local blackPearlCard = find(ui.TopRight, "BlackPearlCard")
	ui.BlackPearlAmount = find(blackPearlCard, "Amount")

	Stage.bindInput(find(shop, "DragArea"))

	local closeButton = find(ui.TopLeft, "CloseButton")
	HudMotion.bindButton(closeButton, Text.CloseTooltip)
	closeButton.Activated:Connect(close)

	for _, button in ui.Tabs:GetDescendants() do
		if button:IsA("GuiButton") then
			local tab = button:GetAttribute("Tab")
			button.Label.Text = (Text.Tabs :: any)[tab] or tab
			HudMotion.bindButton(button)
			button.Activated:Connect(function()
				selectTab(tab)
			end)
		end
	end

	local chipTemplate = find(templates, "Chip")
	for index, category in ShopConfig.Categories do
		local chip = chipTemplate:Clone()
		chip.Name = category
		chip.LayoutOrder = index
		chip.Text = (Text.Categories :: any)[category] or category
		chip.Parent = ui.Categories
		HudMotion.bindButton(chip)
		chip.Activated:Connect(function()
			selectCategory(category)
		end)
	end

	HudMotion.bindButton(buy)
	buy.Activated:Connect(function()
		local item = state.ItemId and Catalog.byId(state.ItemId)
		if item and not Catalog.isOwned(item) then
			LobbyHudController.showInfo(Text.BuySoonTitle, Text.BuySoonBody, true)
		end
	end)

	HudMotion.bindButton(toggle)
	toggle.Activated:Connect(function()
		state.WholeShip = not state.WholeShip
		showOnStage(true)
	end)

	local topUp = find(blackPearlCard, "BuyButton")
	HudMotion.bindButton(topUp, Text.BuyTooltip)
	topUp.Activated:Connect(function()
		LobbyHudController.showInfo(Text.BlackPearlTitle, Text.BlackPearlBody, true)
	end)

	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
		ui.ControlsHint.Text = controlsHint()
	end)
end

function ShopController:Init()
	LobbyHudController.setMenuAction("ShopButton", open)
end

function ShopController:Start()
	Net.event("ProfileChanged").OnClientEvent:Connect(renderCurrency)
	wire()
	if state.Profile then
		renderCurrency(state.Profile)
	end
end

return ShopController
