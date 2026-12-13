--!strict
-- Tampilan panel Merchant: kiri = jual Treasure, kanan = beli barang. Tidak menyimpan logika transaksi.
-- GREYBOX (Design Backlog GM-12). Kontrak UI final: ScreenGui "MerchantPanel" > Frame "Panel"
--   > TextLabel "Title" & "Restock", TextButton "CloseButton",
--     Frame "Sell" (ScrollingFrame "List", TextLabel "Note", TextButton "SellAllButton"), Frame "Buy" (ScrollingFrame "List").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local TradeMath = require(ReplicatedStorage.GameShared.TradeMath)
local Text = require(script.Parent.Parent.Text)

local HudConfig = Config.GameHud
local PanelConfig = HudConfig.Merchant
local MerchantConfig = Config.Merchant

local HEADER = 40
local SECTION_TITLE = 26
local FOOTER = 50
local MARGIN = 8
local SELL_WIDTH = 64
local BUY_WIDTH = 52
local TEXT_SIZE = 15

export type Callbacks = {
	Close: () -> (),
	Sell: (entry: Instance?) -> (), -- nil = semua
	Buy: (goodId: string, amount: number) -> (),
}
type GoodRow = { Frame: Frame, Label: TextLabel, Buttons: { TextButton } }

local MerchantPanel = {}

local panel: Frame
local title: TextLabel
local restock: TextLabel
local sellFrame: Frame
local sellList: ScrollingFrame
local sellNote: TextLabel
local sellAll: TextButton
local buyFrame: Frame
local goodRows: { [string]: GoodRow } = {}
local callbacks: Callbacks

local function layout()
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	local compact = math.min(view.X, view.Y) < HudConfig.CompactShortestSide
	local width = if compact then PanelConfig.CompactSectionWidth else PanelConfig.SectionWidth
	local height = if compact then PanelConfig.CompactHeight else PanelConfig.Height
	local sections = if sellFrame.Visible then 2 else 1
	panel.Size = UDim2.fromOffset(sections * (width + MARGIN) + MARGIN, height)
	for _, section in { sellFrame, buyFrame } do
		section.Size = UDim2.new(0, width, 1, -HEADER - MARGIN)
	end
	sellFrame.Position = UDim2.fromOffset(MARGIN, HEADER)
	buyFrame.Position = UDim2.fromOffset(MARGIN + (sections - 1) * (width + MARGIN), HEADER)
end

local function rowLabel(buttonsWidth: number, parent: Instance): TextLabel
	return Greybox.label("Label", "", {
		LayoutOrder = 1,
		Size = UDim2.new(1, -buttonsWidth - MARGIN, 1, 0),
		TextScaled = false,
		TextSize = TEXT_SIZE,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextTruncate = Enum.TextTruncate.AtEnd,
	}, parent)
end

local function newRow(name: string, parent: Instance): Frame
	local row = Greybox.row(name, PanelConfig.RowHeight, parent)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, MARGIN)
	padding.Parent = row
	return row
end

local function setEnabled(button: TextButton, enabled: boolean)
	button.BackgroundColor3 = if enabled then Greybox.Colors.Primary else Greybox.Colors.Button
	button.TextTransparency = if enabled then 0 else 0.5
end

-- ===== Isi panel =====

-- `entries` = isi ReplicatedStorage.CrewTreasures; `canSell` = peti itu bisa dijual di sini sekarang.
function MerchantPanel.renderSell(entries: { Instance }, canSell: (entry: Instance) -> boolean)
	local playerCount = #Players:GetPlayers()
	Greybox.clear(sellList)
	table.sort(entries, function(a, b)
		return (a:GetAttribute("Gold") :: number) > (b:GetAttribute("Gold") :: number)
	end)
	local sellable, waitingShip = false, false
	for index, entry in entries do
		local carried = entry:GetAttribute("HolderId") ~= nil
		local enabled = canSell(entry)
		sellable = sellable or enabled
		waitingShip = waitingShip or (not enabled and not carried)
		local info = Config.Treasure.Treasures[entry:GetAttribute("TreasureId") :: string]
		local name = if carried then Text.Merchant.Carried:format(info.DisplayName) else info.DisplayName
		local row = newRow("Treasure", sellList)
		row.LayoutOrder = index
		rowLabel(SELL_WIDTH + MARGIN, row).Text = if playerCount > 1
			then Text.Merchant.TreasureSplit:format(name, info.Gold, TradeMath.share(info.Gold, playerCount))
			else Text.Merchant.Treasure:format(name, info.Gold)
		local button = Greybox.button("SellButton", Text.Merchant.SellOne, function()
			callbacks.Sell(entry)
		end, { LayoutOrder = 2, Size = UDim2.fromOffset(SELL_WIDTH, 44) }, row)
		setEnabled(button, enabled)
	end
	sellNote.Text = if #entries == 0 then Text.Merchant.NoTreasure elseif waitingShip then Text.Merchant.ShipAway else ""
	sellList.Position = UDim2.fromOffset(0, SECTION_TITLE + (if sellNote.Text == "" then 0 else 24))
	sellList.Size = UDim2.new(1, 0, 1, -FOOTER - sellList.Position.Y.Offset)
	setEnabled(sellAll, sellable)
end

-- Baris barang tidak dibangun ulang, supaya klik tidak hilang saat pemain lain ikut membeli.
function MerchantPanel.renderBuy(merchant: Instance, gold: number)
	local merchantId = merchant:GetAttribute("MerchantId") :: string
	-- Gold ikut ditulis di judul karena di layar HP panel menutupi bar atas.
	title.Text = Text.Merchant.Title:format(MerchantConfig.Merchants[merchantId].DisplayName, gold)
	for goodId, row in goodRows do
		local stock = merchant:GetAttribute(`Stock_{goodId}`) :: number?
		row.Frame.Visible = stock ~= nil
		if stock then
			local name = MerchantConfig.Goods[goodId].DisplayName
			local price = TradeMath.price(merchantId, goodId)
			row.Label.Text = if stock > 0
				then Text.Merchant.Good:format(name, price, stock)
				else Text.Merchant.GoodSoldOut:format(name)
			for _, button in row.Buttons do
				setEnabled(button, stock > 0 and gold >= price)
			end
		end
	end
end

function MerchantPanel.setRestock(seconds: number)
	local left = math.max(math.ceil(seconds), 0)
	restock.Text = Text.Merchant.Restock:format(left // 60, left % 60)
end

function MerchantPanel.show(merchant: Instance)
	local info = MerchantConfig.Merchants[merchant:GetAttribute("MerchantId") :: string]
	sellFrame.Visible = info.BuysTreasure
	panel.Visible = true
	layout()
end

function MerchantPanel.hide()
	panel.Visible = false
end

-- ===== Membangun UI =====

local function buildSection(name: string, text: string): (Frame, ScrollingFrame)
	local frame = Greybox.frame(name, { BackgroundTransparency = 1 }, panel)
	Greybox.label("Title", text, {
		Size = UDim2.new(1, 0, 0, SECTION_TITLE - 6),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, frame)
	local list = Greybox.list("List", {
		Position = UDim2.fromOffset(0, SECTION_TITLE),
		Size = UDim2.new(1, 0, 1, -SECTION_TITLE),
	}, frame)
	return frame, list
end

local function buildGoods(list: ScrollingFrame)
	local amounts = MerchantConfig.BuyAmounts
	for index, goodId in MerchantConfig.GoodsOrder do
		local frame = newRow(goodId, list)
		frame.LayoutOrder = index
		local label = rowLabel(#amounts * (BUY_WIDTH + MARGIN), frame)
		local buttons: { TextButton } = {}
		for order, amount in amounts do
			table.insert(
				buttons,
				Greybox.button(`Buy{amount}`, Text.Merchant.BuyAmount:format(amount), function()
					callbacks.Buy(goodId, amount)
				end, { LayoutOrder = order + 1, Size = UDim2.fromOffset(BUY_WIDTH, 44) }, frame)
			)
		end
		goodRows[goodId] = { Frame = frame, Label = label, Buttons = buttons }
	end
end

function MerchantPanel.build(handlers: Callbacks)
	callbacks = handlers
	local gui = Instance.new("ScreenGui")
	gui.Name = "MerchantPanel"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 6
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	panel = Greybox.frame("Panel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.46),
		Visible = false,
		Active = true,
	}, gui)
	title = Greybox.label("Title", "", {
		Position = UDim2.fromOffset(MARGIN, 8),
		Size = UDim2.new(0.5, -MARGIN, 0, HEADER - 16),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, panel)
	restock = Greybox.label("Restock", "", {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -50, 0, 11),
		Size = UDim2.new(0.5, -50, 0, HEADER - 22),
		TextXAlignment = Enum.TextXAlignment.Right,
	}, panel)
	Greybox.button("CloseButton", "X", handlers.Close, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 4, 0, -6),
		Size = UDim2.fromOffset(44, 44),
		ZIndex = 5,
	}, panel)

	sellFrame, sellList = buildSection("Sell", Text.Merchant.Sell)
	sellNote = Greybox.label("Note", "", {
		Position = UDim2.fromOffset(0, SECTION_TITLE),
		Size = UDim2.new(1, 0, 0, 18),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = Color3.fromRGB(255, 196, 110),
	}, sellFrame)
	sellAll = Greybox.button("SellAllButton", Text.Merchant.SellAll, function()
		handlers.Sell(nil)
	end, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1) }, sellFrame)

	local buyList
	buyFrame, buyList = buildSection("Buy", Text.Merchant.Buy)
	buildGoods(buyList)

	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
	end
end

return MerchantPanel
