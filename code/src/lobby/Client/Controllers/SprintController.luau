--!strict
-- Sprint Lobby (Design Backlog LB-20). Angka: LobbyConfig.Sprint.
-- PC: tahan Shift kiri. Gamepad: tekan L3 (nyala/mati). HP: tombol SprintButton (nyala/mati).
-- Kecepatan diubah di klien saja: karakter Lobby dikendalikan klien (bukan Server Authority) dan di Lobby
-- tidak ada untungnya curang soal kecepatan, jadi server tidak memvalidasi.
-- TAMPILAN TIDAK DIBANGUN DI SINI: tombol dirakit code/assets/ui/builders/SprintButton.luau. Kontrak nama:
--   ScreenGui "LobbyHud" > Frame "SprintControl" > ImageButton "SprintButton" > Frame "Medallion"
--     (ImageLabel "Art"), TextLabel "Label"; ImageLabel "ActiveGlow" (tampil saat lari)
-- Tombol hanya tampil saat PreferredInput = Touch dan diletakkan di kiri tombol Jump bawaan Roblox.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)

local SprintConfig = Config.Lobby.Sprint
local localPlayer = Players.LocalPlayer

local CONTEXT_NAME = "LobbySprint"
local HOLD_KEYS = { Enum.KeyCode.LeftShift }
local TOGGLE_KEYS = { Enum.KeyCode.ButtonL3 }

local SprintController = {}

local holding = false -- Shift sedang ditahan
local toggled = false -- dinyalakan lewat L3 / tombol HP
local fovTween: Tween? = nil
local fovGoal: number? = nil
local activeGlow: GuiObject? = nil

local function humanoid(): Humanoid?
	local character = localPlayer.Character
	return character and character:FindFirstChildOfClass("Humanoid")
end

local function isSprinting(): boolean
	return holding or toggled
end

-- FOV hanya diatur saat kamera milik pemain (panggung Shop memakai kamera Scriptable sendiri).
local function updateFov()
	local camera = Workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		if fovTween then
			fovTween:Cancel()
			fovTween = nil
		end
		return
	end
	local current = humanoid()
	local moving = current ~= nil and current.MoveDirection.Magnitude > 0
	local goal = if isSprinting() and moving then SprintConfig.SprintFieldOfView else SprintConfig.FieldOfView
	if goal == fovGoal and camera.FieldOfView == goal then
		return
	end
	fovGoal = goal
	if fovTween then
		fovTween:Cancel()
	end
	fovTween = TweenService:Create(
		camera,
		TweenInfo.new(SprintConfig.FovTweenTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ FieldOfView = goal }
	)
	fovTween:Play()
end

local function apply()
	local current = humanoid()
	if current then
		current.WalkSpeed = if isSprinting() then SprintConfig.Speed else StarterPlayer.CharacterWalkSpeed
	end
	if activeGlow then
		activeGlow.Visible = toggled
	end
	updateFov()
end

local function setToggled(value: boolean)
	toggled = value
	apply()
end

-- ===== Input (Input Action System) =====

local function addAction(context: InputContext, name: string, keys: { Enum.KeyCode }): InputAction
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
	return action
end

-- Klien saja; ditaruh di ReplicatedStorage.Inputs seperti GameInput Main Game.
local function createInputs()
	local folder = ReplicatedStorage:FindFirstChild("Inputs")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "Inputs"
		folder.Parent = ReplicatedStorage
	end
	local context = Instance.new("InputContext")
	context.Name = CONTEXT_NAME
	local hold = addAction(context, "SprintHold", HOLD_KEYS)
	local toggle = addAction(context, "SprintToggle", TOGGLE_KEYS)
	context.Parent = folder

	hold.StateChanged:Connect(function(state: any)
		holding = state == true
		apply()
	end)
	toggle.Pressed:Connect(function()
		setToggled(not toggled)
	end)
end

-- Shift dipakai lari, jadi tombol Shift Lock bawaan dipindah (PlayerModule membaca StringValue "BoundKeys").
local function moveShiftLock()
	local playerScripts = localPlayer:WaitForChild("PlayerScripts")
	local playerModule = playerScripts:WaitForChild("PlayerModule", 10)
	local cameraModule = playerModule and playerModule:WaitForChild("CameraModule", 10)
	local controller = cameraModule and cameraModule:WaitForChild("MouseLockController", 10)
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
	(bound :: StringValue).Value = SprintConfig.ShiftLockKeys
end

-- ===== Tombol HP =====

-- Letakkan tombol tepat di kiri tombol Jump bawaan (ukurannya berbeda di HP kecil & tablet).
local function placeButton(control: GuiObject, hud: ScreenGui, playerGui: Instance)
	local touchGui = playerGui:FindFirstChild("TouchGui")
	local jump = touchGui and touchGui:FindFirstChild("JumpButton", true)
	if not jump or not jump:IsA("GuiObject") or jump.AbsoluteSize.X == 0 then
		return
	end
	local hudOrigin = hud.AbsolutePosition
	local jumpCenter = jump.AbsolutePosition + jump.AbsoluteSize / 2 - hudOrigin
	local size = jump.AbsoluteSize.X
	control.AnchorPoint = Vector2.new(1, 0.5)
	control.Size = UDim2.fromOffset(size, size)
	HudMotion.setHome(control, UDim2.fromOffset(jumpCenter.X - size / 2 - SprintConfig.ButtonGap, jumpCenter.Y))
end

local function wireButton()
	local playerGui = localPlayer:WaitForChild("PlayerGui")
	local hud = playerGui:WaitForChild("LobbyHud") :: ScreenGui
	local control = hud:WaitForChild("SprintControl") :: GuiObject
	local button = control:WaitForChild("SprintButton") :: GuiButton
	activeGlow = button:FindFirstChild("ActiveGlow") :: GuiObject?

	HudMotion.register(control, "Right")
	HudMotion.bindButton(button)
	button.Activated:Connect(function()
		setToggled(not toggled)
		HudMotion.pop(button)
	end)

	local function refresh()
		local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		control.Visible = touch
		if touch then
			placeButton(control, hud, playerGui)
		end
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refresh)
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
			task.defer(refresh)
		end)
	end
	-- TouchGui dibuat Roblox setelah PlayerGui; tunggu sebentar lalu posisikan.
	playerGui.ChildAdded:Connect(function(child)
		if child.Name == "TouchGui" then
			task.delay(0.5, refresh)
		end
	end)
	refresh()
	task.delay(1, refresh)
end

-- ===== Siklus =====

local function onCharacter(character: Model)
	local current = character:WaitForChild("Humanoid") :: Humanoid
	current:GetPropertyChangedSignal("MoveDirection"):Connect(updateFov)
	apply()
end

function SprintController:Start()
	createInputs()
	task.spawn(moveShiftLock)
	task.spawn(wireButton)

	-- Kamera kembali ke pemain (mis. keluar Shop): kembalikan FOV sesuai keadaan sekarang.
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("CameraType"):Connect(function()
			fovGoal = nil
			updateFov()
		end)
	end

	localPlayer.CharacterAdded:Connect(onCharacter)
	if localPlayer.Character then
		task.spawn(onCharacter, localPlayer.Character)
	end
end

return SprintController
