--!strict
-- BeaconService: penanda progres pulau & pembuka layer (vault Design/Map_and_Exploration bagian 3 & 5).
-- * Fort Beacon (Layer 1) menyala -> Layer 2 terbuka. Semua Beacon Layer N menyala -> Layer N + 1 terbuka.
-- * Final Island terkunci: Beacon-nya baru bisa dinyalakan setelah SEMUA Beacon lain menyala.
-- * Requirement sementara = tahan ProximityPrompt (placeholder sampai misi pulau ada). Server memvalidasi
--   status, layer terbuka, dan jarak karakter (jangan percaya klien).
-- Sinyal BeaconService.Lit: pemain menyalakan satu Beacon (alat uji DEV tidak memicunya).
-- Kontrak: Part Tag "Beacon" (Attribute Layer, IsFinal, Lit); Model pulaunya juga mendapat Attribute Lit.
--   Attribute Workspace: UnlockedLayer, FinalUnlocked.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local WorldService = require(script.Parent.WorldService)

local BeaconConfig = Config.World.Beacon

local BeaconService = {}

local litEvent = Instance.new("BindableEvent")
BeaconService.Lit = litEvent.Event

local prompts: { [BasePart]: ProximityPrompt } = {}

local unlockedLayer = WorldProgress.unlockedLayer

local function beacons(): { BasePart }
	local list: { BasePart } = {}
	for _, instance in CollectionService:GetTagged(WorldService.BeaconTag) do
		if instance:IsA("BasePart") and instance:IsDescendantOf(Workspace) then
			table.insert(list, instance)
		end
	end
	return list
end

local function allOthersLit(): boolean
	for _, beacon in beacons() do
		if beacon:GetAttribute("IsFinal") ~= true and beacon:GetAttribute("Lit") ~= true then
			return false
		end
	end
	return true
end

local function canLight(beacon: BasePart): boolean
	if beacon:GetAttribute("Lit") == true then
		return false
	end
	if ((beacon:GetAttribute("Layer") or 1) :: number) > unlockedLayer() then
		return false
	end
	if beacon:GetAttribute("IsFinal") == true and not allOthersLit() then
		return false
	end
	return true
end

local function refreshPrompts()
	for beacon, prompt in prompts do
		prompt.Enabled = beacon.Parent ~= nil and canLight(beacon)
	end
end

-- Buka layer berikutnya selama semua Beacon (non-Final) di layer terbuka sudah menyala.
local function updateProgress()
	local mapLayers = Workspace:GetAttribute("MapLayerCount") :: number?
	if not mapLayers then
		-- Peta belum dibangun (sesi belum terikat): progres dicek ulang saat MapReady.
		refreshPrompts()
		return
	end
	local maxLayer = mapLayers
	local layer = unlockedLayer()
	while layer < maxLayer do
		local complete = true
		local any = false
		for _, beacon in beacons() do
			if beacon:GetAttribute("Layer") == layer and beacon:GetAttribute("IsFinal") ~= true then
				any = true
				if beacon:GetAttribute("Lit") ~= true then
					complete = false
					break
				end
			end
		end
		if not complete or not any then
			break
		end
		layer += 1
		Workspace:SetAttribute("UnlockedLayer", layer)
		print(`[Beacon] Layer {layer} terbuka`)
	end
	if layer >= maxLayer and allOthersLit() and Workspace:GetAttribute("FinalUnlocked") ~= true then
		Workspace:SetAttribute("FinalUnlocked", true)
		print("[Beacon] Final Island terbuka")
	end
	refreshPrompts()
end

local function setLit(beacon: BasePart, lit: boolean)
	beacon:SetAttribute("Lit", lit)
	local land = beacon.Parent
	if land then
		land:SetAttribute("Lit", lit)
	end
end

-- GREYBOX visual menyala (Design Backlog GM-06): Neon + PointLight + Fire native.
local function light(beacon: BasePart)
	setLit(beacon, true)
	beacon.Color = BeaconConfig.LitColor
	beacon.Material = Enum.Material.Neon
	local glow = Instance.new("PointLight")
	glow.Name = "BeaconLight"
	glow.Color = BeaconConfig.LitColor
	glow.Range = BeaconConfig.LightRange
	glow.Brightness = BeaconConfig.LightBrightness
	glow.Parent = beacon
	local fire = Instance.new("Fire")
	fire.Name = "BeaconFire"
	fire.Size = 8
	fire.Heat = 12
	fire.Parent = beacon
end

local function unlight(beacon: BasePart)
	setLit(beacon, false)
	beacon.Color = BeaconConfig.UnlitColor
	beacon.Material = Enum.Material.Wood
	for _, name in { "BeaconLight", "BeaconFire" } do
		local effect = beacon:FindFirstChild(name)
		if effect then
			effect:Destroy()
		end
	end
end

local function onTriggered(beacon: BasePart, player: Player)
	if not canLight(beacon) then
		return
	end
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or humanoid.SeatPart then
		return
	end
	-- Toleransi kecil di atas jarak prompt untuk latensi.
	if (root.Position - beacon.Position).Magnitude > BeaconConfig.ActivationDistance + 6 then
		return
	end
	light(beacon)
	local island = beacon.Parent
	print(`[Beacon] {player.Name} menyalakan Beacon {if island then island.Name else "?"}`)
	updateProgress()
	litEvent:Fire()
end

local function setup(instance: Instance)
	if not instance:IsA("BasePart") or prompts[instance] then
		return
	end
	local beacon = instance :: BasePart
	local isFinal = beacon:GetAttribute("IsFinal") == true
	local prompt = Prompts.create(beacon, {
		Name = "LightPrompt",
		ActionText = "Light Beacon",
		ObjectText = if isFinal then "Final Beacon" else "Beacon",
		HoldDuration = BeaconConfig.HoldDuration,
		MaxActivationDistance = BeaconConfig.ActivationDistance,
		Enabled = canLight(beacon),
	})
	prompts[beacon] = prompt
	prompt.Triggered:Connect(function(player)
		onTriggered(beacon, player)
	end)
end

-- Alat uji (DevService): paksa progres ke `layer` (maju atau mundur). Beacon di layer sebelumnya menyala, sisanya
-- padam. `final` = semua Beacon biasa menyala dan Final Island terbuka.
function BeaconService:SetProgress(layer: number, final: boolean)
	for _, beacon in beacons() do
		local isFinal = beacon:GetAttribute("IsFinal") == true
		local lit = not isFinal and (final or (beacon:GetAttribute("Layer") :: number) < layer)
		if lit ~= (beacon:GetAttribute("Lit") == true) then
			if lit then
				light(beacon)
			else
				unlight(beacon)
			end
		end
	end
	Workspace:SetAttribute("FinalUnlocked", final)
	Workspace:SetAttribute("UnlockedLayer", layer)
	refreshPrompts()
end

function BeaconService:Init()
	Workspace:SetAttribute("UnlockedLayer", 1)
	Workspace:SetAttribute("FinalUnlocked", false)

	CollectionService:GetInstanceAddedSignal(WorldService.BeaconTag):Connect(setup)
	CollectionService:GetInstanceRemovedSignal(WorldService.BeaconTag):Connect(function(instance)
		if instance:IsA("BasePart") then
			prompts[instance] = nil
		end
	end)
	WorldService.MapReady:Connect(function()
		-- Tag ditambah sebelum parent; pastikan semua Beacon peta baru terpasang prompt.
		for _, instance in CollectionService:GetTagged(WorldService.BeaconTag) do
			setup(instance)
		end
		updateProgress()
	end)
end

function BeaconService:Start()
	for _, instance in CollectionService:GetTagged(WorldService.BeaconTag) do
		setup(instance)
	end
	refreshPrompts()
end

return BeaconService
