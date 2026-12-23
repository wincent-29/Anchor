--!strict
-- Satu-satunya penulis Camera.FieldOfView selama bermain: tiap efek menambah derajatnya sendiri, lalu dijumlahkan.
--   Fov.set("Sprint", 6, 7)     tambahan (derajat), kecepatan berubah (per detik); 0 = kembali

local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local EPSILON = 0.02

type Layer = { Goal: number, Speed: number, Value: number }

local Fov = {}

local layers: { [string]: Layer } = {}
local base = 70
local bound = false

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local sum, busy = 0, false
	for name, layer in layers do
		layer.Value += (layer.Goal - layer.Value) * (1 - math.exp(-layer.Speed * dt))
		if layer.Goal == 0 and math.abs(layer.Value) < EPSILON then
			layers[name] = nil
		else
			sum += layer.Value
			busy = true
		end
	end
	camera.FieldOfView = base + sum
	if not busy then
		bound = false
		RunService:UnbindFromRenderStep("Fov")
	end
end

function Fov.set(name: string, degrees: number, speed: number)
	local layer = layers[name]
	if not layer then
		if degrees == 0 then
			return
		end
		layer = { Goal = degrees, Speed = speed, Value = 0 }
		layers[name] = layer
	end
	layer.Goal, layer.Speed = degrees, speed
	local camera = Workspace.CurrentCamera
	if not bound and camera then
		bound = true
		base = camera.FieldOfView
		RunService:BindToRenderStep("Fov", Enum.RenderPriority.Camera.Value + 5, step)
	end
end

return Fov
