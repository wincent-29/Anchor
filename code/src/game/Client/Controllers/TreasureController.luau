--!strict
-- Klien peta harta: tombol "Dig" saat memegang Shovel di dekat tanda X, tombol "Place" saat membawa Treasure,
-- percikan tanah, dan pesan temuan.
-- Kontrak UI: ScreenGui "DigHud" > ImageButton "DigButton", "PlaceButton".

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local Net = require(ReplicatedStorage.Shared.Net)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local GameInput = require(script.Parent.Parent.GameInput)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)
local CarryPreviewController = require(script.Parent.CarryPreviewController)

local FOUND_COLOR = Color3.fromRGB(255, 214, 110)
local DIRT_COLOR = Color3.fromRGB(150, 115, 75)
local DIRT_BURST = 14 -- partikel per galian; bertambah seiring kemajuan

local player = Players.LocalPlayer

local TreasureController = {}

local button: ImageButton
local placeButton: ImageButton
local effectPart: Part
local dirt: ParticleEmitter
local activeMark: Instance? = nil
local lastSwing = 0

local function equippedShovel(): any?
	local tool = EquippedTool.info(player)
	return if tool and tool.Kind == "Shovel" then tool else nil
end

local function findMark(): Instance?
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") or not equippedShovel() then
		return nil
	end
	for _, mark in CollectionService:GetTagged("TreasureMark") do
		if mark:IsA("Model") then
			if (mark:GetPivot().Position - root.Position).Magnitude <= Config.Treasure.Dig.Distance then
				return mark
			end
		end
	end
	return nil
end

local function dig()
	local tool = equippedShovel()
	local now = os.clock()
	if not tool or not activeMark or now - lastSwing < tool.UseCooldown then
		return
	end
	lastSwing = now
	InventoryClient.request("UseTool")
end

local function update()
	activeMark = findMark()
	button.Visible = activeMark ~= nil
	placeButton.Visible = player:GetAttribute("Carrying") ~= nil
	Hud.setEnabled(placeButton, CarryPreviewController.CanPlace)
	local keyboard = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	Hud.setText(placeButton, if keyboard then Text.PlaceKey else Text.Place)
	if activeMark then
		local progress = activeMark:GetAttribute("Progress") or 0
		Hud.setText(button, Text.Dig:format(progress, activeMark:GetAttribute("Required") or 0))
	end
end

local function onNotify(data: any)
	if data.Type == "MapFound" then
		local text = if data.Count > 1
			then Text.Feed.MapFoundMany:format(data.Finder, data.Count)
			else Text.Feed.MapFound:format(data.Finder)
		Feed.push(text, FOUND_COLOR)
	elseif data.Type == "ChestFound" then
		Feed.push(Text.Feed.ChestFound:format(data.Finder), FOUND_COLOR)
	elseif data.Type == "TreasureSecured" then
		local info = Config.Treasure.Treasures[data.TreasureId]
		Feed.push(Text.Feed.TreasureSecured:format(info.DisplayName, info.Gold), FOUND_COLOR)
	elseif data.Type == "Dig" then
		effectPart.Position = data.Position
		dirt:Emit(math.ceil(DIRT_BURST * (1 + data.Ratio)))
		if button.Visible then
			HudMotion.pop(button)
		end
	end
end

local function buildEffect()
	effectPart = Instance.new("Part")
	effectPart.Name = "DigEffect"
	effectPart.Anchored = true
	effectPart.CanCollide = false
	effectPart.CanQuery = false
	effectPart.CanTouch = false
	effectPart.Transparency = 1
	effectPart.Size = Vector3.new(3, 0.2, 3)
	dirt = Instance.new("ParticleEmitter")
	dirt.Enabled = false
	dirt.Color = ColorSequence.new(DIRT_COLOR)
	dirt.Size = NumberSequence.new(0.9, 0.2)
	dirt.Lifetime = NumberRange.new(0.4, 0.8)
	dirt.Speed = NumberRange.new(10, 18)
	dirt.SpreadAngle = Vector2.new(35, 35)
	dirt.Acceleration = Vector3.new(0, -50, 0)
	dirt.Parent = effectPart
	effectPart.Parent = Workspace
end

function TreasureController:Start()
	buildEffect()
	local gui = Hud.screen("DigHud")
	button = Hud.find(gui, "DigButton")
	placeButton = Hud.find(gui, "PlaceButton")
	Hud.bindPress(button)
	Hud.bindPress(placeButton)

	GameInput.bindButton("UseTool", button)
	GameInput.onPressed("UseTool", dig)
	GameInput.bindButton("PlaceCarried", placeButton)
	GameInput.onPressed("PlaceCarried", function()
		if player:GetAttribute("Carrying") then
			InventoryClient.request("PlaceCarried")
		end
	end)
	Net.event("GameNotify").OnClientEvent:Connect(onNotify)
	RunService.Heartbeat:Connect(update)
end

return TreasureController
