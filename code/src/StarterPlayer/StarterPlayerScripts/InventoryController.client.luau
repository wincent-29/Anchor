-- StarterPlayer/StarterPlayerScripts/InventoryController.client.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local EventsFolder = ReplicatedStorage:WaitForChild("Events")
local SyncInventoryEvent = EventsFolder:WaitForChild("SyncInventory")

local ClientInventory = { --initial
	Role = "Default",
	Bag = {},
	MaxCapacities = {},
}

-- Menerima pembaruan data dari Server
SyncInventoryEvent.OnClientEvent:Connect(function(payload) --line 12 dari InventoryService.luau
	ClientInventory.Role = payload.Role
	ClientInventory.Bag = payload.Bag
	ClientInventory.MaxCapacities = payload.MaxCapacities

	print("--- [CLIENT] INVENTORY TERSINKRONISASI ---")
	print("Role Pemain: " .. tostring(ClientInventory.Role))
	for itemName, amount in pairs(ClientInventory.Bag) do
		local maxCap = ClientInventory.MaxCapacities[itemName] or 0
		print(string.format("- %s: %d / %d", itemName, amount, maxCap))
	end
	print("-----------------------------------------")
end)
