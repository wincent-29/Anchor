--!strict
-- Kamera pemain tidak menembus dinding (kedua place). Kamera bawaan Roblox hanya berhenti di part yang terlihat DAN
-- berkolisi, sedangkan bangunan & kapal memisahkan keduanya (mesh tanpa kolisi + Collider_* transparan).
-- Angka: CameraConfig.Collision.
--   CameraCollision.start("CameraWalls", offset, filterType, prepare)
--     offset     = urutan sesudah kamera bawaan (RenderPriority.Camera + offset)
--     prepare    = isi params.FilterDescendantsInstances; dipanggil tiap frame

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local JumpSteady = require(ReplicatedStorage.Shared.Utils.JumpSteady)

local Collision = Config.Camera.Collision

local CameraCollision = {}

local function isThin(instance: Instance): boolean
	if not instance:IsA("BasePart") or instance:IsA("Terrain") then
		return false
	end
	-- Tiang = dua sisi terpendeknya sama-sama tipis. Dinding tipis tetap menahan kamera.
	local size = instance.Size
	local middle = size.X + size.Y + size.Z - math.max(size.X, size.Y, size.Z) - math.min(size.X, size.Y, size.Z)
	return middle < Collision.IgnoreThinnerThan
end

-- Jarak bebas terjauh dari titik fokus ke arah kamera.
local function getFreeDistance(params: RaycastParams, origin: Vector3, direction: Vector3, distance: number): number
	for _ = 0, Collision.MaxIgnoredParts do
		-- Spherecast melewatkan part yang sudah tersentuh di titik awal, jadi garis lurus ikut dicek.
		local sphere = Workspace:Spherecast(origin, Collision.ProbeRadius, direction * distance, params)
		local ray = Workspace:Raycast(origin, direction * (distance + Collision.ProbeRadius), params)
		local thin = if params.FilterType ~= Enum.RaycastFilterType.Exclude
			then nil
			elseif sphere and isThin(sphere.Instance) then sphere.Instance
			elseif ray and isThin(ray.Instance) then ray.Instance
			else nil
		if not thin then
			local free = distance
			if sphere then
				free = math.min(free, sphere.Distance)
			end
			if ray then
				free = math.min(free, ray.Distance - Collision.ProbeRadius)
			end
			return free
		end
		params:AddToFilter(thin)
	end
	return distance
end

function CameraCollision.start(
	name: string,
	offset: number,
	filterType: Enum.RaycastFilterType,
	prepare: (RaycastParams) -> ()
)
	local params = RaycastParams.new()
	params.FilterType = filterType
	params.RespectCanCollide = true
	params.IgnoreWater = true
	local steady = JumpSteady.new()
	local pull = 0 -- seberapa jauh kamera sedang ditarik maju dari posisi bawaannya (studs)

	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + offset, function(dt: number)
		local camera = Workspace.CurrentCamera
		if not camera or camera.CameraType ~= Enum.CameraType.Custom then
			pull = 0
			return
		end
		local origin = camera.Focus.Position
		local toCamera = camera.CFrame.Position - origin
		local distance = toCamera.Magnitude
		if distance <= Collision.MinDistance then
			pull = 0
			return
		end

		prepare(params)
		local direction = toCamera.Unit
		local blocked = distance - getFreeDistance(params, origin, direction, distance)
		-- Maju cepat saat terhalang, mundur halus setelah bebas, diam selama melompat.
		local goal = steady:filter(pull, blocked, dt)
		pull =
			math.lerp(goal, pull, math.exp(-(if goal > pull then Collision.PullSpeed else Collision.ReturnSpeed) * dt))
		local final = math.max(distance - pull, Collision.MinDistance)
		if final < distance then
			camera.CFrame = camera.CFrame.Rotation + (origin + direction * final)
		end
	end)
end

return CameraCollision
