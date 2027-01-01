--!strict
-- Klien meriam: aktif saat humanoid lokal duduk di Seat "CannonSeat" (Model "Cannon" di kapal).
-- Kamera burung (Scriptable), penanda & lintasan bidik di laut, HUD timing bar, tembak & turun lewat CombatClient.
-- Kontrak UI: ScreenGui "CannonHud" > Frame "TimingBar" (Frame "Track" > Frame "Normal", "Perfect", "Marker",
--   TextLabel "Status"; TextLabel "Ammo", "Hint"), TextLabel "Result", ImageButton "FireButton", "LeaveButton".
-- Lompat dinonaktifkan selama duduk (server juga); kamera hanya diatur selama aktif/keluar, tidak bentrok dengan
-- ShipController (kemudi memakai HelmSeat).

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local CannonAim = require(ReplicatedStorage.GameShared.CannonAim)
local CannonTiming = require(ReplicatedStorage.GameShared.CannonTiming)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local CombatClient = require(script.Parent.Parent.CombatClient)
local FogCamera = require(script.Parent.Parent.Fog.FogCamera)
local GameInput = require(script.Parent.Parent.GameInput)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)
local Panels = require(script.Parent.Parent.Ui.Panels)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local CannonConfig = Config.Combat.Cannon
local CamConfig = CannonConfig.Camera
local AimConfig = CannonConfig.Aim
local HudConfig = CannonConfig.Hud
local TimingConfig = CannonConfig.Timing
local SeaLevel = Config.World.SeaLevel
local AMMO = "Cannonball"
local FREE_AMMO_TEXT = "Free ammo"

local READY_COLOR = Color3.fromRGB(255, 220, 110)
local REST_COLOR = Color3.fromRGB(150, 150, 150)
local ZONE_COLORS: { [string]: Color3 } = {
	Miss = Color3.fromRGB(220, 90, 80),
	Normal = Color3.fromRGB(255, 220, 110),
	Perfect = Color3.fromRGB(120, 230, 120),
}

local localPlayer = Players.LocalPlayer

local CannonController = {}

-- HUD
local gui: ScreenGui
local timingBar: any
local track: Frame
local normalZone: Frame
local perfectZone: Frame
local marker: Frame
local statusLabel: TextLabel
local ammoLabel: TextLabel
local hintLabel: TextLabel
local resultLabel: TextLabel
local fireButton: ImageButton
local leaveButton: ImageButton
local resultStroke: UIStroke
local resultToken = 0

-- Penanda bidik (lokal di klien)
local aimFolder: Folder
local aimMarker: Part
local aimDots: { Part } = {}

-- State sesi duduk
local active = false
local cannon: Model? = nil
local base: BasePart? = nil
local muzzle: Attachment? = nil
local enteredAt = 0
local firing = false
local aimPoint = Vector3.zero
local mode: "Pointer" | "Pad" = "Pointer"
local pointerViewport = Vector2.zero
local padAngle = 0
local padRange = (CannonConfig.MinRange + CannonConfig.MaxRange) / 2
local stick = Vector2.zero

-- Kamera
local smoothAnchor = Vector3.zero
local smoothDir = Vector3.new(0, 0, -1)
local enterStart: CFrame? = nil
local enterElapsed = 0
local lastCamera: CFrame? = nil
local exiting = false
local exitStart: CFrame = CFrame.identity
local exitElapsed = 0
local fadedSails: { BasePart } = {}

-- ===== Helper =====

local function readyAt(): number
	return if cannon then (cannon:GetAttribute("ReadyAt") or 0) :: number else 0
end

-- Meriam Fortress menembak lebih jauh dari meriam kapal.
local function maxRange(): number
	return if cannon
		then (cannon:GetAttribute("MaxRange") or CannonConfig.MaxRange) :: number
		else CannonConfig.MaxRange
end

-- Sinar layar -> titik di bidang laut (nil bila menatap di atas cakrawala).
local function seaPointAt(viewport: Vector2): Vector3?
	local camera = Workspace.CurrentCamera
	local ray = camera:ViewportPointToRay(viewport.X, viewport.Y)
	if ray.Direction.Y >= -0.01 then
		return nil
	end
	local t = (SeaLevel - ray.Origin.Y) / ray.Direction.Y
	return ray.Origin + ray.Direction * t
end

-- Klik yang mendarat di tombol GUI (selain Fire) tidak boleh menembak.
local function overGuiButton(): boolean
	if UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
		return false
	end
	local inset = GuiService:GetGuiInset()
	local location = UserInputService:GetMouseLocation() - inset
	local playerGui = localPlayer:FindFirstChildOfClass("PlayerGui")
	if not playerGui then
		return false
	end
	for _, object in playerGui:GetGuiObjectsAtPosition(location.X, location.Y) do
		if object:IsA("GuiButton") and object.Name ~= "FireButton" then
			return true
		end
	end
	return false
end

-- Meriam rebutan quest (Attribute FreeAmmo) tidak memakan Cannonball.
local function hasAmmo(cannonModel: Instance?): boolean
	return (cannonModel ~= nil and cannonModel:GetAttribute("FreeAmmo") == true)
		or FreeResources.inBag(localPlayer, AMMO) >= CannonConfig.AmmoPerShot
end

-- ===== UI =====

local function bindHud()
	gui = Hud.screen("CannonHud")
	timingBar = Hud.find(gui, "TimingBar")
	track = timingBar.Track
	normalZone = Hud.find(track, "Normal")
	normalZone.Size = UDim2.fromScale(TimingConfig.NormalWidth, 1)
	perfectZone = Hud.find(track, "Perfect")
	perfectZone.Size = UDim2.fromScale(TimingConfig.PerfectWidth, 1)
	marker = Hud.find(track, "Marker")
	statusLabel = Hud.find(track, "Status")
	ammoLabel = timingBar.Ammo
	hintLabel = timingBar.Hint
	resultLabel = Hud.find(gui, "Result")
	resultLabel.TextTransparency = 1
	resultStroke = Hud.find(resultLabel, "Stroke")
	resultStroke.Transparency = 1
	fireButton = Hud.find(gui, "FireButton")
	leaveButton = Hud.find(gui, "LeaveButton")
	Hud.bindPress(fireButton)
	Hud.bindPress(leaveButton)
end

local function buildAimMarkers()
	aimFolder = Instance.new("Folder")
	aimFolder.Name = "CannonAim"

	local function neon(name: string, size: Vector3): Part
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.CastShadow = false
		part.Material = Enum.Material.Neon
		part.Color = READY_COLOR
		part.Size = size
		part.Parent = aimFolder
		return part
	end
	aimMarker = neon("Marker", Vector3.new(0.25, AimConfig.MarkerSize, AimConfig.MarkerSize))
	aimMarker.Shape = Enum.PartType.Cylinder
	for index = 1, AimConfig.TrajectoryDots do
		local dot = neon(`Dot{index}`, Vector3.one * AimConfig.DotSize)
		dot.Shape = Enum.PartType.Ball
		table.insert(aimDots, dot)
	end
end

local function updateHudVisibility()
	local touch = Hud.usesTouch()
	fireButton.Visible = touch
	leaveButton.Visible = touch
	hintLabel.Text = if touch then Text.Cannon.TouchHint else Text.Cannon.Hint
end

local function showResult(zone: string)
	resultToken += 1
	local token = resultToken
	resultLabel.Text = Text.Cannon.Zones[zone] or ""
	resultLabel.TextColor3 = ZONE_COLORS[zone] or Color3.new(1, 1, 1)
	resultLabel.TextTransparency = 0
	resultStroke.Transparency = 0
	HudMotion.pop(resultLabel, HudConfig.ResultPop)
	task.delay(HudConfig.ResultSeconds * 0.4, function()
		if token ~= resultToken then
			return
		end
		local info = TweenInfo.new(HudConfig.ResultSeconds * 0.6)
		TweenService:Create(resultLabel, info, { TextTransparency = 1 }):Play()
		TweenService:Create(resultStroke, info, { Transparency = 1 }):Play()
	end)
end

local function renderHud(reloading: boolean)
	local ammo = FreeResources.inBag(localPlayer, AMMO)
	local free = cannon ~= nil and cannon:GetAttribute("FreeAmmo") == true
	ammoLabel.Text = if free then FREE_AMMO_TEXT else Text.Cannon.Ammo:format(ammo)
	local empty = not hasAmmo(cannon)
	local resting = reloading or empty
	local dim = if resting then 0.55 else 0
	track.BackgroundTransparency = dim
	normalZone.BackgroundTransparency = dim
	perfectZone.BackgroundTransparency = dim
	statusLabel.Visible = resting
	statusLabel.Text = if empty then Text.Cannon.Empty else Text.Cannon.Reloading
	marker.Visible = not resting
	if not resting then
		marker.Position = UDim2.fromScale(CannonTiming.position(time() - readyAt()), 0.5)
	end
end

-- ===== Bidikan =====

local function updateAim(dt: number, muzzlePos: Vector3, forward: Vector3, reloading: boolean)
	local cone = math.rad(CannonConfig.ConeDegrees)
	if stick.Magnitude >= AimConfig.PadDeadzone then
		if mode ~= "Pad" then
			-- Mulai dari bidikan terakhir agar tidak melompat.
			local offset = aimPoint - muzzlePos
			padRange = math.clamp(Vector3.new(offset.X, 0, offset.Z).Magnitude, CannonConfig.MinRange, maxRange())
			padAngle = 0
			mode = "Pad"
		end
		padAngle = math.clamp(padAngle - stick.X * math.rad(AimConfig.PadAngleSpeed) * dt, -cone, cone)
		padRange = math.clamp(padRange + stick.Y * AimConfig.PadRangeSpeed * dt, CannonConfig.MinRange, maxRange())
	end
	local target = aimPoint
	if mode == "Pad" then
		local direction = CFrame.fromAxisAngle(Vector3.yAxis, padAngle):VectorToWorldSpace(Flat.unit(forward))
		target = muzzlePos + direction * padRange
	else
		target = seaPointAt(pointerViewport) or aimPoint
	end
	aimPoint = CannonAim.clamp(muzzlePos, forward, target, maxRange())

	local color = if reloading then REST_COLOR else READY_COLOR
	aimMarker.Color = color
	aimMarker.CFrame = CFrame.new(aimPoint.X, SeaLevel + AimConfig.MarkerHeight, aimPoint.Z)
		* CFrame.Angles(0, 0, math.rad(90))

	local velocity = Ballistics.solve(muzzlePos, aimPoint)
	local flatDistance = Vector3.new(aimPoint.X - muzzlePos.X, 0, aimPoint.Z - muzzlePos.Z).Magnitude
	local flight = math.max(flatDistance / Config.Combat.Cannonball.Speed, 0.05)
	local count = #aimDots
	for index, dot in aimDots do
		dot.Color = color
		dot.Position = Ballistics.positionAt(muzzlePos, velocity, flight * index / (count + 1))
	end
end

-- ===== Kamera =====

-- Layar kapal (Model "Sail", semua Hull & set) tembus pandang hanya di layar penembaknya.
local function fadeSails(ship: Instance?, transparency: number)
	for _, part in fadedSails do
		part.LocalTransparencyModifier = 0
	end
	table.clear(fadedSails)
	local sail = if ship then ship:FindFirstChild("Sail") else nil
	for _, part in if sail then sail:GetDescendants() else {} do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = transparency
			table.insert(fadedSails, part)
		end
	end
end

local function releaseCamera()
	exiting = false
	lastCamera = nil
	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	local humanoid = LocalCharacter.humanoid()
	if humanoid then
		camera.CameraSubject = humanoid
	end
end

local function updateCamera(dt: number, anchor: Vector3, forward: Vector3)
	local camera = Workspace.CurrentCamera
	local alpha = 1 - math.exp(-CamConfig.Smoothness * dt)
	smoothAnchor = smoothAnchor:Lerp(anchor, alpha)
	smoothDir = smoothDir:Lerp(Flat.unit(forward), alpha)
	smoothDir = Flat.unit(smoothDir)
	local position = smoothAnchor - smoothDir * CamConfig.Distance + Vector3.yAxis * CamConfig.Height
	local goal =
		CFrame.lookAt(FogCamera.limit(smoothAnchor, position, dt, true), smoothAnchor + smoothDir * CamConfig.LookAhead)
	local result = goal
	if enterStart then
		enterElapsed += dt
		local t = math.clamp(enterElapsed / math.max(CamConfig.TransitionTime, 0.05), 0, 1)
		result = (enterStart :: CFrame):Lerp(goal, 1 - (1 - t) ^ 3)
		if t >= 1 then
			enterStart = nil
		end
	end
	lastCamera = result
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = result
end

local function stepExitCamera(dt: number)
	local character = localPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = LocalCharacter.humanoid()
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		releaseCamera()
		return
	end
	exitElapsed += dt
	local t = math.clamp(exitElapsed / math.max(AimConfig.ExitDuration, 0.05), 0, 1)
	local shipCam = Config.Ships.Camera
	local focus = root.Position + Vector3.new(0, 1.5, 0)
	local look = Flat.unit(exitStart.LookVector)
	local goal = CFrame.lookAt(focus - look * shipCam.ExitDistance + Vector3.new(0, shipCam.ExitHeight, 0), focus)
	if t >= 1 then
		releaseCamera()
		Workspace.CurrentCamera.CFrame = goal
	else
		local camera = Workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.CFrame = exitStart:Lerp(goal, 1 - (1 - t) ^ 3)
	end
end

-- ===== Masuk / keluar =====

local function enter(cannonModel: Model, basePart: BasePart, muzzlePoint: Attachment)
	active = true
	cannon, base, muzzle = cannonModel, basePart, muzzlePoint
	enteredAt = time()
	firing = false
	exiting = false
	mode = "Pointer"
	stick = Vector2.zero
	local viewport = Workspace.CurrentCamera.ViewportSize
	pointerViewport = viewport / 2
	local forward = basePart.CFrame.LookVector
	aimPoint = CannonAim.clamp(
		muzzlePoint.WorldPosition,
		forward,
		muzzlePoint.WorldPosition + Flat.unit(forward) * ((CannonConfig.MinRange + maxRange()) / 2),
		maxRange()
	)
	smoothAnchor = basePart.Position
	smoothDir = Flat.unit(forward)
	enterStart = Workspace.CurrentCamera.CFrame
	enterElapsed = 0
	gui.Enabled = true
	aimFolder.Parent = Workspace
	fadeSails(cannonModel.Parent, CamConfig.SailTransparency)
	local humanoid = LocalCharacter.humanoid()
	if humanoid then
		humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
	end
	updateHudVisibility()
end

local function leave()
	active = false
	cannon, base, muzzle = nil, nil, nil
	gui.Enabled = false
	aimFolder.Parent = nil
	fadeSails(nil, 0)
	resultToken += 1
	resultLabel.TextTransparency = 1
	resultStroke.Transparency = 1
	enterStart = nil
	if lastCamera then
		exiting = true
		exitStart = lastCamera :: CFrame
		exitElapsed = 0
	else
		releaseCamera()
	end
	task.delay(AimConfig.ExitDuration, function()
		local humanoid = LocalCharacter.humanoid()
		if not active and humanoid then
			humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, true)
		end
	end)
end

-- Seat meriam tempat humanoid lokal duduk, beserta bagian-bagiannya.
local function findCannonSeat(): (Seat?, Model?, BasePart?, BasePart?, Attachment?)
	local humanoid = LocalCharacter.humanoid()
	local seat = humanoid and humanoid.Health > 0 and humanoid.SeatPart
	if not seat or not seat:IsA("Seat") or seat.Name ~= "CannonSeat" then
		return nil, nil, nil, nil, nil
	end
	local model = seat.Parent
	local ship = model and model.Parent
	if not model or not model:IsA("Model") or not ship or not ship:IsA("Model") then
		return nil, nil, nil, nil, nil
	end
	local basePart = model.PrimaryPart
	local hullPart = ship.PrimaryPart
	local muzzlePoint = model:FindFirstChild("Muzzle", true)
	if not basePart or not hullPart or not muzzlePoint or not muzzlePoint:IsA("Attachment") then
		return nil, nil, nil, nil, nil
	end
	return seat, model, basePart, hullPart, muzzlePoint
end

-- ===== Aksi =====

local function tryFire()
	if not active or firing or not Panels.isFree() or overGuiButton() then
		return
	end
	local now = time()
	local ready = readyAt()
	if now < ready then
		return
	end
	if not hasAmmo(cannon) then
		Feed.push(Text.Errors.NoCannonball)
		return
	end
	firing = true
	local request = { Target = aimPoint, At = now }
	task.spawn(function()
		local ok = CombatClient.request("FireCannon", request)
		firing = false
		if ok then
			local zone = CannonTiming.evaluate(CannonTiming.position(now - ready))
			showResult(zone)
		end
	end)
end

local function tryLeave()
	if active and time() - enteredAt > AimConfig.ExitDebounce then
		task.spawn(CombatClient.request, "LeaveCannon", nil)
	end
end

local function bindInput()
	local inset = GuiService:GetGuiInset()
	local touchInput: InputObject? = nil
	UserInputService.InputBegan:Connect(function(input, processed)
		if not active or processed then
			return
		end
		if input.UserInputType == Enum.UserInputType.Touch and not touchInput then
			touchInput = input
			mode = "Pointer"
			pointerViewport = Vector2.new(input.Position.X, input.Position.Y) + inset
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not active then
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseMovement then
			mode = "Pointer"
			pointerViewport = UserInputService:GetMouseLocation()
		elseif input == touchInput then
			pointerViewport = Vector2.new(input.Position.X, input.Position.Y) + inset
		elseif input.KeyCode == Enum.KeyCode.Thumbstick2 then
			stick = Vector2.new(input.Position.X, input.Position.Y)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input == touchInput then
			touchInput = nil
		elseif input.KeyCode == Enum.KeyCode.Thumbstick2 then
			stick = Vector2.zero
		end
	end)

	GameInput.onPressed("UseTool", tryFire)
	GameInput.onPressed("LeaveCannon", tryLeave)
	GameInput.bindButton("UseTool", fireButton)
	GameInput.bindButton("LeaveCannon", leaveButton)
end

-- ===== Prompt meriam =====

-- Teks prompt mengikuti isi tas sendiri (diubah lokal), jadi pemain tahu pelurunya habis sebelum duduk.
local function renderPrompt(cannonModel: Instance)
	local prompt = cannonModel:FindFirstChild("CannonPrompt", true)
	if prompt and prompt:IsA("ProximityPrompt") then
		prompt.ActionText = if hasAmmo(cannonModel) then Text.Cannon.Use else Text.Cannon.NeedsAmmo
	end
end

local function bindPrompts()
	local function watch(cannonModel: Instance)
		cannonModel.DescendantAdded:Connect(function(descendant)
			if descendant.Name == "CannonPrompt" then
				renderPrompt(cannonModel)
			end
		end)
		renderPrompt(cannonModel)
	end
	CollectionService:GetInstanceAddedSignal("ShipCannon"):Connect(watch)
	for _, cannonModel in CollectionService:GetTagged("ShipCannon") do
		watch(cannonModel)
	end
	for _, attribute in { `Bag_{AMMO}`, FreeResources.Attribute } do
		localPlayer:GetAttributeChangedSignal(attribute):Connect(function()
			for _, cannonModel in CollectionService:GetTagged("ShipCannon") do
				renderPrompt(cannonModel)
			end
		end)
	end
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if data.Type == "CannonDenied" then
			Feed.push(Text.Errors[data.Error])
		end
	end)
end

-- ===== Siklus =====

function CannonController:Start()
	bindPrompts()
	bindHud()
	buildAimMarkers()
	bindInput()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(updateHudVisibility)
	updateHudVisibility()

	RunService.RenderStepped:Connect(function(dt)
		local seat, model, basePart, hullPart, muzzlePoint = findCannonSeat()
		if seat and model and basePart and hullPart and muzzlePoint then
			if not active or cannon ~= model then
				if active then
					leave()
				end
				enter(model, basePart, muzzlePoint)
			end
		elseif active then
			leave()
		end

		local currentBase, currentMuzzle = base, muzzle
		if active and currentBase and currentMuzzle then
			local reloading = time() < readyAt()
			local forward = currentBase.CFrame.LookVector
			updateAim(dt, currentMuzzle.WorldPosition, forward, reloading)
			updateCamera(dt, currentBase.Position, forward)
			renderHud(reloading)
		elseif exiting then
			stepExitCamera(dt)
		end
	end)
end

return CannonController
