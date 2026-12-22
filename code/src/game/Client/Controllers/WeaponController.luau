--!strict
-- Klien senjata: Cutlass (pukul) dan Flintlock (tembak) lewat aksi UseTool. Menghitung bidikan; server yang menentukan
-- kena atau tidak. Tool berbasis data (Config.Moves) tidak memakai Remote: tombol & arah bidiknya diteruskan ke
-- MoveSimulation lewat InputBinding "Client". Aksi gali (TreasureController) memakai input yang sama dan jalan bersamaan.
-- Kontrak UI final: ScreenGui "WeaponHud" > TextButton "AttackButton" (hanya layar sentuh), Frame "Crosshair".

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local ModelReach = require(ReplicatedStorage.GameShared.ModelReach)
local AimState = require(script.Parent.Parent.AimState)
local CombatClient = require(script.Parent.Parent.CombatClient)
local GameInput = require(script.Parent.Parent.GameInput)
local Text = require(script.Parent.Parent.Text)
local Panels = require(script.Parent.Parent.Ui.Panels)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local RangedConfig = Config.Combat.Ranged
local MeleeConfig = Config.Combat.Melee

local ENEMY_TAGS = { "Enemy", "EnemyShip" }
local MELEE_TAGS = if MeleeConfig.HitsShips then ENEMY_TAGS else { "Enemy" }
local CROSSHAIR_SIZE = 6
local PRESS_TIME = 0.05 -- dtk

local player = Players.LocalPlayer

local WeaponController = {}

local attackButton: TextButton
local crosshair: Frame
local lastUse = 0
local attackBinding: InputBinding? = nil -- tombol serang untuk MoveSimulation
local aimBinding: InputBinding? = nil

-- Boleh menyerang: hidup, tidak duduk, tangan kosong dari Treasure, tidak sedang memakai Active Skill.
local function canAct(): BasePart?
	local root, humanoid = LocalCharacter.alive()
	if not root or not humanoid or humanoid.SeatPart ~= nil or player:GetAttribute("CarryingTreasure") ~= nil then
		return nil
	end
	return if MoveSimulation.busy(root) then nil else root
end

local function keyboardMouse(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
end

-- Bidikan mengikuti pointer mouse; selain itu (sentuh, gamepad, shiftlock) selalu tengah layar.
local function aimsWithPointer(): boolean
	return keyboardMouse() and not AimState.Locked
end

-- Pointer mouse di atas tombol / panel yang menangkap input (mis. DEV, Hotbar).
local function pointerOverGui(): boolean
	if not aimsWithPointer() then
		return false
	end
	local location = UserInputService:GetMouseLocation() - GuiService:GetGuiInset()
	for _, object in player:WaitForChild("PlayerGui"):GetGuiObjectsAtPosition(location.X, location.Y) do
		if object.Active or object:IsA("GuiButton") then
			return true
		end
	end
	return false
end

local function enemyModels(tags: { string }): { Model }
	local models: { Model } = {}
	for _, tag in tags do
		for _, instance in CollectionService:GetTagged(tag) do
			if instance:IsA("Model") and instance:IsDescendantOf(Workspace) then
				table.insert(models, instance)
			end
		end
	end
	return models
end

local function anyMeleeTargetWithin(position: Vector3, distance: number): boolean
	for _, model in enemyModels(MELEE_TAGS) do
		local _, gap = ModelReach.closest(model, position)
		if gap <= distance then
			return true
		end
	end
	return false
end

-- Sinar bidik dari kamera: dari pointer mouse atau tengah layar.
local function aimRay(camera: Camera): Ray
	if aimsWithPointer() then
		local location = UserInputService:GetMouseLocation()
		return camera:ViewportPointToRay(location.X, location.Y)
	end
	local size = camera.ViewportSize
	return camera:ViewportPointToRay(size.X / 2, size.Y / 2)
end

-- Musuh dalam jangkauan yang paling mendekati garis bidik (sudut <= assistDegrees): (titik, model).
local function assistTarget(ray: Ray, root: BasePart, range: number, assistDegrees: number): (Vector3?, Model?)
	local limit = math.rad(assistDegrees)
	local far = ray.Origin + ray.Direction * (range + RangedConfig.AimSense)
	local bestPoint: Vector3? = nil
	local bestModel: Model? = nil
	local bestAngle = limit
	for _, model in enemyModels(ENEMY_TAGS) do
		local nearest, reach = ModelReach.closest(model, root.Position)
		if nearest and reach <= range then
			local point, gap = ModelReach.closestToSegment(model, ray.Origin, far)
			if point then
				local along = math.max((point - ray.Origin):Dot(ray.Direction), 1)
				local angle = math.atan2(gap, along)
				if angle <= bestAngle then
					bestAngle, bestPoint, bestModel = angle, point, model
				end
			end
		end
	end
	return bestPoint, bestModel
end

local function aimPoint(ranged: any, root: BasePart): (Vector3, Model?)
	local camera = Workspace.CurrentCamera
	if not camera then
		return root.Position + root.CFrame.LookVector * ranged.Range, nil
	end
	local ray = aimRay(camera)
	local assist = if keyboardMouse() then RangedConfig.MouseAssistDegrees else RangedConfig.TouchAssistDegrees
	local point, model = assistTarget(ray, root, ranged.Range, assist)
	if point then
		return point, model
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if player.Character then { player.Character } else {}
	params.IgnoreWater = true
	local result = Workspace:Raycast(ray.Origin, ray.Direction * RangedConfig.AimSense, params)
	return if result then result.Position else ray.Origin + ray.Direction * RangedConfig.AimSense, nil
end

-- Satu ketukan serang ke MoveSimulation (dilepas lagi setelah sempat terbaca simulasi).
local function pressAttack()
	local binding = attackBinding
	if binding then
		binding:Fire(true)
		task.delay(PRESS_TIME, function()
			binding:Fire(false)
		end)
	end
end

local function onUse()
	local tool = EquippedTool.info(player)
	if tool and tool.Moves then
		local alive = LocalCharacter.alive()
		if alive and Panels.isFree() and not pointerOverGui() then
			pressAttack() -- boleh saat gerak sebelumnya belum selesai: simulasi mengingatnya sebentar
		end
		return
	end
	local root = canAct()
	if not tool or not root or not Panels.isFree() or pointerOverGui() then
		return
	end
	if not (tool.Melee or tool.Ranged) then
		return
	end
	local now = os.clock()
	if now - lastUse < tool.UseCooldown then
		return
	end

	if tool.Ranged then
		lastUse = now
		local target, enemy = aimPoint(tool.Ranged, root)
		task.spawn(CombatClient.request, "FireWeapon", { Target = target, Enemy = enemy })
	elseif anyMeleeTargetWithin(root.Position, tool.Melee.Range + MeleeConfig.ClientSenseExtra) then
		lastUse = now
		task.spawn(CombatClient.request, "Swing")
	end
end

-- Arah bidik senjata api berbasis data; senjata jarak dekat memakai arah kamera.
local function sendAim(tool: any)
	local binding = aimBinding
	local root = LocalCharacter.alive()
	if not binding or not root or not tool or not tool.Moves then
		return
	end
	local direction = Vector3.zero -- nol = pakai arah kamera
	if tool.Ranged then
		local offset = aimPoint(tool.Ranged, root) - root.Position
		if offset.Magnitude > 1 then
			direction = offset.Unit
		end
	end
	binding:Fire(direction)
end

local function update()
	local tool = EquippedTool.info(player)
	sendAim(tool)
	local armed = tool ~= nil and (tool.Melee ~= nil or tool.Ranged ~= nil)
	local _, humanoid = LocalCharacter.alive()
	local seated = humanoid == nil or humanoid.SeatPart ~= nil
	attackButton.Visible = armed and not seated and UserInputService.PreferredInput == Enum.PreferredInput.Touch
	if tool then
		attackButton.Text = if tool.Ranged then Text.Weapon.Shoot else Text.Weapon.Attack
	end

	local showCrosshair = tool ~= nil and tool.Ranged ~= nil and not seated
	crosshair.Visible = showCrosshair
	if showCrosshair then
		if aimsWithPointer() then
			local location = UserInputService:GetMouseLocation()
			crosshair.Position = UDim2.fromOffset(location.X, location.Y)
		else
			crosshair.Position = UDim2.fromScale(0.5, 0.5)
		end
	end
end

function WeaponController:Start()
	local gui = Greybox.screen("WeaponHud")
	gui.IgnoreGuiInset = true -- koordinat sama dengan posisi pointer
	-- Tepat di atas tombol Dig/Place, di kiri tombol lompat HP.
	attackButton = Greybox.button("AttackButton", Text.Weapon.Attack, function() end, {
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -110, 1, -154),
		Size = UDim2.fromOffset(110, 60),
		BackgroundColor3 = Greybox.Colors.Danger,
		Visible = false,
	}, gui)
	crosshair = Greybox.frame("Crosshair", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(CROSSHAIR_SIZE, CROSSHAIR_SIZE),
		BackgroundColor3 = Color3.new(1, 1, 1),
		Visible = false,
	}, gui)
	crosshair.Active = false
	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.new(0, 0, 0)
	stroke.Thickness = 1
	stroke.Parent = crosshair
	gui.Parent = player:WaitForChild("PlayerGui")

	task.spawn(function()
		local context = player:WaitForChild(MoveSimulation.Name, 30)
		if context then
			attackBinding = context:WaitForChild(MoveSimulation.AttackName):WaitForChild("Client") :: InputBinding
			aimBinding = context:WaitForChild(MoveSimulation.AimName):WaitForChild("Client") :: InputBinding
		end
	end)
	GameInput.bindButton("UseTool", attackButton)
	GameInput.onPressed("UseTool", onUse)
	RunService.RenderStepped:Connect(update)
end

return WeaponController
