--!strict
-- Membuka panel Merchant otomatis saat pemain mendekat dan meneruskan transaksi ke server.
-- Ditutup manual = tidak terbuka lagi sampai pemain menjauh lalu kembali.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local MerchantPanel = require(script.Parent.Parent.Ui.MerchantPanel)
local Panels = require(script.Parent.Parent.Ui.Panels)

local MerchantConfig = Config.Merchant
local PANEL_NAME = "Merchant"

local player = Players.LocalPlayer

local MerchantController = {}

local active: Model? = nil
local dismissed: Model? = nil -- ditutup manual; ditunggu sampai pemain menjauh
local connection: RBXScriptConnection? = nil
local crewList: Instance

local function distanceTo(model: Model): number
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") or not model:IsDescendantOf(Workspace) then
		return math.huge
	end
	return (root.Position - model:GetPivot().Position).Magnitude
end

local function renderSell()
	if active then
		MerchantPanel.renderSell(crewList:GetChildren(), active:GetAttribute("ShipNear") == true)
	end
end

local function renderBuy()
	if active then
		MerchantPanel.renderBuy(active, (player:GetAttribute("Gold") or 0) :: number)
	end
end

local function close()
	if connection then
		connection:Disconnect()
		connection = nil
	end
	dismissed = active
	active = nil
	MerchantPanel.hide()
	Panels.closed(PANEL_NAME)
end

local function open(merchant: Model)
	active = merchant
	Panels.opened(PANEL_NAME, close)
	connection = merchant.AttributeChanged:Connect(function(name)
		if name == "ShipNear" then
			renderSell()
		else
			renderBuy()
		end
	end)
	MerchantPanel.show(merchant)
	renderSell()
	renderBuy()
end

local function update()
	if dismissed and distanceTo(dismissed) > MerchantConfig.CloseDistance then
		dismissed = nil
	end
	if active then
		if distanceTo(active) > MerchantConfig.CloseDistance then
			close()
		else
			local restockAt = (active:GetAttribute("RestockAt") or 0) :: number
			MerchantPanel.setRestock(restockAt - Workspace:GetServerTimeNow())
		end
		return
	end
	if not Panels.isFree() then
		return
	end
	for _, model in CollectionService:GetTagged("Merchant") do
		if model:IsA("Model") and model ~= dismissed and distanceTo(model) <= MerchantConfig.OpenDistance then
			open(model)
			return
		end
	end
end

function MerchantController:Start()
	crewList = ReplicatedStorage:WaitForChild("CrewTreasures")
	MerchantPanel.build({
		Close = close,
		Sell = function(entry)
			InventoryClient.request("SellTreasure", { Merchant = active, Entry = entry })
		end,
		Buy = function(goodId, amount)
			InventoryClient.request("BuyGood", { Merchant = active, Good = goodId, Amount = amount })
		end,
	})
	crewList.ChildAdded:Connect(renderSell)
	crewList.ChildRemoved:Connect(renderSell)
	Players.PlayerAdded:Connect(renderSell)
	Players.PlayerRemoving:Connect(function()
		task.defer(renderSell)
	end)
	player:GetAttributeChangedSignal("Gold"):Connect(renderBuy)
	RunService.Heartbeat:Connect(update)
end

return MerchantController
