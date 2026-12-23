--!strict
-- Memindahkan tombol Shift Lock bawaan Roblox, karena Shift dipakai lari. Klien saja; menunggu PlayerModule siap.
--   ShiftLockKey.set("LeftControl,RightControl")     1 atau 2 tombol

local Players = game:GetService("Players")

local WAIT = 10 -- dtk
local BINDINGS = { "KeyboardPrimaryBinding", "KeyboardSecondaryBinding" }

local ShiftLockKey = {}

local function rebind(action: Instance, keys: { string })
	for index, name in BINDINGS do
		local binding = action:WaitForChild(name, WAIT)
		if binding and binding:IsA("InputBinding") then
			binding.KeyCode = if keys[index] then (Enum.KeyCode :: any)[keys[index]] else Enum.KeyCode.None
		end
	end
end

-- PlayerModule versi Server Authority: InputAction di bawah Player. Versi lama: StringValue "BoundKeys".
function ShiftLockKey.set(keys: string)
	local player = Players.LocalPlayer
	local scripts = player:WaitForChild("PlayerScripts")
	local deadline = os.clock() + WAIT
	local playerModule: Instance?, action: Instance? = nil, nil
	repeat
		playerModule = scripts:FindFirstChild("PlayerModule")
		local contexts = player:FindFirstChild("InputContexts")
			or (playerModule and playerModule:FindFirstChild("InputContexts"))
		action = contexts and contexts:FindFirstChild("MouseLockSwitchAction", true)
		if not action then
			task.wait(0.1)
		end
	until action or playerModule or os.clock() > deadline
	if action then
		rebind(action, keys:split(","))
		return
	end
	local cameraModule = playerModule and playerModule:WaitForChild("CameraModule", WAIT)
	local controller = cameraModule and cameraModule:WaitForChild("MouseLockController", WAIT)
	if not controller then
		warn("[Sprint] MouseLockController tidak ditemukan; Shift Lock tetap di Shift")
		return
	end
	local bound = controller:FindFirstChild("BoundKeys")
	if not bound then
		bound = Instance.new("StringValue")
		bound.Name = "BoundKeys"
		bound.Parent = controller
	end
	(bound :: StringValue).Value = keys
end

return ShiftLockKey
