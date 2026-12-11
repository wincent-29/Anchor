-- ARSIP lain-lain Place 2 prototipe. Referensi saja, jangan di-require.

-- ===== ServerScriptService.Cannon (Script) =====
-- (Di prototipe, script ini mengharapkan parent berisi ProximityPrompt "UseCannon" & BoolValue "OccupiedStatus".)
--[[
local pPrompt = script.Parent:WaitForChild("UseCannon")
local occupied = script.Parent:WaitForChild("OccupiedStatus")
local cannon = script.Parent.Parent

local useCannonRE = game.ReplicatedStorage.CannonRemote:FindFirstChild("UseCannon")

pPrompt.Triggered:Connect(function(player)
	if occupied.Value == true then
		return
	end
	occupied.Value = true
	--buat player gabisa gerak
	player.Character.Humanoid.WalkSpeed = 0
	--pindahin kamera, mulai ui
	useCannonRE:FireClient(player, cannon)
end)
]]

-- ===== Workspace.WaterBlock.Script =====
--[[
game.Workspace.Terrain:FillBlock(script.Parent.CFrame, script.Parent.Size, Enum.Material.Water)
wait(1)
script.Parent:Remove()
]]
-- WaterBlock di prototipe: Part pos (-453.5, 17.5, 278), size (975, 35, 2047).

-- ===== ServerScriptService.ServerInit (Script) =====
-- Players.PlayerAdded -> InventoryService.InitPlayer(player, "Repairman"); PlayerRemoving -> RemovePlayer.

-- ===== StarterPlayerScripts.InventoryController (LocalScript) =====
-- Mendengar ReplicatedStorage.Events.SyncInventory lalu print isi Bag / MaxCapacities (debug saja).

-- ===== StarterGui."catatan gui" (Script berisi catatan, bukan kode) =====
-- ScreenGui: IgnoreGuiInset = hilangkan batas atas GUI; ResetOnSpawn.
-- Posisi UDim2: offset = jarak piksel dari titik awal, scale = proporsi layar.
