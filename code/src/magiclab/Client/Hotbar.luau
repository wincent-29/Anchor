--!strict
-- 5 tombol jurus di bawah layar (bisa disentuh) + keyboard 1-5 / gamepad, lewat Input Action System. Tampil saat tongkat dipegang.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)

local KEYS = {
	{ Enum.KeyCode.One, Enum.KeyCode.DPadLeft },
	{ Enum.KeyCode.Two, Enum.KeyCode.DPadUp },
	{ Enum.KeyCode.Three, Enum.KeyCode.DPadRight },
	{ Enum.KeyCode.Four, Enum.KeyCode.DPadDown },
	{ Enum.KeyCode.Five, Enum.KeyCode.ButtonY },
}
local BUTTERFLY, THUNDER = Color3.fromRGB(150, 20, 60), Color3.fromRGB(60, 70, 200)
local BUTTON_SIZE = UDim2.fromOffset(104, 58)

local Hotbar = {}
local readyAt: { [number]: number } = {}
local covers: { Frame } = {}

local function moveAt(index: number): any
	return (MagicConfig.Moves :: any)[MagicConfig.Order[index]]
end

function Hotbar.startCooldown(name: string)
	local index = table.find(MagicConfig.Order, name)
	if index then
		readyAt[index] = os.clock() + moveAt(index).Cooldown
	end
end

local function makeButton(index: number, parent: Instance): TextButton
	local button = Instance.new("TextButton")
	button.Name = MagicConfig.Order[index]
	button.LayoutOrder = index
	button.Size = BUTTON_SIZE
	button.BackgroundColor3 = if MagicConfig.Order[index] == "Sphere" then THUNDER else BUTTERFLY
	button.BackgroundTransparency = 0.15
	button.RichText = true
	button.Text = `<b>{index}</b>\n{moveAt(index).Title}`
	button.TextColor3 = Color3.new(1, 1, 1)
	button.TextSize = 13
	button.Font = Enum.Font.GothamMedium
	button.ClipsDescendants = true
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = button
	local cover = Instance.new("Frame")
	cover.Name = "Cooldown"
	cover.BackgroundColor3 = Color3.new(0, 0, 0)
	cover.BackgroundTransparency = 0.45
	cover.BorderSizePixel = 0
	cover.Size = UDim2.fromScale(0, 1)
	cover.Parent = button
	covers[index] = cover
	button.Parent = parent
	return button
end

function Hotbar.start(onCast: (number) -> ())
	local player = Players.LocalPlayer
	task.spawn(function() -- tombol angka dipakai jurus, jadi Backpack bawaan dimatikan
		local done = false
		while not done do
			done = pcall(function()
				StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)
			end)
			task.wait(0.2)
		end
	end)

	local gui = Instance.new("ScreenGui")
	gui.Name = "MagicHotbar"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 10
	local bar = Instance.new("Frame")
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.new(0.5, 0, 1, -14)
	bar.Size = UDim2.fromOffset(560, 58)
	bar.BackgroundTransparency = 1
	bar.Parent = gui
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Padding = UDim.new(0, 8)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = bar

	local context = Instance.new("InputContext")
	context.Name = "MagicControls"
	for index in MagicConfig.Order do
		local action = Instance.new("InputAction")
		action.Name = `Cast{index}`
		action.Type = Enum.InputActionType.Bool
		for _, keyCode in KEYS[index] do
			local binding = Instance.new("InputBinding")
			binding.KeyCode = keyCode
			binding.Parent = action
		end
		local touch = Instance.new("InputBinding")
		touch.UIButton = makeButton(index, bar)
		touch.Parent = action
		action.Pressed:Connect(function()
			onCast(index)
		end)
		action.Parent = context
	end
	context.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")

	RunService.Heartbeat:Connect(function()
		local character = player.Character
		local tool = character and character:FindFirstChildOfClass("Tool")
		local holding = tool ~= nil and CollectionService:HasTag(tool, MagicConfig.ToolTag)
		if gui.Enabled ~= holding then
			gui.Enabled, context.Enabled = holding, holding
		end
		for index, cover in covers do
			local left = (readyAt[index] or 0) - os.clock()
			cover.Size = UDim2.fromScale(math.clamp(left / moveAt(index).Cooldown, 0, 1), 1)
		end
	end)
end

return Hotbar
