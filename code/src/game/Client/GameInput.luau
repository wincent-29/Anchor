--!strict
-- Input Main Game di luar kemudi kapal (Input Action System): Hotbar, pakai tool, makan, buka map.
-- Kemudi kapal memakai InputContext sendiri (ShipService) dengan prioritas lebih tinggi.
-- Hanya untuk aksi klien, jadi TIDAK ditaruh di bawah Player: server akan menerima input dari aksi yang tidak
-- dikenalnya (error "Unknown action nil").
-- Tombol layar disambungkan lewat GameInput.bindButton(action, button).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Activity = require(script.Parent.Activity)

local CONTEXT_NAME = "GameControls"
local SLOT_KEYS = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
}
local BINDINGS: { [string]: { Enum.KeyCode } } = {
	UseTool = { Enum.KeyCode.MouseLeftButton, Enum.KeyCode.ButtonR2 },
	Aim = { Enum.KeyCode.MouseRightButton, Enum.KeyCode.ButtonL1 }, -- tahan: membidik senjata api (AimController)
	Sprint = { Enum.KeyCode.LeftShift }, -- tahan (SprintController)
	ToggleSprint = { Enum.KeyCode.ButtonL3 },
	NextSlot = { Enum.KeyCode.DPadUp }, -- gamepad: berpindah slot
	Eat = { Enum.KeyCode.F, Enum.KeyCode.DPadDown },
	ToggleBag = { Enum.KeyCode.Q, Enum.KeyCode.DPadLeft },
	PlaceTreasure = { Enum.KeyCode.G, Enum.KeyCode.ButtonB },
	ToggleMap = { Enum.KeyCode.M, Enum.KeyCode.ButtonY },
	ShipWheel = { Enum.KeyCode.C, Enum.KeyCode.ButtonR3 }, -- tahan (ShipWheelController)
	LeaveCannon = { Enum.KeyCode.E, Enum.KeyCode.Space, Enum.KeyCode.ButtonB },
	ToggleDevPanel = { Enum.KeyCode.F2 }, -- hanya berfungsi di Studio (DevPanelController)
}

local GameInput = {}

local context = Instance.new("InputContext")
context.Name = CONTEXT_NAME

local function addAction(name: string, keys: { Enum.KeyCode })
	local action = Instance.new("InputAction")
	action.Name = name
	action.Type = Enum.InputActionType.Bool
	for index, keyCode in keys do
		local binding = Instance.new("InputBinding")
		binding.Name = `Key{index}`
		binding.KeyCode = keyCode
		binding.Parent = action
	end
	action.Parent = context
end

for name, keys in BINDINGS do
	addAction(name, keys)
end
for slot = 1, Config.Tools.HotbarSlots do
	addAction(`Slot{slot}`, { SLOT_KEYS[slot] })
end
local folder = Instance.new("Folder")
folder.Name = "Inputs"
context.Parent = folder
folder.Parent = ReplicatedStorage

function GameInput.onPressed(name: string, callback: () -> ())
	(context:FindFirstChild(name) :: InputAction).Pressed:Connect(function()
		-- Saat memegang kemudi, meriam, dst. hanya input aktivitas itu yang diteruskan.
		if Activity.allowsInput(name) then
			callback()
		end
	end)
end

function GameInput.onReleased(name: string, callback: () -> ())
	(context:FindFirstChild(name) :: InputAction).Released:Connect(callback)
end

function GameInput.isHeld(name: string): boolean
	return Activity.allowsInput(name) and (context:FindFirstChild(name) :: InputAction):GetState() == true
end

function GameInput.bindButton(name: string, button: GuiButton)
	local binding = Instance.new("InputBinding")
	binding.Name = "Button"
	binding.UIButton = button
	binding.Parent = context:FindFirstChild(name)
end

return GameInput
