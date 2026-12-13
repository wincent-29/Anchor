--!strict
-- Pemanggil Remote "InventoryAction" di klien; pesan error ditampilkan lewat Feed.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Text = require(script.Parent.Text)
local Feed = require(script.Parent.Ui.Feed)

local InventoryClient = {}

function InventoryClient.request(action: string, value: any?): boolean
	local ok, result = pcall(function()
		return Net.func("InventoryAction"):InvokeServer(action, value)
	end)
	if not ok or type(result) ~= "table" then
		return false
	end
	local message = result.Error and Text.Errors[result.Error]
	if message then
		Feed.push(message)
	end
	return result.Ok == true
end

return InventoryClient
