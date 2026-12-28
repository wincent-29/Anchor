--!strict
-- BeaconService: penanda progres pulau & pembuka layer (vault Design/Map_and_Exploration bagian 3 & 5).
-- * Fort Beacon (Layer 1) menyala -> Layer 2 terbuka. Semua Beacon Layer N menyala -> Layer N + 1 terbuka.
-- * Final Island terkunci: Beacon-nya baru bisa dinyalakan setelah SEMUA Beacon lain menyala.
-- * Requirement sementara = tahan ProximityPrompt (placeholder sampai misi pulau ada). Server memvalidasi
--   status, layer terbuka, dan jarak karakter (jangan percaya klien).
-- Sinyal BeaconService.Lit(beacon): pemain menyalakan satu Beacon (alat uji SetProgress tidak memicunya).
-- SetLocked(beacon, locked): kunci quest (Attribute MissionLocked); selama terkunci tidak bisa dinyalakan.
-- Beacon di contoh pulau (Attribute Showcase) bisa dinyalakan, tetapi tidak dihitung ke progres layer.
-- Kontrak: Part Tag "Beacon" (Attribute Layer, IsFinal, Lit); Model pulaunya juga mendapat Attribute Lit dan
--   BeaconCharging (tombolnya sedang ditahan). Semua tampilannya di klien: BeaconController.
--   Attribute Workspace: UnlockedLayer, FinalUnlocked.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local Interaction = require(script.Parent.Parent.Interaction)
local Monolith = require(script.Parent.Parent.World.Monolith)
local WorldService = require(script.Parent.WorldService)

local BeaconConfig = Config.Beacon

local BeaconService = {}

local litEvent = Instance.new("BindableEvent")
BeaconService.Lit = litEvent.Event

local prompts: { [BasePart]: ProximityPrompt } = {}
local holders: { [BasePart]: { [Player]: boolean } } = {} -- yang sedang menahan tombolnya

local unlockedLayer = WorldProgress.unlockedLayer

local function beacons(): { BasePart }
	local list: { BasePart } = {}
	for _, instance in CollectionService:GetTagged(WorldService.BeaconTag) do
		if
			instance:IsA("BasePart")
			and instance:IsDescendantOf(Workspace)
			and instance:GetAttribute("Showcase") ~= true
		then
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
	if beacon:GetAttribute("Lit") == true or beacon:GetAttribute("MissionLocked") == true then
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
	table.clear(holders[beacon] or {})
	local land = beacon.Parent
	if land then
		land:SetAttribute("Lit", lit)
		land:SetAttribute("BeaconCharging", false)
	end
end

-- Celah batu tetap menyala selama masih ada yang menahan, walau temannya sudah melepas.
local function setHolding(beacon: BasePart, player: Player, holding: boolean)
	local list = holders[beacon]
	local land = beacon.Parent
	if not list or not land then
		return
	end
	list[player] = if holding then true else nil
	land:SetAttribute("BeaconCharging", next(list) ~= nil and canLight(beacon))
end

local function onTriggered(beacon: BasePart, player: Player)
	local spot = beacon:FindFirstChild(Monolith.PromptSpot) :: Attachment
	if not canLight(beacon) or not Interaction.canUse(player, spot.WorldPosition, BeaconConfig.ActivationDistance) then
		return
	end
	setLit(beacon, true)
	local island = beacon.Parent
	print(`[Beacon] {player.Name} menyalakan Beacon {if island then island.Name else "?"}`)
	updateProgress()
	if beacon:GetAttribute("Showcase") ~= true then
		litEvent:Fire(beacon)
	end
end

local function setup(instance: Instance)
	if not instance:IsA("BasePart") or prompts[instance] then
		return
	end
	local beacon = instance :: BasePart
	local isFinal = beacon:GetAttribute("IsFinal") == true
	local prompt = Prompts.create(beacon:FindFirstChild(Monolith.PromptSpot) :: Attachment, {
		Name = "LightPrompt",
		ActionText = "Light Beacon",
		ObjectText = if isFinal then "Final Beacon" else "Beacon",
		HoldDuration = BeaconConfig.HoldDuration,
		MaxActivationDistance = BeaconConfig.ActivationDistance,
		Enabled = canLight(beacon),
	})
	prompts[beacon] = prompt
	holders[beacon] = {}
	prompt.Triggered:Connect(function(player)
		onTriggered(beacon, player)
	end)
	prompt.PromptButtonHoldBegan:Connect(function(player)
		setHolding(beacon, player, true)
	end)
	prompt.PromptButtonHoldEnded:Connect(function(player)
		setHolding(beacon, player, false)
	end)
end

-- Kunci quest pulau. Tombolnya hilang sampai dibuka lagi.
function BeaconService:SetLocked(beacon: BasePart, locked: boolean)
	beacon:SetAttribute("MissionLocked", locked)
	if locked then
		table.clear(holders[beacon] or {})
		local land = beacon.Parent
		if land then
			land:SetAttribute("BeaconCharging", false)
		end
	end
	refreshPrompts()
end

-- Alat uji (DevService): nyalakan tanpa menahan tombol, dengan akibat yang sama seperti dinyalakan pemain.
function BeaconService:Light(beacon: BasePart)
	if beacon:GetAttribute("Lit") == true then
		return
	end
	setLit(beacon, true)
	updateProgress()
	if beacon:GetAttribute("Showcase") ~= true then
		litEvent:Fire(beacon)
	end
end

-- Padamkan lagi satu Beacon tanpa mengubah layer (quest contoh pulau diulang dari panel DEV).
function BeaconService:Extinguish(beacon: BasePart)
	setLit(beacon, false)
	refreshPrompts()
end

-- Alat uji (DevService): paksa progres ke `layer` (maju atau mundur). Beacon di layer sebelumnya menyala, sisanya
-- padam. `final` = semua Beacon biasa menyala dan Final Island terbuka.
function BeaconService:SetProgress(layer: number, final: boolean)
	for _, beacon in beacons() do
		local isFinal = beacon:GetAttribute("IsFinal") == true
		local lit = not isFinal and (final or (beacon:GetAttribute("Layer") :: number) < layer)
		if lit ~= (beacon:GetAttribute("Lit") == true) then
			setLit(beacon, lit)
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
			holders[instance] = nil
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		for beacon, list in holders do
			if list[player] then
				setHolding(beacon, player, false)
			end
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
