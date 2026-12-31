--!strict
-- Kamera pemain di Main Game saat berjalan: batas zoom + tidak menembus kabut (Fog/FogCamera) + tidak masuk ke bawah muka danau
-- (GameShared/WaterPools) + tidak menembus dinding ber-Tag "CameraWall" (kolisi tak terlihat ruang yang bisa dimasuki,
-- mis. kabin kapal; Shared/Utils/CameraCollision).
-- Kemudi & meriam punya kamera sendiri yang memanggil FogCamera langsung.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local CameraCollision = require(ReplicatedStorage.Shared.Utils.CameraCollision)
local CameraZoom = require(ReplicatedStorage.Shared.Utils.CameraZoom)
local WaterPools = require(ReplicatedStorage.GameShared.WaterPools)
local FogCamera = require(script.Parent.Parent.Fog.FogCamera)

local WALL_TAG = "CameraWall"

local CameraController = {}

local function onlyWalls(params: RaycastParams)
	params.FilterDescendantsInstances = CollectionService:GetTagged(WALL_TAG)
end

local function step(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Custom then
		return
	end
	local position = camera.CFrame.Position
	local limited = FogCamera.limit(camera.Focus.Position, position, dt, false)
	limited = WaterPools.keepAbove(camera.Focus.Position, limited)
	if limited ~= position then
		camera.CFrame = camera.CFrame.Rotation + limited
	end
end

function CameraController:Init()
	CameraZoom.apply()
end

function CameraController:Start()
	CameraCollision.start("CameraWalls", 1, Enum.RaycastFilterType.Include, onlyWalls)
	RunService:BindToRenderStep("FogCamera", Enum.RenderPriority.Camera.Value + 2, step)
end

return CameraController
