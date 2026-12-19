--!strict
-- Pemanggil Remote "CombatAction" di klien.

local ActionClient = require(script.Parent.ActionClient)

return { request = ActionClient.new("CombatAction") }
