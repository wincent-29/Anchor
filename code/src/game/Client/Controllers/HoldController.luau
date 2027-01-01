--!strict
-- Palka di bawah garis air (GameShared/ShipHolds). Permukaan laut menembus lambung dan tidak bisa dilubangi, jadi:
--   * kepala pemain di dalam palka -> kameranya ditahan di dalam juga, dan laut di sekitar tidak digambar;
--   * selama di dalam, layar digelapkan & warnanya diredam (ShipsConfig.LowerDeckMood);
--   * lentera dek bawah (PointLight ber-Tag "HoldLamp") memakai terang & kelip ShipsConfig.LowerDeckLamp;
--   * dilihat dari luar -> Part "HoldGloom" (gelap, sedikit di atas garis air) menutupi air yang menembus lambung.

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)
local ShipHolds = require(ReplicatedStorage.GameShared.ShipHolds)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local Mood = Config.Ships.LowerDeckMood
local Lamp = Config.Ships.LowerDeckLamp
local LAMP_TAG = "HoldLamp"
local GLOOM_TAG = "HoldGloom"
local WALL_GAP = 0.6 -- jarak kamera dari dinding palka (studs)
local RETURN_SPEED = 8 -- kecepatan kamera mundur lagi setelah terjepit; mendekat selalu seketika

local reach = math.huge -- jarak kamera ke kepala yang sedang dipakai di dalam palka (studs)
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
rayParams.RespectCanCollide = true

local mood: ColorCorrectionEffect? = nil
local moodShown = false
local daylight = {
	Ambient = Lighting.Ambient,
	OutdoorAmbient = Lighting.OutdoorAmbient,
	EnvironmentDiffuseScale = Lighting.EnvironmentDiffuseScale,
}
local lamps: { [PointLight]: number } = {} -- benih kelip, supaya tiap lentera berkelip sendiri

local HoldController = {}

local function showMood(shown: boolean)
	if shown == moodShown then
		return
	end
	moodShown = shown
	local effect = mood
	if not effect then
		effect = Instance.new("ColorCorrectionEffect")
		effect.Name = "LowerDeckMood"
		effect.Parent = Lighting
		mood = effect
	end
	TweenService:Create(effect, TweenInfo.new(Mood.FadeTime, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), {
		Brightness = if shown then Mood.Brightness else 0,
		Contrast = if shown then Mood.Contrast else 0,
		Saturation = if shown then Mood.Saturation else 0,
		TintColor = if shown then Mood.Tint else Color3.new(1, 1, 1),
	}):Play()
	-- Cahaya langit ikut dipadamkan, kalau tidak lentera tenggelam di ruangan yang terang merata.
	TweenService:Create(Lighting, TweenInfo.new(Mood.FadeTime, Enum.EasingStyle.Sine, Enum.EasingDirection.Out), {
		Ambient = if shown then Mood.Ambient else daylight.Ambient,
		OutdoorAmbient = if shown then Mood.Ambient else daylight.OutdoorAmbient,
		EnvironmentDiffuseScale = if shown then 0 else daylight.EnvironmentDiffuseScale,
	}):Play()
end

local function addLamp(instance: Instance)
	if instance:IsA("PointLight") then
		instance.Brightness = Lamp.Brightness
		instance.Range = Lamp.Range
		instance.Color = Lamp.Color
		lamps[instance] = math.random() * 100
	end
end

-- Nyala api bergoyang halus; hanya dihitung selama pemain di dalam palka.
local function flicker(hold: BasePart)
	local now = os.clock() * Lamp.Flicker.Speed
	for lamp, seed in lamps do
		if lamp:IsDescendantOf(hold.Parent :: Instance) then
			lamp.Brightness = Lamp.Brightness * (1 + Lamp.Flicker.Amount * 2 * math.noise(now, seed))
		end
	end
end

-- Kamera diturunkan ke bawah langit-langit (bukan ditarik lurus ke kepala), lalu dipotong di depan tangga & dinding.
local function insideView(hold: BasePart, focus: Vector3, position: Vector3, dt: number): Vector3
	local offset = ShipHolds.clamp(hold, position, WALL_GAP) - focus
	local distance = offset.Magnitude
	if distance < 0.1 then
		return position
	end
	rayParams.FilterDescendantsInstances = { hold.Parent :: Instance }
	local hit = Workspace:Raycast(focus, offset, rayParams)
	local free = if hit then math.max(hit.Distance - WALL_GAP, 0) else distance
	reach = if free < reach then free else math.lerp(free, reach, math.exp(-RETURN_SPEED * dt))
	return focus + offset.Unit * reach
end

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local root = LocalCharacter.alive()
	local focus = camera.Focus.Position
	local hold = if root then ShipHolds.at(focus) else nil
	if hold then
		local position = insideView(hold, focus, camera.CFrame.Position, dt)
		if (focus - position).Magnitude > WALL_GAP then
			camera.CFrame = CFrame.lookAt(position, focus)
		end
	else
		reach = math.huge
	end

	local inside = ShipHolds.at(camera.CFrame.Position)
	OceanRenderer.setHidden(inside ~= nil)
	showMood(inside ~= nil)
	if inside then
		flicker(inside)
	end
	for _, gloom in CollectionService:GetTagged(GLOOM_TAG) do
		local own = inside ~= nil and inside.Parent == gloom.Parent;
		(gloom :: BasePart).LocalTransparencyModifier = if own then 1 else 0
	end
end

function HoldController:Start()
	CollectionService:GetInstanceAddedSignal(LAMP_TAG):Connect(addLamp)
	CollectionService:GetInstanceRemovedSignal(LAMP_TAG):Connect(function(instance)
		lamps[instance :: PointLight] = nil
	end)
	for _, instance in CollectionService:GetTagged(LAMP_TAG) do
		addLamp(instance)
	end
	-- Sesudah semua pengubah kamera lain (AimLock, FogCamera, CameraKick, Fov).
	RunService:BindToRenderStep("ShipHold", Enum.RenderPriority.Camera.Value + 6, step)
end

return HoldController
