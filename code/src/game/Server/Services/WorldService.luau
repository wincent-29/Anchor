--!strict
-- GREYBOX dunia Main Game (Design Backlog GM-02): laut terrain, pulau Fortress di pusat, pulau uji grounding.
-- Map Generator hex (Tahap 2) akan menggantikan pulau uji & ukuran laut tetap.
-- Kontrak: Workspace > Folder "World" > Folder "Landmasses" (semua daratan + beting; dipakai deteksi kandas)
--   > Model "Fortress" (Part "Ground", Part "Shoal"), Model "Island_<n>" (Part "Ground", Part "Shoal").
-- SpawnLocation dipindah ke atas Fort agar pemain tidak jatuh ke laut sebelum naik kapal.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)

local WorldConfig = Config.World

local WorldService = {}

local landmasses: Folder

local function landmass(name: string, center: Vector3, size: Vector3, color: Color3): Model
	local model = Instance.new("Model")
	model.Name = name

	-- Daratan: puncak sedikit di atas laut.
	local ground = Instance.new("Part")
	ground.Name = "Ground"
	ground.Anchored = true
	ground.Size = size
	ground.Position = Vector3.new(center.X, WorldConfig.SeaLevel + 4 - size.Y / 2, center.Z)
	ground.Color = color
	ground.Material = Enum.Material.Sand
	ground.TopSurface = Enum.SurfaceType.Smooth
	ground.Parent = model

	-- Beting: cincin dangkal di bawah permukaan (lebih dangkal dari Draft kapal) agar kapal kandas
	-- sebelum menabrak daratan.
	local shoal = Instance.new("Part")
	shoal.Name = "Shoal"
	shoal.Anchored = true
	shoal.CanCollide = false
	shoal.Size = Vector3.new(size.X + WorldConfig.ShoalWidth * 2, 2, size.Z + WorldConfig.ShoalWidth * 2)
	shoal.Position = Vector3.new(center.X, WorldConfig.SeaLevel - WorldConfig.ShoalDepth - 1, center.Z)
	shoal.Color = Color3.fromRGB(214, 196, 140)
	shoal.Material = Enum.Material.Sand
	shoal.Parent = model

	model.PrimaryPart = ground
	model.Parent = landmasses
	return model
end

local function fillOcean()
	-- Dunia dibangun kode: buang sisa terrain lama di file place.
	-- Terrain Water dipakai sebagai lapisan fisika berenang tak terlihat di bawah Skinned Mesh ombak klien
	-- (OceanController) agar permukaan Terrain tidak menembus palung ombak Gerstner.
	local terrain = Workspace.Terrain
	terrain:Clear()
	terrain.WaterTransparency = 1
	terrain.WaterReflectance = 0
	local size, depth = WorldConfig.OceanSize, WorldConfig.OceanDepth
	local swimSurface = WorldConfig.SeaLevel + Config.Waves.Ocean.SwimWaterOffset
	terrain:FillBlock(CFrame.new(0, swimSurface - depth / 2, 0), Vector3.new(size, depth, size), Enum.Material.Water)
end

function WorldService:Init()
	Workspace:SetAttribute("WaveIntensity", Config.Waves.DefaultIntensity)

	local world = Instance.new("Folder")
	world.Name = "World"
	landmasses = Instance.new("Folder")
	landmasses.Name = "Landmasses"
	landmasses.Parent = world

	local fortress = landmass("Fortress", Vector3.zero, WorldConfig.Fortress.Size, Color3.fromRGB(150, 150, 140))
	for index, island in WorldConfig.TestIslands do
		landmass(`Island_{index}`, island.Position, island.Size, Color3.fromRGB(226, 205, 150))
	end
	world.Parent = Workspace

	local spawn = Workspace:FindFirstChildOfClass("SpawnLocation")
	if spawn then
		local ground = fortress.PrimaryPart :: BasePart
		spawn.Anchored = true
		spawn.Position = ground.Position + Vector3.new(0, ground.Size.Y / 2 + spawn.Size.Y / 2, 0)
	end
end

function WorldService:Start()
	fillOcean()
end

-- Titik spawn kapal di dermaga Fort (menghadap keluar dari Fort).
function WorldService:GetDockCFrame(): CFrame
	local offset = WorldConfig.Fortress.DockOffset
	local position = Vector3.new(offset.X, WorldConfig.SeaLevel + Config.Ships.Physics.FloatOffset, offset.Z)
	return CFrame.lookAt(position, position + Vector3.new(offset.X, 0, offset.Z).Unit)
end

return WorldService
