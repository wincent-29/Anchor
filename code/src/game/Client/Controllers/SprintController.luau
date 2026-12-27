--!strict
-- Klien lari: meneruskan tombol ke SprintSimulation, FOV yang melebar, dan tombol "Run" untuk HP. Angka: Config.Movement.
-- Kontrak UI: ScreenGui "SprintHud" > ImageButton "SprintButton" (hanya layar sentuh, nyala/mati).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local ShiftLockKey = require(ReplicatedStorage.Shared.Utils.ShiftLockKey)
local SprintSimulation = require(ReplicatedStorage.GameShared.SprintSimulation)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)
local Fov = require(script.Parent.Parent.Vfx.Fov)

local SprintConfig = Config.Movement.Sprint
local player = Players.LocalPlayer

local SprintController = {}

local button: ImageButton
local binding: InputBinding? = nil
local toggled = false -- L3 / tombol HP

local function step()
	local _, humanoid = LocalCharacter.alive()
	local free = humanoid ~= nil and Activity.current() == nil
	-- Berhenti berjalan mematikan lari yang dinyalakan L3 / tombol, supaya tidak tiba-tiba berlari lagi.
	if not humanoid or not free or humanoid.MoveDirection.Magnitude == 0 then
		toggled = false
	end
	if binding then
		binding:Fire(free and (toggled or GameInput.isHeld("Sprint")))
	end
	local blend = if humanoid then (humanoid:GetAttribute("SprintBlend") or 0) :: number else 0
	Fov.set("Sprint", SprintConfig.ExtraFieldOfView * blend, SprintConfig.FieldOfViewSpeed)

	button.Visible = free and UserInputService.PreferredInput == Enum.PreferredInput.Touch
	Hud.setText(button, if toggled then Text.Movement.Walk else Text.Movement.Run)
	Hud.setSelected(button, toggled)
end

local function toggle()
	toggled = not toggled
end

function SprintController:Start()
	SprintSimulation.initialize()
	GameInput.onPressed("ToggleSprint", toggle)
	button = Hud.find(Hud.screen("SprintHud"), "SprintButton")
	Hud.bindPress(button)
	button.Activated:Connect(toggle)

	task.spawn(ShiftLockKey.set, SprintConfig.ShiftLockKeys)
	task.spawn(function()
		local context = player:WaitForChild(SprintSimulation.Name, 30)
		local action = context and context:WaitForChild(SprintSimulation.ActionName, 10)
		binding = action and action:WaitForChild("Client", 10) :: InputBinding?
	end)
	RunService.PreRender:Connect(step)
end

return SprintController
