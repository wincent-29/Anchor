--!strict
-- Getar kamera & dorongan FieldOfView, hanya untuk pemain yang menyerang.
--   CameraKick.shake(0.25, 0.25)     studs, dtk
--   CameraKick.fov(6, 0.3)           derajat tambahan, dtk

local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Fov = require(script.Parent.Fov)

local SHAKE_FREQUENCY = 34
local FOV_SPEED = 10

local CameraKick = {}

local shakeStuds, shakeTime, shakeUntil = 0, 1, 0
local fovUntil, fovActive = 0, false
local bound = false

local function step()
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local now = os.clock()
	if fovActive and now >= fovUntil then
		fovActive = false
		Fov.set("Kick", 0, FOV_SPEED)
	end
	local remaining = shakeUntil - now
	if remaining > 0 and camera.CameraType == Enum.CameraType.Custom then
		local strength = shakeStuds * remaining / shakeTime
		local phase = now * SHAKE_FREQUENCY
		camera.CFrame *= CFrame.new(math.sin(phase) * strength, math.cos(phase * 1.3) * strength, 0)
	end
	if remaining <= 0 and not fovActive then
		bound = false
		RunService:UnbindFromRenderStep("CameraKick")
	end
end

local function ensure()
	if not bound then
		bound = true
		RunService:BindToRenderStep("CameraKick", Enum.RenderPriority.Camera.Value + 4, step)
	end
end

function CameraKick.shake(studs: number, seconds: number)
	shakeStuds, shakeTime, shakeUntil = studs, seconds, os.clock() + seconds
	ensure()
end

function CameraKick.fov(degrees: number, seconds: number)
	fovUntil, fovActive = os.clock() + seconds, true
	Fov.set("Kick", degrees, FOV_SPEED)
	ensure()
end

return CameraKick
