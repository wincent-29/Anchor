--!strict
-- Umpan balik tempur (murni gambar): angka damage melayang, garis pelacak + asap tembakan, dan bar HP musuh.
-- Data: Remote "CombatEvent" (Hit, Shot) dan Attribute Model musuh "Health", "MaxHealth", "DisplayName"
--   (Tag "Enemy" = musuh darat, "EnemyShip" = kapal musuh, "AllyShip" = kapal sekutu, "FortGuard" = guard).
-- Kontrak UI final: BillboardGui "EnemyBar" > Frame "Back" > Frame "Fill", TextLabel "Name"; "DamageNumber".

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)

local FeedbackConfig = Config.Combat.Feedback
local CollisionConfig = Config.Ships.Collision

local NUMBER_COLOR = Color3.fromRGB(255, 244, 228)
local KILL_COLOR = Color3.fromRGB(255, 214, 110)
local BAR_BACK_COLOR = Color3.fromRGB(35, 30, 28)
local BAR_FILL_COLOR = Color3.fromRGB(214, 72, 62)
local ALLY_FILL_COLOR = Color3.fromRGB(80, 170, 200)
local TRACER_COLOR = Color3.fromRGB(255, 226, 150)
local SMOKE_COLOR = Color3.fromRGB(210, 210, 210)
local SPARK_COLOR = Color3.fromRGB(255, 190, 90)
local WOOD_SPLINTER_COLOR = Color3.fromRGB(150, 102, 58)
local SPRAY_COLOR = Color3.fromRGB(220, 242, 255)
local ALLY_TAG = "AllyShip"
local GUARD_TAG = "FortGuard"
local BAR_SIZE = UDim2.fromOffset(110, 26)
local SPARK_COUNT = 5
local KILL_SPARK_COUNT = 12
local SMOKE_COUNT = 6
local NUMBER_BOX = Vector2.new(120, 48)

local player = Players.LocalPlayer

local CombatFeedbackController = {}

type Bar = { Gui: BillboardGui, Fill: Frame, Name: TextLabel, Ship: boolean }

local bars: { [Model]: Bar } = {}
local effects: Folder

-- Attachment di Terrain sebagai titik pemasangan efek; dihapus sendiri sesudah `lifetime` detik.
local function anchorAt(position: Vector3, lifetime: number): Attachment
	local attachment = Instance.new("Attachment")
	attachment.WorldPosition = position
	attachment.Parent = Workspace.Terrain
	Debris:AddItem(attachment, lifetime)
	return attachment
end

local function burst(attachment: Attachment, color: Color3, count: number, speed: number, size: number)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Color = ColorSequence.new(color)
	emitter.Size = NumberSequence.new(size, 0)
	emitter.Lifetime = NumberRange.new(0.25, 0.5)
	emitter.Speed = NumberRange.new(speed * 0.5, speed)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.LightEmission = 0.4
	emitter.Parent = attachment
	emitter:Emit(count)
end

local function showNumber(position: Vector3, amount: number, killed: boolean)
	local lifetime = FeedbackConfig.NumberLifetime
	local attachment = anchorAt(position, lifetime + 0.6)

	local gui = Instance.new("BillboardGui")
	gui.Name = "DamageNumber"
	gui.Size = UDim2.fromOffset(NUMBER_BOX.X, NUMBER_BOX.Y)
	gui.AlwaysOnTop = true
	gui.LightInfluence = 0
	gui.StudsOffset = Vector3.new((math.random() - 0.5) * 2 * FeedbackConfig.NumberJitter, 1, 0)
	gui.Parent = attachment

	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBlack
	label.Text = tostring(amount)
	label.TextSize = if killed then FeedbackConfig.KillNumberSize else FeedbackConfig.NumberSize
	label.TextColor3 = if killed then KILL_COLOR else NUMBER_COLOR
	label.TextStrokeTransparency = 0.3
	label.Parent = gui

	local info = TweenInfo.new(lifetime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(gui, info, { StudsOffset = gui.StudsOffset + Vector3.new(0, FeedbackConfig.NumberRise, 0) })
		:Play()
	TweenService:Create(
		label,
		TweenInfo.new(lifetime, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
		{ TextTransparency = 1, TextStrokeTransparency = 1 }
	):Play()

	burst(
		attachment,
		if killed then KILL_COLOR else SPARK_COLOR,
		if killed then KILL_SPARK_COUNT else SPARK_COUNT,
		14,
		0.5
	)
end

local function showShot(origin: Vector3, target: Vector3)
	local length = (target - origin).Magnitude
	if length > 0.5 then
		local tracer = Instance.new("Part")
		tracer.Name = "Tracer"
		tracer.Anchored = true
		tracer.CanCollide = false
		tracer.CanQuery = false
		tracer.CanTouch = false
		tracer.CastShadow = false
		tracer.Material = Enum.Material.Neon
		tracer.Color = TRACER_COLOR
		tracer.Size = Vector3.new(FeedbackConfig.TracerWidth, FeedbackConfig.TracerWidth, length)
		tracer.CFrame = CFrame.lookAt(origin, target) * CFrame.new(0, 0, -length / 2)
		tracer.Parent = effects
		local tween = TweenService:Create(tracer, TweenInfo.new(FeedbackConfig.TracerLifetime), { Transparency = 1 })
		tween.Completed:Once(function()
			tracer:Destroy()
		end)
		tween:Play()
	end
	local attachment = anchorAt(origin, FeedbackConfig.SmokeLifetime + 0.5)
	burst(attachment, SMOKE_COLOR, SMOKE_COUNT, 5, 1.2)
end

local function showShipCollision(position: Vector3, severity: number)
	local clamped = math.clamp(severity, 0.1, 1)
	local attachment = anchorAt(position, 1.4)

	local splinters = Instance.new("ParticleEmitter")
	splinters.Enabled = false
	splinters.Color = ColorSequence.new(WOOD_SPLINTER_COLOR, Color3.fromRGB(92, 60, 34))
	splinters.Size = NumberSequence.new(0.6 + clamped * 0.9, 0.15)
	splinters.Lifetime = NumberRange.new(0.55, 1.0)
	splinters.Speed = NumberRange.new(12 + clamped * 16, 22 + clamped * 28)
	splinters.SpreadAngle = Vector2.new(85, 85)
	splinters.Acceleration = Vector3.new(0, -48, 0)
	splinters.Parent = attachment
	splinters:Emit(math.round(12 + clamped * 24))

	local spray = Instance.new("ParticleEmitter")
	spray.Enabled = false
	spray.Color = ColorSequence.new(SPRAY_COLOR)
	spray.Size = NumberSequence.new(1.2 + clamped * 1.6, 0.3)
	spray.Transparency = NumberSequence.new(0.15, 1)
	spray.Lifetime = NumberRange.new(0.45, 0.85)
	spray.Speed = NumberRange.new(10 + clamped * 12, 20 + clamped * 22)
	spray.SpreadAngle = Vector2.new(70, 70)
	spray.Acceleration = Vector3.new(0, -34, 0)
	spray.LightEmission = 0.2
	spray.Parent = attachment
	spray:Emit(math.round(10 + clamped * 18))

	local camera = Workspace.CurrentCamera
	if camera then
		local dist = (camera.CFrame.Position - position).Magnitude
		if dist < CollisionConfig.EffectDistance then
			local falloff = 1 - dist / CollisionConfig.EffectDistance
			CameraKick.shake(CollisionConfig.CameraShakeMax * clamped * falloff, CollisionConfig.CameraShakeDuration)
		end
	end
end

local function onCombatEvent(data: any)
	if data.Type == "Hit" then
		showNumber(data.Position, data.Amount, data.Killed == true)
	elseif data.Type == "Shot" then
		showShot(data.Origin, data.Position)
	elseif data.Type == "ShipCollision" then
		showShipCollision(data.Position, data.Severity or 0.5)
	end
end

-- ===== Bar HP musuh =====

local function createBar(model: Model, ship: boolean)
	if bars[model] then
		return
	end
	local gui = Instance.new("BillboardGui")
	gui.Name = "EnemyBar"
	gui.Size = BAR_SIZE
	gui.LightInfluence = 0
	gui.AlwaysOnTop = ship -- jangan tertutup layar kapalnya sendiri
	gui.Enabled = false
	gui.ResetOnSpawn = false

	local name = Instance.new("TextLabel")
	name.Name = "Name"
	name.Size = UDim2.new(1, 0, 0, 16)
	name.BackgroundTransparency = 1
	name.Font = Enum.Font.GothamBold
	name.TextSize = 14
	name.TextColor3 = NUMBER_COLOR
	name.TextStrokeTransparency = 0.4
	name.Parent = gui

	local back = Instance.new("Frame")
	back.Name = "Back"
	back.Position = UDim2.fromOffset(0, 17)
	back.Size = UDim2.new(1, 0, 0, 8)
	back.BackgroundColor3 = BAR_BACK_COLOR
	back.BorderSizePixel = 0
	back.Parent = gui

	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(1, 1)
	fill.BackgroundColor3 = if model:HasTag(ALLY_TAG) or model:HasTag(GUARD_TAG)
		then ALLY_FILL_COLOR
		else BAR_FILL_COLOR
	fill.BorderSizePixel = 0
	fill.Parent = back

	gui.Parent = player:WaitForChild("PlayerGui")
	bars[model] = { Gui = gui, Fill = fill, Name = name, Ship = ship }
end

local function removeBar(model: Model)
	local bar = bars[model]
	if bar then
		bar.Gui:Destroy()
		bars[model] = nil
	end
end

local function updateBar(model: Model, bar: Bar, cameraPosition: Vector3)
	local health = model:GetAttribute("Health")
	local maxHealth = model:GetAttribute("MaxHealth")
	local adornee = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart", true)
	if type(health) ~= "number" or type(maxHealth) ~= "number" or maxHealth <= 0 or health <= 0 or not adornee then
		bar.Gui.Enabled = false
		return
	end
	local maxDistance = if bar.Ship then FeedbackConfig.ShipHealthBarDistance else FeedbackConfig.HealthBarDistance
	local nearDistance = if bar.Ship
		then FeedbackConfig.ShipHealthBarNearDistance
		else FeedbackConfig.HealthBarNearDistance
	local distance = (adornee.Position - cameraPosition).Magnitude
	local hurt = health < maxHealth
	bar.Gui.Enabled = distance <= maxDistance and (hurt or distance <= nearDistance)
	if not bar.Gui.Enabled then
		return
	end

	local boxCFrame, boxSize = model:GetBoundingBox()
	local extra = if bar.Ship then FeedbackConfig.ShipBarBaseOffset else FeedbackConfig.BarBaseOffset
	local top = boxCFrame.Position.Y + boxSize.Y / 2 + extra
	if bar.Ship then
		top = math.min(top, adornee.Position.Y + FeedbackConfig.ShipBarMaxHeight)
	end
	bar.Gui.Adornee = adornee
	bar.Gui.StudsOffsetWorldSpace = Vector3.new(0, top - adornee.Position.Y, 0)
	local displayName = model:GetAttribute("DisplayName")
	bar.Name.Text = if type(displayName) == "string" then displayName else model.Name
	bar.Fill.Size = UDim2.fromScale(math.clamp(health / maxHealth, 0, 1), 1)
end

local function watchTag(tag: string, ship: boolean)
	local function add(instance: Instance)
		if instance:IsA("Model") then
			createBar(instance, ship)
		end
	end
	CollectionService:GetInstanceAddedSignal(tag):Connect(add)
	CollectionService:GetInstanceRemovedSignal(tag):Connect(function(instance)
		if instance:IsA("Model") then
			removeBar(instance)
		end
	end)
	for _, instance in CollectionService:GetTagged(tag) do
		add(instance)
	end
end

function CombatFeedbackController:Start()
	effects = Instance.new("Folder")
	effects.Name = "CombatEffects"
	effects.Parent = Workspace

	Net.event("CombatEvent").OnClientEvent:Connect(onCombatEvent)

	watchTag("Enemy", false)
	watchTag("EnemyShip", true)
	watchTag(ALLY_TAG, true)
	watchTag(GUARD_TAG, false)
	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed < FeedbackConfig.BarUpdateInterval then
			return
		end
		elapsed = 0
		local camera = Workspace.CurrentCamera
		if not camera then
			return
		end
		for model, bar in bars do
			if model.Parent then
				updateBar(model, bar, camera.CFrame.Position)
			else
				bar.Gui.Enabled = false
			end
		end
	end)
end

return CombatFeedbackController
