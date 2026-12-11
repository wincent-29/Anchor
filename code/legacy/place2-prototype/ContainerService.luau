-- ARSIP (ServerScriptService.ContainerService, Place 2 prototipe). Referensi saja, jangan di-require.
local CollectionService = game:GetService("CollectionService")
local ServerScriptService = game:GetService("ServerScriptService")
local InventoryService = require(ServerScriptService.InventoryService)

local ContainerService = {}

-- Tabel untuk menyimpan isi masing-masing barrel di map: [Instance] = { Bag = { ... } }
ContainerService.Containers = {}

-- Fungsi untuk menginisialisasi barrel baru (Di sinilah nanti kita pasang sistem RANDOM LOOT)
function ContainerService.InitializeBarrel(barrelInstance)
	-- 1. Siapkan ProximityPrompt jika belum ada
	local prompt = barrelInstance:FindFirstChildOfClass("ProximityPrompt")
	if not prompt then
		prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Take All"
		prompt.ObjectText = "Loot Barrel"
		prompt.HoldDuration = 0.5
		prompt.Parent = barrelInstance
	end

	-- 2. Set data awal barrel (Untuk tes: 2 Wood, 1 Food)
	ContainerService.Containers[barrelInstance] = {
		Bag = {
			Wood = 2,
			Food = 1,
		},
	}

	-- 3. Listener saat Player menahan tombol pada ProximityPrompt
	prompt.Triggered:Connect(function(player)
		ContainerService.TakeAll(player, barrelInstance)
	end)
end

-- Fungsi "Take All"
function ContainerService.TakeAll(player, barrelInstance)
	local containerData = ContainerService.Containers[barrelInstance]
	local playerData = InventoryService.PlayerData[player]
	if not containerData or not playerData then
		return
	end

	local takenSomething = false
	for itemName, amountInBarrel in pairs(containerData.Bag) do
		if amountInBarrel > 0 then
			local maxCap = InventoryService.GetPlayerMaxCapacity(player, itemName)
			local transferAmount =
				InventoryService.TransferItem(containerData.Bag, playerData.Bag, itemName, amountInBarrel, maxCap)
			if transferAmount > 0 then
				takenSomething = true
			end
		end
	end

	if takenSomething then
		InventoryService.SyncPlayerInventory(player)
	end
end

for _, barrel in ipairs(CollectionService:GetTagged("LootBarrel")) do
	ContainerService.InitializeBarrel(barrel)
end
CollectionService:GetInstanceAddedSignal("LootBarrel"):Connect(function(barrel)
	ContainerService.InitializeBarrel(barrel)
end)
CollectionService:GetInstanceRemovedSignal("LootBarrel"):Connect(function(barrel)
	ContainerService.Containers[barrel] = nil
end)

return ContainerService
