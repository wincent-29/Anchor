--!strict
-- FogController (klien): 4 tipe kabut + notifikasi progres (vault Design/Map_and_Exploration bagian 3).
-- * Tipe 0: bening. Layer yang sudah selesai (termasuk Fort) dan radius sekitar Beacon yang menyala.
-- * Tipe 1: kabut tipis di seluruh laut layer yang sedang dijelajahi (Lighting.Atmosphere).
-- * Tipe 2: Fog/IslandFog. Tipe 3: Fog/BoundaryFog.
-- * Toast singkat: Beacon menyala, layer terbuka, Final Island terbuka, kapal menabrak kabut tipe 3.
-- Kontrak UI final: ScreenGui "FogHud" > TextLabel "Toast".

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local BoundaryFog = require(script.Parent.Parent.Fog.BoundaryFog)
local IslandFog = require(script.Parent.Parent.Fog.IslandFog)

local WorldConfig = Config.World
local FogConfig = WorldConfig.Fog

local localPlayer = Players.LocalPlayer

local FogController = {}

local atmosphere: Atmosphere
local baseDensity = 0.3
local baseHaze = 1
local baseColor = Color3.new(1, 1, 1)
local density = 0.3
local haze = 1
local toastLabel: TextLabel
local toastToken = 0
local boundaryWarned = false

-- ===== Toast =====

local function toast(text: string)
	toastToken += 1
	local token = toastToken
	toastLabel.Text = text
	toastLabel.Visible = true
	toastLabel.TextTransparency = 1
	toastLabel.BackgroundTransparency = 1
	TweenService:Create(toastLabel, TweenInfo.new(0.25), { TextTransparency = 0, BackgroundTransparency = 0.25 }):Play()
	task.delay(3, function()
		if token ~= toastToken then
			return
		end
		local fade =
			TweenService:Create(toastLabel, TweenInfo.new(0.4), { TextTransparency = 1, BackgroundTransparency = 1 })
		fade:Play()
		fade.Completed:Wait()
		if token == toastToken then
			toastLabel.Visible = false
		end
	end)
end

-- ===== Keadaan dunia =====

local function hexRadius(): number
	return (Workspace:GetAttribute("HexRadius") or WorldConfig.Map.HexRadius) :: number
end

local unlockedLayer = WorldProgress.unlockedLayer

local function resetBoundary()
	local layerCount = Workspace:GetAttribute("MapLayerCount") :: number?
	if layerCount then
		BoundaryFog.setLayer(unlockedLayer(), layerCount, hexRadius())
	end
end

-- Posisi pemain, bukan kamera: kamera kemudi & meriam terbang jauh dari kapal.
local function viewerPosition(camera: Camera): Vector3
	local character = localPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root.Position else camera.CFrame.Position
end

-- ===== Udara (tipe 0, 1, dan bagian dalam tipe 2) =====

local function nearLitBeacon(position: Vector3): boolean
	local clearRadius = hexRadius() * FogConfig.ClearRadiusRatio
	for _, island in IslandFog.islands() do
		if island:GetAttribute("Lit") == true then
			local delta = ((island:GetAttribute("Center") :: Vector3) - position) * Vector3.new(1, 0, 1)
			if delta.Magnitude <= clearRadius then
				return true
			end
		end
	end
	return false
end

local function airAt(position: Vector3): (number, number)
	if IslandFog.covers(position) then
		return FogConfig.InsideIsland.Density, FogConfig.InsideIsland.Haze
	end
	local layer = HexGrid.layerAt(position.X, position.Z, hexRadius())
	local unlocked = unlockedLayer()
	-- FinalUnlocked = semua Beacon biasa menyala, jadi layer terakhir pun sudah selesai.
	local finished = layer == 1 or layer < unlocked or (layer == unlocked and Workspace:GetAttribute("FinalUnlocked"))
	if finished or nearLitBeacon(position) then
		return baseDensity, baseHaze
	end
	return FogConfig.Sea.Density, FogConfig.Sea.Haze
end

local function approach(current: number, target: number, step: number): number
	return if current < target then math.min(current + step, target) else math.max(current - step, target)
end

local function localHelmShip(): BasePart?
	local found: BasePart? = nil
	ShipSimulation.forEachShip(function(model, hull)
		local folder = ReplicatedStorage:FindFirstChild(ShipSimulation.ControlsFolder)
		local control = folder and folder:FindFirstChild(model.Name)
		if control and control:GetAttribute("HelmUserId") == localPlayer.UserId then
			found = hull
		end
	end)
	return found
end

local function onRender(dt: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local viewer = viewerPosition(camera)
	IslandFog.step(dt, unlockedLayer(), viewer)
	BoundaryFog.step(dt, hexRadius())

	local targetDensity, targetHaze = airAt(viewer)
	local step = dt / FogConfig.AirBlendSeconds
	density = approach(density, targetDensity, step * math.abs(FogConfig.Sea.Density - baseDensity))
	haze = approach(haze, targetHaze, step * math.abs(FogConfig.Sea.Haze - baseHaze))
	local underwater = OceanRenderer.isUnderwater()
	atmosphere.Density = if underwater then FogConfig.Underwater.Density else density
	atmosphere.Haze = if underwater then FogConfig.Underwater.Haze else haze
	-- Terrain Water memberi kabut air bawaan Roblox bila tidak bening penuh; dari atas harus tetap tak terlihat.
	Workspace.Terrain.WaterTransparency = if underwater then FogConfig.Underwater.WaterTransparency else 1
	atmosphere.Color = if underwater then FogConfig.Underwater.Color else baseColor

	local hull = localHelmShip()
	local atBoundary = hull ~= nil and hull:GetAttribute("AtBoundary") == true
	if atBoundary and not boundaryWarned then
		toast("Thick fog blocks the way. Light every Beacon to sail further!")
	end
	boundaryWarned = atBoundary
end

-- ===== Init =====

local function watchBeacon(beacon: Instance)
	beacon:GetAttributeChangedSignal("Lit"):Connect(function()
		if beacon:GetAttribute("Lit") == true then
			toast(if beacon:GetAttribute("IsFinal") == true then "The Final Beacon blazes!" else "Beacon lit!")
		end
	end)
end

function FogController:Start()
	local existing = Lighting:FindFirstChildOfClass("Atmosphere")
	if existing then
		atmosphere = existing
	else
		atmosphere = Instance.new("Atmosphere")
		atmosphere.Parent = Lighting
	end
	baseDensity = atmosphere.Density
	baseHaze = atmosphere.Haze
	baseColor = atmosphere.Color
	density, haze = baseDensity, baseHaze

	local fogFolder = Instance.new("Folder")
	fogFolder.Name = "ClientFog"
	fogFolder.Parent = Workspace
	BoundaryFog.start(fogFolder)
	IslandFog.start(fogFolder)

	local gui = Greybox.screen("FogHud")
	toastLabel = Greybox.label("Toast", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 84),
		Size = UDim2.fromOffset(420, 40),
		BackgroundTransparency = 1,
		TextTransparency = 1,
		Visible = false,
	}, gui)
	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	local lastLayer = WorldProgress.unlockedLayer()
	Workspace:GetAttributeChangedSignal("UnlockedLayer"):Connect(function()
		local layer = WorldProgress.unlockedLayer()
		if layer > lastLayer then
			toast(`Layer {layer} unlocked! The fog lifts...`)
		end
		lastLayer = layer
		resetBoundary()
	end)
	Workspace:GetAttributeChangedSignal("MapLayerCount"):Connect(resetBoundary)
	Workspace:GetAttributeChangedSignal("FinalUnlocked"):Connect(function()
		if Workspace:GetAttribute("FinalUnlocked") == true then
			toast("The Final Island has been revealed!")
		end
	end)

	CollectionService:GetInstanceAddedSignal("Beacon"):Connect(watchBeacon)
	for _, beacon in CollectionService:GetTagged("Beacon") do
		watchBeacon(beacon)
	end

	resetBoundary()
	RunService.RenderStepped:Connect(onRender)
end

return FogController
