--!strict
-- Tampilan panel Merchant: kiri = jual Treasure, kanan = beli barang. Tidak menyimpan logika transaksi.
-- Kontrak UI: ScreenGui "MerchantPanel" > Frame "SellTemplate" (ImageButton "SellButton") & "BuyTemplate" (ImageButton
--   "BuyButton", disalin per jumlah), keduanya "Icon", "ItemName", "Detail"; Frame "Panel" > ImageLabel "Title",
--   ImageButton "CloseButton", Frame "Divider", Frame "Sell" ("Title", "List", "Note", "SellAllButton"), Frame "Buy"
--   ("Title", "List", "Gold", "Restock").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local TradeMath = require(ReplicatedStorage.GameShared.TradeMath)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Hud)
local Icons = require(script.Parent.Icons)

local MerchantConfig = Config.Merchant

local BUY_STEP = 56 -- piksel dari tombol beli ke tombol beli
local ROW_MARGIN = 6

export type Callbacks = {
	Close: () -> (),
	Sell: (entry: Instance?) -> (), -- nil = semua
	Buy: (goodId: string, amount: number) -> (),
}
type GoodRow = { Row: any, Buttons: { ImageButton } }

local MerchantPanel = {}

local gui: any
local panel: any
local sellRows: { any } = {}
local goodRows: { [string]: GoodRow } = {}
local callbacks: Callbacks

-- ===== Isi panel =====

local function detailOf(gold: number, playerCount: number): string
	return if playerCount > 1
		then Text.Merchant.TreasureSplit:format(gold, TradeMath.share(gold, playerCount))
		else Text.Merchant.Treasure:format(gold)
end

-- `entries` = isi ReplicatedStorage.CrewTreasures; `canSell` = peti itu bisa dijual di sini sekarang.
function MerchantPanel.renderSell(entries: { Instance }, canSell: (entry: Instance) -> boolean)
	local playerCount = #Players:GetPlayers()
	for _, row in sellRows do
		row:Destroy()
	end
	table.clear(sellRows)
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
		local row = Hud.clone(gui.SellTemplate, "Treasure", panel.Sell.List)
		row.LayoutOrder = index
		row.ItemName.Text = if carried then Text.Merchant.Carried:format(info.DisplayName) else info.DisplayName
		row.Detail.Text = detailOf(info.Gold, playerCount)
		Hud.setText(row.SellButton, Text.Merchant.SellOne)
		Hud.setEnabled(row.SellButton, enabled)
		Hud.onClick(row.SellButton, function()
			callbacks.Sell(entry)
		end)
		table.insert(sellRows, row)
	end
	panel.Sell.Note.Text = if #entries == 0
		then Text.Merchant.NoTreasure
		elseif waitingShip then Text.Merchant.ShipAway
		else ""
	Hud.setEnabled(panel.Sell.SellAllButton, sellable)
end

-- Baris barang tidak dibangun ulang, supaya klik tidak hilang saat pemain lain ikut membeli.
function MerchantPanel.renderBuy(merchant: Instance, gold: number)
	local merchantId = merchant:GetAttribute("MerchantId") :: string
	Hud.setText(panel.Title, MerchantConfig.Merchants[merchantId].DisplayName:upper())
	Hud.setText(panel.Buy.Gold, tostring(gold))
	for goodId, good in goodRows do
		local stock = merchant:GetAttribute(`Stock_{goodId}`) :: number?
		good.Row.Visible = stock ~= nil
		if stock then
			local price = TradeMath.price(merchantId, goodId)
			good.Row.Detail.Text = if stock > 0
				then Text.Merchant.Good:format(price, stock)
				else Text.Merchant.GoodSoldOut
			for _, button in good.Buttons do
				Hud.setEnabled(button, stock > 0 and gold >= price)
			end
		end
	end
end

function MerchantPanel.setRestock(seconds: number)
	local left = math.max(math.ceil(seconds), 0)
	panel.Buy.Restock.Text = Text.Merchant.Restock:format(left // 60, left % 60)
end

-- Pedagang yang tidak membeli Treasure memakai susunan "Single" (satu kolom).
function MerchantPanel.show(merchant: Instance)
	local info = MerchantConfig.Merchants[merchant:GetAttribute("MerchantId") :: string]
	local variant = if info.BuysTreasure then nil else "Single"
	panel.Sell.Visible = info.BuysTreasure
	panel.Divider.Visible = info.BuysTreasure
	Hud.variant(panel, variant)
	Hud.variant(panel.Buy, variant)
	panel.Visible = true
end

function MerchantPanel.hide()
	panel.Visible = false
end

-- ===== Menyambung UI =====

local function buildGoods()
	local amounts = MerchantConfig.BuyAmounts
	for index, goodId in MerchantConfig.GoodsOrder do
		local info = MerchantConfig.Goods[goodId]
		local row = Hud.clone(gui.BuyTemplate, goodId, panel.Buy.List)
		row.LayoutOrder = index
		row.Icon.Image = Icons.image(info.Item)
		row.ItemName.Text = info.DisplayName
		local buttons: { ImageButton } = {}
		for order, amount in amounts do
			local button = Hud.clone(row.BuyButton, `Buy{amount}`, row)
			button.Position = UDim2.new(1, -ROW_MARGIN - (#amounts - order + 1) * BUY_STEP, 0, button.Position.Y.Offset)
			Hud.setText(button, Text.Merchant.BuyAmount:format(amount))
			Hud.onClick(button, function()
				callbacks.Buy(goodId, amount)
			end)
			table.insert(buttons, button)
		end
		row.BuyButton:Destroy()
		goodRows[goodId] = { Row = row, Buttons = buttons }
	end
end

function MerchantPanel.build(handlers: Callbacks)
	callbacks = handlers
	gui = Hud.screen("MerchantPanel")
	panel = Hud.find(gui, "Panel")
	panel.Sell.Title.Text = Text.Merchant.Sell
	panel.Buy.Title.Text = Text.Merchant.Buy
	Hud.setText(panel.Sell.SellAllButton, Text.Merchant.SellAll)
	Hud.onClick(panel.Sell.SellAllButton, function()
		handlers.Sell(nil)
	end)
	Hud.onClick(panel.CloseButton, handlers.Close)
	buildGoods()
end

return MerchantPanel
