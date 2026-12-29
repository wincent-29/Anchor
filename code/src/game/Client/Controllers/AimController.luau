--!strict
-- Klien shiftlock senjata: memutuskan kapan terkunci (melee otomatis; senjata api selama membidik), mengunci mouse di
-- tengah layar, menggeser kamera ke atas bahu, dan tombol "Aim" untuk HP. Badan diputar PlayerModule bawaan (RotationType).
-- Angka: Config.Aim. Kontrak UI: ScreenGui "AimHud" > ImageButton "AimButton" (hanya layar sentuh).

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local AimSimulation = require(ReplicatedStorage.GameShared.AimSimulation)
local AttackStepSimulation = require(ReplicatedStorage.GameShared.AttackStepSimulation)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local GripSimulation = require(ReplicatedStorage.GameShared.GripSimulation)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local Activity = require(script.Parent.Parent.Activity)
local AimState = require(script.Parent.Parent.AimState)
local GameInput = require(script.Parent.Parent.GameInput)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local Text = require(script.Parent.Parent.Text)
local Cursor = require(script.Parent.Parent.Ui.Cursor)
local Hud = require(script.Parent.Parent.Ui.Hud)

local AimConfig = Config.Aim
local CameraConfig = AimConfig.Camera

local player = Players.LocalPlayer
local userSettings = UserSettings():GetService("UserGameSettings")

local AimController = {}

local button: ImageButton
local binding: InputBinding? = nil
local toggled = false -- tombol "Aim" di HP: ketuk nyala / mati
local toggledSlot: any = nil
local mouseLocked = false
local bodyFollows = false
local shift = Vector3.zero -- (kanan, atas, maju) yang sedang dipakai kamera

-- Senjata yang bisa mengunci sekarang; nil bila tangan / keadaannya tidak memungkinkan.
local function weapon(): any?
	local root, humanoid = LocalCharacter.alive()
	if not root or not humanoid or Activity.current() ~= nil then
		return nil
	end
	local able = AimSimulation.canLock(player, root.Parent :: Model, root, humanoid)
	return if able then EquippedTool.info(player) else nil
end

local function cursorNeeded(): boolean
	return Cursor.isNeeded()
		or GuiService.MenuIsOpen
		or UserInputService:GetFocusedTextBox() ~= nil
		or UserInputService:IsKeyDown(AimConfig.FreeCursorKey)
end

local function wantsAim(tool: any?): boolean
	-- Kamera bebas tidak mengunci mouse, jadi panel yang terbuka tidak menghalangi pose bidik.
	if not tool or (cursorNeeded() and not AimState.FreeCamera) then
		return false
	end
	return tool.Ranged == nil or toggled or GameInput.isHeld("Aim")
end

local function lockMouse(on: boolean)
	if on then
		-- Skrip kamera bawaan mengembalikannya tiap frame, jadi ditulis ulang tiap frame juga.
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
	elseif mouseLocked then
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	end
	if mouseLocked ~= on then
		mouseLocked = on
		UserInputService.MouseIconEnabled = not on
	end
end

-- Badan menghadap kamera. Juga selama menyerang tanpa terkunci: arah badan milik gerak itu (MoveSimulation), dan tanpa ini
-- PlayerModule terus membelokkannya ke arah jalan.
local function faceCamera(on: boolean)
	if on then
		userSettings.RotationType = Enum.RotationType.CameraRelative -- tiap frame: kamera bawaan mengembalikannya
	elseif bodyFollows then
		userSettings.RotationType = Enum.RotationType.MovementRelative
	end
	bodyFollows = on
end

local function moveCamera(tool: any?, dt: number)
	local camera = Workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		shift = Vector3.zero
		return
	end
	local goal = Vector3.zero
	if AimState.Locked and tool then
		local side = if tool.Ranged then CameraConfig.Ranged else CameraConfig.Melee
		goal = Vector3.new(side.Right, side.Up, side.Closer)
	end
	shift = shift:Lerp(goal, 1 - math.exp(-CameraConfig.Speed * dt))
	local from = camera.CFrame.Position
	local distance = (camera.Focus.Position - from).Magnitude
	if shift.Magnitude < 0.01 or distance < CameraConfig.FirstPerson then
		return
	end
	local offset = camera.CFrame:VectorToWorldSpace(Vector3.new(shift.X, shift.Y, -shift.Z * distance))
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if player.Character then { player.Character } else {}
	params.IgnoreWater = true
	params.RespectCanCollide = true
	local gap = CameraConfig.WallGap
	local wall = Workspace:Raycast(from, offset.Unit * (offset.Magnitude + gap), params)
	if wall then
		offset = offset.Unit * math.max(wall.Distance - gap, 0)
	end
	camera.CFrame += offset
end

local function step(dt: number)
	local tool = weapon()
	local slot = player:GetAttribute("EquippedSlot")
	if not tool or not tool.Ranged or slot ~= toggledSlot then
		toggled = false
		toggledSlot = slot
	end
	local aiming = wantsAim(tool)
	local free = AimState.FreeCamera
	local locked = aiming and not free
	AimState.Locked = locked
	if binding then
		-- Kamera bebas: senjata api tetap boleh berpose membidik, hanya kamera & arah badannya yang tidak terkunci.
		binding:Fire(locked or (aiming and tool ~= nil and tool.Ranged ~= nil))
	end
	lockMouse(locked and UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse)
	local root = LocalCharacter.alive()
	local committed = root ~= nil and MoveSimulation.isCommitted(root)
	faceCamera(not committed and (locked or (not free and root ~= nil and MoveSimulation.busy(root))))
	moveCamera(tool, dt)

	button.Visible = tool ~= nil and tool.Ranged ~= nil and UserInputService.PreferredInput == Enum.PreferredInput.Touch
	Hud.setText(button, if toggled then Text.Weapon.StopAim else Text.Weapon.Aim)
	Hud.setSelected(button, toggled)
end

function AimController:Start()
	AimSimulation.initialize()
	AttackStepSimulation.initialize()
	GripSimulation.initialize()
	button = Hud.find(Hud.screen("AimHud"), "AimButton")
	Hud.bindPress(button)
	button.Activated:Connect(function()
		toggled = not toggled
	end)

	task.spawn(function()
		local context = player:WaitForChild(AimSimulation.Name, 30)
		local action = context and context:WaitForChild(AimSimulation.ActionName, 10)
		binding = action and action:WaitForChild("Client", 10) :: InputBinding?
	end)
	-- Tepat setelah kamera bawaan, sebelum kabut (CameraController) & getaran.
	RunService:BindToRenderStep("AimLock", Enum.RenderPriority.Camera.Value + 1, step)
end

return AimController
