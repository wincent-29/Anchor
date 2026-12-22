--!strict
-- Kabut air saat kamera di bawah permukaan. Atmosphere tidak bisa pekat dari dekat, dan selama ada ia mematikan Fog
-- biasa; jadi di bawah air keduanya bertukar. Empat tirai jauh menutup celah langit antara dasar laut dan permukaan.
-- Angka: WorldConfig.Fog.Underwater.

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local FogPart = require(script.Parent.FogPart)

local WorldConfig = Config.World
local UnderwaterConfig = WorldConfig.Fog.Underwater
local NO_FOG = 100000 -- FogEnd bawaan Roblox

local UnderwaterFog = {}

local active = false
local atmosphere: Atmosphere
local curtains: Folder
local home: Instance

function UnderwaterFog.start(parent: Instance, air: Atmosphere)
	atmosphere = air
	home = parent
	curtains = Instance.new("Folder")
	curtains.Name = "UnderwaterCurtains"
	local width = UnderwaterConfig.CurtainDistance * 2
	for index = 1, 4 do
		local curtain = FogPart.create("Curtain", Vector3.new(width, WorldConfig.Seabed.Depth, 1), curtains)
		curtain.Name = `Curtain{index}`
		curtain.Material = Enum.Material.SmoothPlastic
		curtain.Color = UnderwaterConfig.Color
		curtain.Transparency = 0
	end
end

function UnderwaterFog.step(underwater: boolean, eye: Vector3)
	if underwater ~= active then
		active = underwater
		Lighting.FogColor = UnderwaterConfig.Color
		Lighting.FogStart = if active then UnderwaterConfig.Start else 0
		Lighting.FogEnd = if active then UnderwaterConfig.End else NO_FOG
		atmosphere.Parent = if active then nil else Lighting
		curtains.Parent = if active then home else nil
	end
	if active then
		local center = CFrame.new(eye.X, WorldConfig.SeaLevel - WorldConfig.Seabed.Depth / 2, eye.Z)
		for index, curtain in curtains:GetChildren() do
			(curtain :: Part).CFrame = center
				* CFrame.Angles(0, index * math.pi / 2, 0)
				* CFrame.new(0, 0, -UnderwaterConfig.CurtainDistance)
		end
	end
end

return UnderwaterFog
