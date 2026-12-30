--!strict
-- Palka di bawah garis air (GameShared/ShipHolds). Permukaan laut menembus lambung dan tidak bisa dilubangi, jadi:
--   * kepala pemain di dalam palka -> kameranya ditahan di dalam juga, dan laut di sekitar tidak digambar;
--   * dilihat dari luar -> Part "HoldGloom" (gelap, sedikit di atas garis air) menutupi air yang menembus lambung.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)
local ShipHolds = require(ReplicatedStorage.GameShared.ShipHolds)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local GLOOM_TAG = "HoldGloom"
local WALL_GAP = 0.6 -- jarak kamera dari dinding palka (studs)
local RETURN_SPEED = 8 -- kecepatan kamera mundur lagi setelah terjepit; mendekat selalu seketika

local reach = math.huge -- jarak kamera ke kepala yang sedang dipakai di dalam palka (studs)
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Include
rayParams.RespectCanCollide = true

local HoldController = {}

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
	for _, gloom in CollectionService:GetTagged(GLOOM_TAG) do
		local own = inside ~= nil and inside.Parent == gloom.Parent;
		(gloom :: BasePart).LocalTransparencyModifier = if own then 1 else 0
	end
end

function HoldController:Start()
	-- Sesudah semua pengubah kamera lain (AimLock, FogCamera, CameraKick, Fov).
	RunService:BindToRenderStep("ShipHold", Enum.RenderPriority.Camera.Value + 6, step)
end

return HoldController
