--!strict
-- Kamera pemain di Main Game: hanya batas zoom (kemudi & meriam punya kamera sendiri).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CameraZoom = require(ReplicatedStorage.Shared.Utils.CameraZoom)

local CameraController = {}

function CameraController:Init()
	CameraZoom.apply()
end

return CameraController
