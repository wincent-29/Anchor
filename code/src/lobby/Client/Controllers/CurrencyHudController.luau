--!strict
-- GREYBOX HUD mata uang (Design Backlog LB-05). Hanya tampilan; nilai datang dari server via ProfileChanged.
-- Kontrak untuk aset final (Figma): ScreenGui "CurrencyHud" > Frame "Container" > TextLabel "PearlLabel" & "BlackPearlLabel".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local CurrencyHudController = {}

local labels: { [Types.CurrencyName]: TextLabel } = {}

local DISPLAY_NAMES: { [Types.CurrencyName]: string } = {
	Pearl = "Pearl",
	BlackPearl = "Black Pearl",
}

local function makeLabel(name: string, order: number, parent: Instance): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = name
	label.LayoutOrder = order
	label.Size = UDim2.fromOffset(180, 36)
	label.BackgroundColor3 = Color3.fromRGB(60, 60, 60)
	label.BackgroundTransparency = 0.2
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextScaled = true
	label.Font = Enum.Font.GothamBold
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.Text = "..."

	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 10)
	padding.PaddingTop = UDim.new(0, 4)
	padding.PaddingBottom = UDim.new(0, 4)
	padding.Parent = label

	label.Parent = parent
	return label
end

local function buildGui(): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = "CurrencyHud"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = false

	local container = Instance.new("Frame")
	container.Name = "Container"
	container.AnchorPoint = Vector2.new(0, 0)
	container.Position = UDim2.fromOffset(12, 12)
	container.Size = UDim2.fromOffset(180, 80)
	container.BackgroundTransparency = 1
	container.Parent = gui

	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = container

	labels.Pearl = makeLabel("PearlLabel", 1, container)
	labels.BlackPearl = makeLabel("BlackPearlLabel", 2, container)
	return gui
end

local function render(profile: Types.PlayerProfile)
	for currency, label in labels do
		local amount = profile.Currencies[currency] or 0
		label.Text = `{DISPLAY_NAMES[currency]}: {amount}`
	end
end

function CurrencyHudController:Start()
	local gui = buildGui()
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	Net.event("ProfileChanged").OnClientEvent:Connect(render)
end

return CurrencyHudController
