--!strict
-- Pemanggil RemoteFunction aksi pemain: balasan { Ok, Error? }; pesan error dari Text.Errors tampil lewat Feed.
--   local request = ActionClient.new("CombatAction");  request("Fire", value) -> berhasil?

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Text = require(script.Parent.Text)
local Feed = require(script.Parent.Ui.Feed)

local ActionClient = {}

function ActionClient.new(remoteName: string): (action: string, value: any?) -> boolean
	return function(action: string, value: any?): boolean
		local ok, result = pcall(function()
			return Net.func(remoteName):InvokeServer(action, value)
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
end

return ActionClient
