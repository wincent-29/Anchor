--!strict
-- FortressService: HP Fortress yang terbagi per bagian tembok. Bagian yang kena tembakan retak; retakan ditambal dengan
-- Wood, sama seperti lubang kapal. Damage lewat CombatService (tim "Crew"). Aggressive Wave tidak bisa menurunkan HP
-- di bawah Config.Fortress.RaidHealthFloor; Fortress hancur = kalah baru berlaku saat Final Siege dibuat.
-- Kontrak: Attribute Workspace "FortressHealth" & "FortressMaxHealth"; Workspace.World.Props > Part "FortCrack" (Tag
--   "HullHole": teks prompt diurus HullController; Attribute Level, Place, WoodPerLevel) > ProximityPrompt
--   "RepairPrompt". Gagal: GameNotify { Type = "RepairFailed", Error = "NoWood" }.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)
local FortMath = require(script.Parent.Parent.Fort.FortMath)
local Compartments = require(script.Parent.Parent.World.Compartments)
local DamageMark = require(script.Parent.Parent.World.DamageMark)
local FortRestore = require(script.Parent.Parent.World.FortRestore)
local WoodRepair = require(script.Parent.Parent.World.WoodRepair)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local CombatService = require(script.Parent.CombatService)
local ContainerService = require(script.Parent.ContainerService)
local WorldService = require(script.Parent.WorldService)

local FortressConfig = Config.Fortress
local CrackConfig = FortressConfig.Crack
local RepairConfig = Config.Hull.Repair -- tombol, lama menahan
local Sections = FortressConfig.Sections
local LABEL = "%s  Crack Lv %d"

type Crack = { Disc: BasePart, Label: TextLabel }

local FortressService = {}

local destroyedEvent = Instance.new("BindableEvent")
FortressService.Destroyed = destroyedEvent.Event -- saat HP menyentuh 0 selama Final Siege

local canDestroy = false
local destroyed = false

local centers: { Vector3 } = {}
for index, section in Sections do
	centers[index] = section.Center
end
local parts = Compartments.new(centers, FortressConfig.SectionHealth, FortressConfig.CrackLevels)
local cracks: { [number]: Crack } = {}

local refresh: () -> ()

local function onRepair(player: Player, index: number)
	local crack = cracks[index]
	if not crack or not Interaction.canUse(player, crack.Disc.Position, FortressConfig.Repair.ActivationDistance) then
		return
	end
	local fixed = WoodRepair.pay(player, parts:level(index), FortressConfig.Repair.WoodPerLevel)
	if fixed > 0 then
		parts:patch(index, fixed)
		refresh()
	end
end

local function createCrack(index: number): Crack
	local section = Sections[index]
	local disc = DamageMark.new("FortCrack", index * Config.Hull.Visual.RollStep)
	disc.Anchored = true
	-- Sumbu X tanda searah Normal.
	local up = if math.abs(section.Normal.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis
	local facing = CFrame.lookAlong(section.Crack + section.Normal * CrackConfig.Lift, section.Normal, up)
	disc.CFrame = WorldService:GetFortressTop() * facing * CFrame.Angles(0, math.pi / 2, 0)
	disc:SetAttribute("Place", section.DisplayName)
	disc:SetAttribute("WoodPerLevel", FortressConfig.Repair.WoodPerLevel)
	CollectionService:AddTag(disc, "HullHole")
	local prompt = Prompts.create(disc, {
		Name = "RepairPrompt",
		ActionText = "Repair",
		ObjectText = section.DisplayName,
		HoldDuration = RepairConfig.HoldDuration,
		MaxActivationDistance = FortressConfig.Repair.ActivationDistance,
	})
	prompt.Triggered:Connect(function(player)
		onRepair(player, index)
	end)
	local label = WorldLabel.create(disc, "", {
		Height = CrackConfig.LabelHeight,
		MaxDistance = CrackConfig.LabelDistance,
		OnTop = true,
	})
	return { Disc = disc, Label = label }
end

-- Samakan retakan & Attribute HP dengan keadaan sekarang.
refresh = function()
	Workspace:SetAttribute("FortressMaxHealth", math.round(parts:maxHealth()))
	Workspace:SetAttribute("FortressHealth", parts:health())
	for index, section in Sections do
		local level = parts:level(index)
		local crack = cracks[index]
		if level <= 0 then
			if crack then
				crack.Disc:Destroy()
				cracks[index] = nil
			end
			continue
		end
		if not crack then
			crack = createCrack(index)
			cracks[index] = crack
		end
		DamageMark.resize(crack.Disc, level, CrackConfig.Scale)
		crack.Disc:SetAttribute("Level", level)
		crack.Label.Text = LABEL:format(section.DisplayName, level)
		crack.Disc.Parent = ContainerService:GetPropsFolder()
	end
end

-- Kerusakan awal sesi: Fortress ditemukan terbengkalai. Dipakai juga oleh DevService.
function FortressService:ResetToStart()
	destroyed = false
	for index, section in Sections do
		parts:setLevel(index, section.StartLevel)
	end
	refresh()
end

-- Hanya Final Siege yang boleh menurunkan HP Fortress sampai 0.
function FortressService:SetCanDestroy(allowed: boolean)
	canDestroy = allowed
	if not allowed then
		destroyed = false
	end
end

function FortressService:GetHealth(): number
	return parts:health()
end

function FortressService:Start()
	local top = WorldService:GetFortressTop()
	FortressService:ResetToStart()
	local fortress = WorldService:GetFortress()
	FortRestore.observe(fortress, function(restored)
		FortRestore.dress(fortress, restored)
	end)
	CombatService:Register(fortress, {
		Team = "Crew",
		Damage = function(amount, hit)
			local floor = if canDestroy then 0 else parts:maxHealth() * FortressConfig.RaidHealthFloor
			local spare = parts:health() - floor
			if spare > 0 then
				parts:hit(top:PointToObjectSpace(hit.Position), math.min(amount, spare))
				refresh()
				if canDestroy and not destroyed and parts:health() <= 0 then
					destroyed = true
					destroyedEvent:Fire()
				end
			end
			return false
		end,
	})
end

-- Workshop: HP maksimum setiap bagian naik sekian persen. HP yang sudah hilang tidak ikut pulih.
function FortressService:SetHealthBonus(percent: number)
	parts:setSectionHealth(FortMath.sectionHealth(FortressConfig.SectionHealth, percent))
	refresh()
end

-- Alat uji (DevService): `ratio` 0..1 dari HP maksimum, rata di semua bagian.
function FortressService:SetHealthRatio(ratio: number)
	if ratio > 0 then
		destroyed = false
	end
	parts:reset(1 - ratio)
	refresh()
end

return FortressService
