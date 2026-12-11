-- ARSIP (ServerScriptService.InventoryService, Place 2 prototipe). Referensi saja, jangan di-require.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ItemConfig = require(ReplicatedStorage.itemconfig)

-- Referensi RemoteEvent
local EventsFolder = ReplicatedStorage:WaitForChild("Events")
local SyncInventoryEvent = EventsFolder:WaitForChild("SyncInventory")

local InventoryService = {}

InventoryService.PlayerData = {} --role, bag[]

-- Fungsi Sinkronisasi: Kirim data Bag dan MaxCapacity pemain saat ini ke Client
function InventoryService.SyncPlayerInventory(player)
	local data = InventoryService.PlayerData[player]
	if data == nil then
		return
	end

	-- Susun kapasitas maksimal per item agar Client tidak perlu menghitung ulang role bonus
	local maxCapacities = {}
	for itemName, _ in pairs(data.Bag) do
		maxCapacities[itemName] = InventoryService.GetPlayerMaxCapacity(player, itemName)
	end

	local payload = {
		Role = data.Role,
		Bag = data.Bag,
		MaxCapacities = maxCapacities,
	}

	-- Kirim hanya ke pemain pemilik data
	SyncInventoryEvent:FireClient(player, payload)
end

-- 1. Inisialisasi Data Saat Player Masuk
function InventoryService.InitPlayer(player, role)
	local selectedRole = "Default"
	if role ~= nil then
		selectedRole = role
	end

	InventoryService.PlayerData[player] = {
		Role = selectedRole,
		Bag = {
			Wood = 0,
			Food = 0,
			Cannonball = 0,
			FlintlockAmmo = 0,
		},
	}

	print("[Data] Profil inventory " .. player.Name .. " (" .. selectedRole .. ") berhasil dibuat.")
	-- Otomatis kirim data awal ke client begitu data siap
	InventoryService.SyncPlayerInventory(player)
end

-- 2. Hapus Data Saat Player Keluar
function InventoryService.RemovePlayer(player)
	InventoryService.PlayerData[player] = nil
end

-- 3. Cek Batas Maksimal Tas Player (Termasuk Bonus Role)
function InventoryService.GetPlayerMaxCapacity(player, itemName)
	local data = InventoryService.PlayerData[player]
	if data == nil then
		return 0
	end

	local baseMax = 0
	if ItemConfig.PlayerMaxStacks[itemName] ~= nil then
		baseMax = ItemConfig.PlayerMaxStacks[itemName]
	end

	local roleBonus = 0
	local playerRole = data.Role
	local roleTable = ItemConfig.RoleBonuses[playerRole]

	if roleTable ~= nil then
		if roleTable[itemName] ~= nil then
			roleBonus = roleTable[itemName]
		end
	end

	return baseMax + roleBonus
end

-- 4. FUNGSI UTAMA: Transfer Item (Universal)
function InventoryService.TransferItem(sourceBag, targetBag, itemName, requestedAmount, targetMaxCap)
	local availableInSource = 0
	if sourceBag[itemName] ~= nil then
		availableInSource = sourceBag[itemName]
	end

	local currentInTarget = 0
	if targetBag[itemName] ~= nil then
		currentInTarget = targetBag[itemName]
	end

	local spaceInTarget = targetMaxCap - currentInTarget
	if spaceInTarget <= 0 then
		return 0
	end

	local amountToMove = math.min(requestedAmount, availableInSource, spaceInTarget)
	if amountToMove <= 0 then
		return 0
	end

	sourceBag[itemName] = sourceBag[itemName] - amountToMove
	targetBag[itemName] = currentInTarget + amountToMove

	return amountToMove
end

return InventoryService
