--!strict
-- FogController (klien): 2 jenis kabut + notifikasi progres (vault Design/Map_and_Exploration bagian 3).
-- * Boundary Fog: dinding kabut GREYBOX di setiap sisi sel layer terbuka yang berbatasan dengan sel terkunci
--   (Design Backlog GM-07). Dorongan fisiknya ada di ShipSimulation (Server Authority), ini hanya visual.
-- * Exploration Fog: Lighting.Atmosphere menebal di laut yang belum "terang"; bening di Fort (Layer 1) dan
--   dalam radius Beacon yang sudah menyala.
-- * Toast singkat: Beacon menyala, layer terbuka, Final Island terbuka, kapal menabrak Boundary Fog.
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
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)

local WorldConfig = Config.World
local FogConfig = WorldConfig.Fog

local localPlayer = Players.LocalPlayer

local FogController = {}

local wallFolder: Folder
local atmosphere: Atmosphere
local baseDensity = 0.3
local baseHaze = 1
local fogAlpha = 0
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

-- ===== Boundary Fog (dinding visual) =====

local function hexRadius(): number
	return (Workspace:GetAttribute("HexRadius") or WorldConfig.Map.HexRadius) :: number
end

local function rebuildWalls()
	wallFolder:ClearAllChildren()
	local layerCount = Workspace:GetAttribute("MapLayerCount") :: number?
	if not layerCount then
		return
	end
	local unlocked = math.clamp((Workspace:GetAttribute("UnlockedLayer") or 1) :: number, 1, layerCount)
	local radius = hexRadius()
	local wallHeight = FogConfig.WallHeight
	local outerRing = unlocked - 1

	-- Hanya cincin terluar yang terbuka yang bisa berbatasan dengan sel terkunci.
	for _, cell in HexGrid.ring(outerRing) do
		local center = HexGrid.toWorld(cell.Q, cell.R, radius)
		for _, n in HexGrid.neighbors(cell.Q, cell.R) do
			if HexGrid.layerOf(n.Q, n.R) > unlocked then
				local neighborCenter = HexGrid.toWorld(n.Q, n.R, radius)
				local mid = (center + neighborCenter) / 2
				local position = Vector3.new(mid.X, WorldConfig.SeaLevel + wallHeight / 2 - 12, mid.Z)
				local wall = Instance.new("Part")
				wall.Name = "BoundaryFogWall"
				wall.Anchored = true
				wall.CanCollide = false
				wall.CanQuery = false
				wall.CanTouch = false
				wall.CastShadow = false
				wall.Material = Enum.Material.SmoothPlastic
				wall.Color = FogConfig.WallColor
				wall.Transparency = FogConfig.WallTransparency
				-- Sisi hex pointy-top sepanjang R; sedikit lebih panjang agar sudut tertutup.
				wall.Size = Vector3.new(radius + 4, wallHeight, 6)
				wall.CFrame = CFrame.lookAt(position, position + (neighborCenter - center) * Vector3.new(1, 0, 1))
				wall.Parent = wallFolder
			end
		end
	end
end

-- ===== Exploration Fog =====

local function isClearAt(position: Vector3): boolean
	local radius = hexRadius()
	if HexGrid.layerAt(position.X, position.Z, radius) == 1 then
		return true
	end
	local clearRadius = radius * FogConfig.ClearRadiusRatio
	for _, beacon in CollectionService:GetTagged("Beacon") do
		if beacon:IsA("BasePart") and beacon:GetAttribute("Lit") == true then
			local delta = (beacon.Position - position) * Vector3.new(1, 0, 1)
			if delta.Magnitude <= clearRadius then
				return true
			end
		end
	end
	return false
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
	local target = if isClearAt(camera.Focus.Position) then 0 else 1
	local step = FogConfig.BlendSpeed * dt
	fogAlpha = if fogAlpha < target then math.min(fogAlpha + step, target) else math.max(fogAlpha - step, target)
	atmosphere.Density = baseDensity + (FogConfig.FogDensity - baseDensity) * fogAlpha
	atmosphere.Haze = baseHaze + (FogConfig.FogHaze - baseHaze) * fogAlpha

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

	wallFolder = Instance.new("Folder")
	wallFolder.Name = "ClientBoundaryFog"
	wallFolder.Parent = Workspace

	local gui = Instance.new("ScreenGui")
	gui.Name = "FogHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	toastLabel = Greybox.label("Toast", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 84),
		Size = UDim2.fromOffset(420, 40),
		BackgroundTransparency = 1,
		TextTransparency = 1,
		Visible = false,
	}, gui)
	gui.Parent = localPlayer:WaitForChild("PlayerGui")

	local lastLayer = (Workspace:GetAttribute("UnlockedLayer") or 1) :: number
	Workspace:GetAttributeChangedSignal("UnlockedLayer"):Connect(function()
		local layer = (Workspace:GetAttribute("UnlockedLayer") or 1) :: number
		if layer > lastLayer then
			toast(`Layer {layer} unlocked! The fog lifts...`)
		end
		lastLayer = layer
		rebuildWalls()
	end)
	Workspace:GetAttributeChangedSignal("MapLayerCount"):Connect(rebuildWalls)
	Workspace:GetAttributeChangedSignal("FinalUnlocked"):Connect(function()
		if Workspace:GetAttribute("FinalUnlocked") == true then
			toast("The Final Island has been revealed!")
		end
	end)

	CollectionService:GetInstanceAddedSignal("Beacon"):Connect(watchBeacon)
	for _, beacon in CollectionService:GetTagged("Beacon") do
		watchBeacon(beacon)
	end

	rebuildWalls()
	RunService.RenderStepped:Connect(onRender)
end

return FogController
