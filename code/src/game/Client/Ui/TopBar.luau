--!strict
-- Bar kecil di tengah atas: jumlah kru + Gold + kecepatan kapal dalam satu baris, dan peringatan di bawahnya.
-- Tiap controller mengisi bagiannya sendiri. GREYBOX (Design Backlog GM-01 & GM-03).
-- Kontrak UI final: ScreenGui "TopBar" > Frame "Container" > TextLabel "Label"; TextLabel "Warning".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)

local ORDER = { "Crew", "Gold", "Ship" }
local SEPARATOR = "   |   "

local TopBar = {}

local parts: { [string]: string } = {}
local label: TextLabel? = nil
local warning: TextLabel

local function build(): TextLabel
	local gui = Instance.new("ScreenGui")
	gui.Name = "TopBar"
	gui.ResetOnSpawn = false
	local container = Greybox.frame("Container", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 4),
		Size = UDim2.fromOffset(0, 26),
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundTransparency = 0.25,
	}, gui)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 12)
	padding.PaddingRight = UDim.new(0, 12)
	padding.Parent = container
	local newLabel = Greybox.label("Label", "", {
		Size = UDim2.fromScale(0, 1),
		AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false,
		TextSize = 15,
	}, container)
	warning = Greybox.label("Warning", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 34),
		Size = UDim2.fromOffset(420, 22),
		TextColor3 = Color3.fromRGB(255, 196, 110),
		TextStrokeTransparency = 0.4,
	}, gui)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return newLabel
end

-- `text` kosong = bagian itu disembunyikan.
function TopBar.set(part: string, text: string)
	label = label or build()
	if parts[part] == text then
		return
	end
	parts[part] = text
	local shown: { string } = {}
	for _, name in ORDER do
		if parts[name] and parts[name] ~= "" then
			table.insert(shown, parts[name])
		end
	end
	(label :: TextLabel).Text = table.concat(shown, SEPARATOR)
end

function TopBar.setWarning(text: string)
	label = label or build()
	warning.Text = text
end

return TopBar
