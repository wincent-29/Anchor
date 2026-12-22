--!strict
-- Kamera Lobby: batas zoom + tidak menembus dunia.
-- Kamera bawaan Roblox hanya berhenti di part yang terlihat DAN berkolisi, sedangkan dunia Lobby memisahkan keduanya
-- (mesh tanpa kolisi + Collider_* transparan). Modul ini menahan kamera di semua part berkolisi setelah kamera bawaan jalan.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local CameraZoom = require(ReplicatedStorage.Shared.Utils.CameraZoom)
local Config = require(ReplicatedStorage.Shared.Config)

local Collision = Config.Camera.Collision

local LobbyCameraController = {}

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.RespectCanCollide = true
params.IgnoreWater = true

local pull = 0 -- seberapa jauh kamera sedang ditarik maju dari posisi bawaannya (studs)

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
local function getFreeDistance(origin: Vector3, direction: Vector3, distance: number): number
	local ignored: { Instance } = {}
	local border = Workspace:FindFirstChild(Config.Lobby.Border.FolderName)
	if border then
		table.insert(ignored, border) -- dinding tak terlihat hanya menahan pemain, bukan kamera
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(ignored, player.Character)
		end
	end
	params.FilterDescendantsInstances = ignored

	for _ = 0, Collision.MaxIgnoredParts do
		-- Spherecast melewatkan part yang sudah tersentuh di titik awal, jadi garis lurus ikut dicek.
		local sphere = Workspace:Spherecast(origin, Collision.ProbeRadius, direction * distance, params)
		local ray = Workspace:Raycast(origin, direction * (distance + Collision.ProbeRadius), params)
		local thin = if sphere and isThin(sphere.Instance)
			then sphere.Instance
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

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		pull = 0
		return
	end
	local origin = camera.Focus.Position
	local offset = camera.CFrame.Position - origin
	local distance = offset.Magnitude
	if distance <= Collision.MinDistance then
		pull = 0
		return
	end

	local direction = offset.Unit
	local blocked = distance - getFreeDistance(origin, direction, distance)
	-- Maju seketika saat terhalang, mundur halus setelah bebas.
	pull = math.max(blocked, pull * math.exp(-Collision.ReturnSpeed * dt))
	local final = math.max(distance - pull, Collision.MinDistance)
	if final < distance then
		camera.CFrame = camera.CFrame.Rotation + (origin + direction * final)
	end
end

function LobbyCameraController:Init()
	CameraZoom.apply()
end

function LobbyCameraController:Start()
	RunService:BindToRenderStep("LobbyCameraCollision", Enum.RenderPriority.Camera.Value + 1, step)
end

return LobbyCameraController
