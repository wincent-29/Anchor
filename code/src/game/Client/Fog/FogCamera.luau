--!strict
-- Kamera tidak menembus kabut: ditahan di depan dinding layer terkunci (tipe 3) dan kubah pulau (tipe 2) selama
-- pemainnya sendiri belum berada di dalamnya. Dipakai semua kamera Main Game: jalan (CameraController), kemudi
-- (ShipController), dan meriam (CannonController). Angka: WorldConfig.Fog.Camera.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local IslandFog = require(script.Parent.IslandFog)

local WorldConfig = Config.World
local CameraConfig = WorldConfig.Fog.Camera
local FLAT = Vector3.new(1, 0, 1)
local REFINE_STEPS = 5 -- penghalusan letak batas di antara dua langkah

local FogCamera = {}

local cut = 0 -- studs yang sedang dipotong dari jarak kamera; maju seketika, mundur halus

-- Jarak datar ke layer terkunci terdekat; 0 = sudah di dalamnya. Hanya teliti di dekat tepi sel.
local function boundaryClearance(point: Vector3, unlocked: number, radius: number): number
	local q, r = HexGrid.fromWorld(point.X, point.Z, radius)
	if HexGrid.layerOf(q, r) > unlocked then
		return 0
	end
	local center = HexGrid.toWorld(q, r, radius)
	local offset = (point - center) * FLAT
	local clearance = math.huge
	for _, neighbor in HexGrid.neighbors(q, r) do
		if HexGrid.layerOf(neighbor.Q, neighbor.R) > unlocked then
			local outward = (HexGrid.toWorld(neighbor.Q, neighbor.R, radius) - center).Unit
			clearance = math.min(clearance, HexGrid.innerRadius(radius) - offset:Dot(outward))
		end
	end
	return math.max(clearance, 0)
end

-- Bagian (0..1) dari garis `anchor` -> `goal` yang bebas kabut.
local function freeFraction(anchor: Vector3, goal: Vector3): number
	local unlocked = WorldProgress.unlockedLayer()
	local radius = (Workspace:GetAttribute("HexRadius") or WorldConfig.Map.HexRadius) :: number
	local mapReady = Workspace:GetAttribute("MapLayerCount") ~= nil
	-- Pemain yang sudah lebih dekat dari jarak aman tetap punya kamera; pemain di dalam kabut tidak dibatasi.
	local margin = math.min(boundaryClearance(anchor, unlocked, radius), CameraConfig.Margin)
	local domes = IslandFog.domesOutside(anchor)

	local function blocked(point: Vector3): boolean
		if mapReady and margin > 0 and boundaryClearance(point, unlocked, radius) < margin - 0.01 then
			return true
		end
		for _, dome in domes do
			if ((point - dome.Center) * FLAT).Magnitude < dome.Radius then
				return true
			end
		end
		return false
	end

	local length = ((goal - anchor) * FLAT).Magnitude
	local steps = math.max(math.ceil(length / CameraConfig.StepSize), 1)
	local free = 0
	for index = 1, steps do
		local fraction = index / steps
		if blocked(anchor:Lerp(goal, fraction)) then
			local low, high = free, fraction
			for _ = 1, REFINE_STEPS do
				local middle = (low + high) / 2
				if blocked(anchor:Lerp(goal, middle)) then
					high = middle
				else
					low = middle
				end
			end
			return low
		end
		free = fraction
	end
	return 1
end

-- Posisi kamera yang boleh dipakai. `anchor` = yang dilihat (karakter / kapal).
-- `keepHeight` true = geser mendatar saja, jadi kamera berubah lebih dari atas alih-alih menabrak kapal.
function FogCamera.limit(anchor: Vector3, position: Vector3, dt: number, keepHeight: boolean): Vector3
	local distance = (position - anchor).Magnitude
	if distance < CameraConfig.MinDistance then
		cut = 0
		return position
	end
	local wanted = distance * (1 - freeFraction(anchor, position))
	cut = math.min(math.max(wanted, cut * math.exp(-CameraConfig.ReturnSpeed * dt)), distance)
	if cut < 0.01 then
		cut = 0
		return position
	end
	local result = anchor:Lerp(position, 1 - cut / distance)
	return if keepHeight then Vector3.new(result.X, position.Y, result.Z) else result
end

return FogCamera
