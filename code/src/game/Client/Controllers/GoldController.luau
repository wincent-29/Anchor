--!strict
-- Gold milik sendiri di bar atas + pesan jual, beli, dan kiriman Gold dari teman kru.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local TopBar = require(script.Parent.Parent.Ui.TopBar)

local GAIN_COLOR = Color3.fromRGB(255, 214, 110)

local player = Players.LocalPlayer

local GoldController = {}

local MESSAGES: { [string]: (data: any) -> string } = {
	TreasureSold = function(data)
		if data.Count == 1 then
			return Text.Feed.TreasureSoldOne:format(data.Seller, data.Share)
		end
		return Text.Feed.TreasureSold:format(data.Seller, data.Count, data.Share)
	end,
	GoodBought = function(data)
		return Text.Feed.GoodBought:format(data.Amount, Config.Merchant.Goods[data.Good].DisplayName, data.Cost)
	end,
	GoldReceived = function(data)
		return Text.Feed.GoldReceived:format(data.From, data.Amount)
	end,
}

local function render()
	TopBar.set("Gold", tostring(FreeResources.inPurse(player)))
end

function GoldController:Start()
	player:GetAttributeChangedSignal("Gold"):Connect(render)
	player:GetAttributeChangedSignal(FreeResources.Attribute):Connect(render)
	render()
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		local message = MESSAGES[data.Type]
		if message then
			Feed.push(message(data), GAIN_COLOR)
		end
	end)
end

return GoldController
