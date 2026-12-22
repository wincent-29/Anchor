--!strict
-- Pesisir: air di sekitar pemain menjadi jernih saat dekat daratan (siluet dasar laut, batu, dan karang terlihat dari
-- atas), dan garis pantai terdekat berbuih. Angka: WorldConfig.Shore. Laut lepas tetap solid (lihat OceanRenderer).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)
local IslandFog = require(script.Parent.Parent.Fog.IslandFog)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local ShoreFoam = require(script.Parent.Parent.Shore.ShoreFoam)

local ShoreConfig = Config.World.Shore

local ShoreController = {}

local foam: ShoreFoam.Foam? = nil
local foamLand: Model? = nil
local lastTransparency = -1

-- Jarak datar ke tepi persegi daratan; 0 = di atasnya.
local function edgeDistance(ground: BasePart, position: Vector3): number
	local point = ground.CFrame:PointToObjectSpace(position)
	local x = math.max(math.abs(point.X) - ground.Size.X / 2, 0)
	local z = math.max(math.abs(point.Z) - ground.Size.Z / 2, 0)
	return math.sqrt(x * x + z * z)
end

local function nearestLand(position: Vector3): (Model?, BasePart?, number)
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	local bestLand: Model?, bestGround: BasePart?, best = nil, nil, math.huge
	if landmasses then
		for _, land in landmasses:GetChildren() do
			local ground = land:FindFirstChild("Ground")
			if land:IsA("Model") and ground and ground:IsA("BasePart") then
				local distance = edgeDistance(ground, position)
				if distance < best then
					bestLand, bestGround, best = land, ground, distance
				end
			end
		end
	end
	return bestLand, bestGround, best
end

local function clearFoam()
	if foam then
		ShoreFoam.destroy(foam)
	end
	foam, foamLand = nil, nil
end

local function onRender()
	local root = LocalCharacter.alive()
	local camera = Workspace.CurrentCamera
	local position = if root then root.Position elseif camera then camera.CFrame.Position else Vector3.zero
	local land, ground, distance = nearestLand(position)

	local clarity = 0
	local fog = 0
	if land then
		clarity = 1
			- math.clamp(
				(distance - ShoreConfig.ClearDistance) / (ShoreConfig.SolidDistance - ShoreConfig.ClearDistance),
				0,
				1
			)
		-- Kubah kabut dan air tembus pandang saling merusak urutan gambar: tunggu kubahnya larut dulu.
		fog = IslandFog.visibility(land)
		clarity *= 1 - fog
	end
	local transparency = ShoreConfig.WaterTransparency * clarity
	if math.abs(transparency - lastTransparency) > 0.005 or (transparency == 0 and lastTransparency ~= 0) then
		lastTransparency = transparency
		OceanRenderer.setNearTransparency(transparency)
	end

	-- Buih digambar sesudah air, jadi juga menembus kubah: tunggu sampai hampir larut.
	local wanted = if distance < ShoreConfig.Foam.ShowDistance and fog < ShoreConfig.Foam.MaxFog then land else nil
	if wanted ~= foamLand then
		clearFoam()
		-- Lerengnya mungkin belum ter-streaming.
		if wanted and ground and wanted:FindFirstChild("Foot") then
			foamLand = wanted
			foam = ShoreFoam.create(wanted, ground, Workspace)
		end
	end
	if foam then
		ShoreFoam.step(foam, time())
	end
end

function ShoreController:Start()
	RunService.RenderStepped:Connect(onRender)
end

return ShoreController
