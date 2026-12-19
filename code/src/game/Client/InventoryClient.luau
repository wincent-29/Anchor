--!strict
-- Pemanggil Remote "InventoryAction" di klien.

local ActionClient = require(script.Parent.ActionClient)

return { request = ActionClient.new("InventoryAction") }
