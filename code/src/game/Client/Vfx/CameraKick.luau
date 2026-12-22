--!strict
-- Getar kamera & dorongan FieldOfView, hanya untuk pemain yang menyerang.
--   CameraKick.shake(0.25, 0.25)     studs, dtk
--   CameraKick.fov(6, 0.3)           derajat tambahan, dtk

local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local SHAKE_FREQUENCY = 34
local FOV_SPEED = 10
local FOV_EPSILON = 0.05

local CameraKick = {}

local shakeStuds, shakeTime, shakeUntil = 0, 1, 0
local fovKick, fovUntil = 0, 0
local baseFov: number? = nil
local bound = false

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local now = os.clock()
	if now < fovUntil and not baseFov then
		baseFov = camera.FieldOfView
	end
	if baseFov then
		local goal = baseFov + (if now < fovUntil then fovKick else 0)
		camera.FieldOfView += (goal - camera.FieldOfView) * math.min(FOV_SPEED * dt, 1)
		if now >= fovUntil and math.abs(camera.FieldOfView - baseFov) < FOV_EPSILON then
			camera.FieldOfView = baseFov
			baseFov = nil
		end
	end
	local remaining = shakeUntil - now
	if remaining > 0 and camera.CameraType == Enum.CameraType.Custom then
		local strength = shakeStuds * remaining / shakeTime
		local phase = now * SHAKE_FREQUENCY
		camera.CFrame *= CFrame.new(math.sin(phase) * strength, math.cos(phase * 1.3) * strength, 0)
	end
	if remaining <= 0 and not baseFov then
		bound = false
		RunService:UnbindFromRenderStep("CameraKick")
	end
end

local function ensure()
	if not bound then
		bound = true
		RunService:BindToRenderStep("CameraKick", Enum.RenderPriority.Camera.Value + 3, step)
	end
end

function CameraKick.shake(studs: number, seconds: number)
	shakeStuds, shakeTime, shakeUntil = studs, seconds, os.clock() + seconds
	ensure()
end

function CameraKick.fov(degrees: number, seconds: number)
	fovKick, fovUntil = degrees, os.clock() + seconds
	ensure()
end

return CameraKick
