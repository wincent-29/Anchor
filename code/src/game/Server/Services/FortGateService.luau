--!strict
-- FortGateService: gerbang Fortress. Pemain membuka/menutup (E) dan menambal dengan Wood (R); musuh darat dan peluru
-- kapal musuh bisa menghancurkannya. Gerbang hancur = terbuka sampai ditambal. Letak & angka: FortGatesConfig.
-- Kontrak: Workspace.World.Landmasses.Fortress > Folder "Gates" > Model "<Id>" (Attribute Open, Broken, Health,
--   MaxHealth) > Part "Door" (Tag "HullHole": teks tambal diurus HullController; Attribute Level, Place, WoodPerLevel)
--   > Attachment "OpenSpot" > "GatePrompt", "RepairSpot" > "RepairPrompt", PathfindingModifier. Daun bermodel: World/GateLeaves.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ConfigTypes = require(ReplicatedStorage.Shared.Config.FortGatesConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)
local Barriers = require(script.Parent.Parent.Enemies.Barriers)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local Route = require(script.Parent.Parent.Enemies.Route)
local FortMath = require(script.Parent.Parent.Fort.FortMath)
local Compartments = require(script.Parent.Parent.World.Compartments)
local GateLeaves = require(script.Parent.Parent.World.GateLeaves)
local GateMarks = require(script.Parent.Parent.World.GateMarks)
local WoodRepair = require(script.Parent.Parent.World.WoodRepair)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local CombatService = require(script.Parent.CombatService)
local WorldService = require(script.Parent.WorldService)

local GatesConfig = Config.FortGates
local RepairConfig = Config.Hull.Repair -- tombol, lama menahan

local TEXT = {
	Open = "Open",
	Close = "Close",
	Closed = "%s\n%d / %d",
	Opened = "%s (open)\n%d / %d",
	Broken = "%s\nDESTROYED",
}

type Gate = {
	Info: ConfigTypes.Gate,
	Model: Model,
	Door: BasePart,
	Parts: Compartments.Compartments,
	Open: boolean,
	NextToggle: number,
	Label: TextLabel,
	OpenPrompt: ProximityPrompt,
	RepairPrompt: ProximityPrompt,
	OpenSpot: Attachment,
	RepairSpot: Attachment,
	Modifier: PathfindingModifier,
	HasLeaves: boolean, -- daun gerbang sudah bermodel, jadi Door tidak terlihat
}

local FortGateService = {}

local gates: { Gate } = {}

local function isBlocking(gate: Gate): boolean
	return not gate.Open and gate.Parts:health() > 0
end

-- Titik tombol relatif tengah Door, `side` studs ke samping.
local function promptSpot(info: ConfigTypes.Gate, side: number): Vector3
	return Vector3.new(side, GatesConfig.PromptHeight - info.Size.Y / 2, 0)
end

local function addSpot(door: BasePart, name: string, position: Vector3): Attachment
	local spot = Instance.new("Attachment")
	spot.Name = name
	spot.Position = position
	spot.Parent = door
	return spot
end

local function refresh(gate: Gate)
	local health, maxHealth = math.ceil(gate.Parts:health()), math.round(gate.Parts:maxHealth())
	local broken = health <= 0
	local blocking = isBlocking(gate)
	local door, model = gate.Door, gate.Model
	door.CanCollide = blocking
	door.CanQuery = blocking
	door.Transparency = if broken or gate.HasLeaves then 1 elseif gate.Open then GatesConfig.OpenTransparency else 0
	gate.Modifier.Label = if blocking then Route.ClosedLabel else ""
	model:SetAttribute("Open", gate.Open)
	model:SetAttribute("Broken", broken)
	model:SetAttribute("Health", health)
	model:SetAttribute("MaxHealth", maxHealth)
	local level = gate.Parts:level(1)
	door:SetAttribute("Level", level)
	GateMarks.update(model, gate.Info, if broken then 0 else level)
	gate.RepairPrompt.Enabled = level > 0
	gate.OpenPrompt.Enabled = not broken
	gate.RepairSpot.Position = promptSpot(gate.Info, if broken then 0 else GatesConfig.RepairSide)
	gate.OpenPrompt.ActionText = if gate.Open then TEXT.Close else TEXT.Open
	local text = if broken then TEXT.Broken elseif gate.Open then TEXT.Opened else TEXT.Closed
	gate.Label.Text = text:format(gate.Info.DisplayName, health, maxHealth)
end

local function canUse(player: Player, spot: Attachment): boolean
	return Interaction.canUse(player, spot.WorldPosition, GatesConfig.ActivationDistance)
end

local function toggle(player: Player, gate: Gate)
	local now = os.clock()
	if now < gate.NextToggle or gate.Parts:health() <= 0 or not canUse(player, gate.OpenSpot) then
		return
	end
	gate.NextToggle = now + GatesConfig.ToggleCooldown
	gate.Open = not gate.Open
	refresh(gate)
end

-- Gerbang hancur yang ditambal langsung berdiri lagi dalam keadaan tertutup.
local function repair(player: Player, gate: Gate)
	local level = gate.Parts:level(1)
	if level <= 0 or not canUse(player, gate.RepairSpot) then
		return
	end
	local fixed = WoodRepair.pay(player, level, GatesConfig.WoodPerLevel)
	if fixed > 0 then
		gate.Parts:patch(1, fixed)
		refresh(gate)
	end
end

local function damage(gate: Gate, amount: number)
	if gate.Parts:health() <= 0 then
		return
	end
	gate.Parts:hit(Vector3.zero, amount)
	if gate.Parts:health() <= 0 then
		gate.Open = false
		Net.event("GameNotify"):FireAllClients({ Type = "GateBroken", Gate = gate.Info.DisplayName })
	end
	refresh(gate)
end

local function createGate(info: ConfigTypes.Gate, top: CFrame, parent: Instance): Gate
	local model = Instance.new("Model")
	model.Name = info.Id
	local door = Instance.new("Part")
	door.Name = "Door"
	door.Anchored = true
	door.Size = info.Size
	door.Color = GatesConfig.Color
	door.Material = Enum.Material.SmoothPlastic
	door.CollisionGroup = EnemyFactory.GateGroup
	door.CFrame = top
		* CFrame.new(info.Position + Vector3.new(0, info.Size.Y / 2, 0))
		* CFrame.Angles(0, math.rad(info.Yaw), 0)
	door:SetAttribute("Place", info.DisplayName)
	door:SetAttribute("WoodPerLevel", GatesConfig.WoodPerLevel)
	local modifier = Instance.new("PathfindingModifier")
	modifier.PassThrough = true
	modifier.Parent = door

	local openSpot = addSpot(door, "OpenSpot", promptSpot(info, 0))
	local repairSpot = addSpot(door, "RepairSpot", promptSpot(info, GatesConfig.RepairSide))
	local gate: Gate = {
		Info = info,
		Model = model,
		Door = door,
		Parts = Compartments.new({ Vector3.zero }, GatesConfig.Health, GatesConfig.DamageLevels),
		Open = GatesConfig.StartsOpen,
		NextToggle = 0,
		Label = WorldLabel.create(door, "", {
			Height = info.Size.Y / 2 + GatesConfig.LabelHeight,
			MaxDistance = GatesConfig.LabelDistance,
			Lines = 2,
		}),
		OpenSpot = openSpot,
		RepairSpot = repairSpot,
		OpenPrompt = Prompts.create(openSpot, {
			Name = "GatePrompt",
			ObjectText = info.DisplayName,
			MaxActivationDistance = GatesConfig.ActivationDistance,
		}),
		RepairPrompt = Prompts.create(repairSpot, {
			Name = "RepairPrompt",
			ObjectText = info.DisplayName,
			ActionText = "Repair",
			HoldDuration = RepairConfig.HoldDuration,
			MaxActivationDistance = GatesConfig.ActivationDistance,
		}),
		Modifier = modifier,
		HasLeaves = GateLeaves.attach(model, info, top),
	}
	gate.OpenPrompt.Triggered:Connect(function(player)
		toggle(player, gate)
	end)
	gate.RepairPrompt.Triggered:Connect(function(player)
		repair(player, gate)
	end)
	gate.Parts:setLevel(1, GatesConfig.StartLevel)
	door.Parent = model
	model.PrimaryPart = door
	refresh(gate)
	CollectionService:AddTag(door, "HullHole")
	model.Parent = parent

	CombatService:Register(model, {
		Team = "Crew",
		Damage = function(amount)
			damage(gate, amount)
			return false
		end,
	})
	Barriers.add({
		Part = door,
		IsBlocking = function()
			return isBlocking(gate)
		end,
		Damage = function(amount)
			damage(gate, amount)
		end,
	})
	return gate
end

-- Workshop: HP maksimum gerbang naik bersama bagian tembok.
function FortGateService:SetHealthBonus(percent: number)
	for _, gate in gates do
		gate.Parts:setSectionHealth(FortMath.sectionHealth(GatesConfig.Health, percent))
		refresh(gate)
	end
end

-- Alat uji (DevService): `open` nil = perbaiki semua & tutup.
function FortGateService:SetAll(open: boolean?)
	for _, gate in gates do
		if open == nil then
			gate.Parts:reset()
		end
		gate.Open = open == true
		refresh(gate)
	end
end

-- Alat uji (DevService): kerusakan awal sesi.
function FortGateService:ResetToStart()
	for _, gate in gates do
		gate.Parts:setLevel(1, GatesConfig.StartLevel)
		gate.Open = GatesConfig.StartsOpen
		refresh(gate)
	end
end

function FortGateService:Init()
	EnemyFactory.ensureCollisionGroups()
end

function FortGateService:Start()
	local folder = Instance.new("Folder")
	folder.Name = "Gates"
	folder.Parent = WorldService:GetFortress()
	local top = WorldService:GetFortressTop()
	for _, info in GatesConfig.Gates do
		table.insert(gates, createGate(info, top, folder))
	end
end

return FortGateService
