--!strict
-- Batas zoom kamera pemain lokal (angka: CameraConfig). Dipakai kedua place.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local CameraZoom = {}

function CameraZoom.apply()
	local player = Players.LocalPlayer
	local limit = Config.Camera.MaxZoomDistance
	local function enforce()
		if player.CameraMaxZoomDistance ~= limit then
			player.CameraMaxZoomDistance = limit
		end
	end
	-- Nilai bawaan StarterPlayer bisa datang dari server setelah skrip klien jalan dan menimpa batas ini.
	player:GetPropertyChangedSignal("CameraMaxZoomDistance"):Connect(enforce)
	enforce()
end

return CameraZoom
