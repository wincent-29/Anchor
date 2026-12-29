--!strict
-- HP pemain sendiri di kiri bawah (menggantikan bar bawaan Roblox) dan tombol makan cepat.
-- Kontrak UI: ScreenGui "PlayerHud" > Frame "PlayerHealth" (Frame "Health", TextLabel "Amount"), ImageButton "FoodButton"
--   (TextLabel "Count").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local Config = require(ReplicatedStorage.Shared.Config)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)

local HealthConfig = Config.GameHud.PlayerHealth
local FOOD = "Food"

local player = Players.LocalPlayer

local PlayerHealthController = {}

local bar: any
local foodButton: any
local shownHealth = -1
local shownMax = -1
local nextPulse = 0

local function renderHealth()
	local humanoid = LocalCharacter.humanoid()
	local health = if humanoid then math.max(math.ceil(humanoid.Health), 0) else 0
	local maxHealth = if humanoid then math.max(math.ceil(humanoid.MaxHealth), 1) else math.max(shownMax, 1)
	if health ~= shownHealth or maxHealth ~= shownMax then
		if health < shownHealth then
			HudMotion.pop(bar)
		end
		shownHealth, shownMax = health, maxHealth
		Hud.setBar(bar.Health, health / maxHealth)
		bar.Amount.Text = Text.Health:format(health, maxHealth)
	end
	if health > 0 and health / maxHealth < HealthConfig.LowRatio and os.clock() >= nextPulse then
		nextPulse = os.clock() + HealthConfig.PulseSeconds
		HudMotion.pop(bar, HealthConfig.PulsePop)
	end
end

-- Di HP tidak ditampilkan (tempatnya dipakai Hotbar); makan lewat Backpack.
local function renderFood()
	local count = FreeResources.inBag(player, FOOD)
	foodButton.Count.Text = tostring(count)
	foodButton.Visible = count > 0 and not Hud.isCompact() and Activity.current() == nil
end

function PlayerHealthController:Start()
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
	StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) -- jumlah kru sudah ada di bar atas
	local gui = Hud.screen("PlayerHud")
	bar = Hud.find(gui, "PlayerHealth")
	foodButton = Hud.find(gui, "FoodButton")
	HudMotion.bindButton(foodButton)
	GameInput.bindButton("Eat", foodButton)
	player:GetAttributeChangedSignal(`Bag_{FOOD}`):Connect(renderFood)
	player:GetAttributeChangedSignal(FreeResources.Attribute):Connect(renderFood)
	Activity.Changed:Connect(renderFood)
	Hud.Changed:Connect(renderFood)
	renderFood()
	RunService.Heartbeat:Connect(renderHealth)
end

return PlayerHealthController
