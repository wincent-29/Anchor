--!strict
-- FortressService: HP Fortress dan perbaikannya dengan Wood. Damage lewat CombatService (tim "Crew"), sama seperti
-- kapal pemain. Aggressive Wave tidak bisa menurunkan HP di bawah Config.Fortress.RaidHealthFloor; Fortress hancur =
-- kalah baru berlaku saat Final Siege dibuat.
-- Kontrak: Attribute Workspace "FortressHealth" & "FortressMaxHealth"; Part "RepairPost" > ProximityPrompt
--   "FortressRepairPrompt" di Workspace.World.Props. Gagal: GameNotify { Type = "RepairFailed", Error = "NoWood" }.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CombatService = require(script.Parent.CombatService)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local InventoryService = require(script.Parent.InventoryService)
local WorldService = require(script.Parent.WorldService)

local FortressConfig = Config.Fortress
local RepairConfig = FortressConfig.Repair
local WOOD = "Wood"

local FortressService = {}

local health = FortressConfig.MaxHealth
local prompt: ProximityPrompt? = nil

local function setHealth(value: number)
	health = math.clamp(value, 0, FortressConfig.MaxHealth)
	Workspace:SetAttribute("FortressHealth", health)
	if prompt then
		prompt.Enabled = health < FortressConfig.MaxHealth
	end
end

local function onRepair(player: Player, post: BasePart)
	local reach = RepairConfig.ActivationDistance + RepairConfig.DistanceTolerance
	if
		not GameSessionService:IsMember(player)
		or CharacterCheck.isSeated(player)
		or not CharacterCheck.isNear(player, post.Position, reach)
		or health >= FortressConfig.MaxHealth
	then
		return
	end
	local needed = math.ceil((FortressConfig.MaxHealth - health) / RepairConfig.HealthPerWood)
	local wood = math.min(needed, RepairConfig.WoodPerUse, InventoryService:GetAmount(player, WOOD))
	if wood <= 0 then
		Net.event("GameNotify"):FireClient(player, { Type = "RepairFailed", Error = "NoWood" })
		return
	end
	if InventoryService:Remove(player, WOOD, wood) then
		setHealth(health + wood * RepairConfig.HealthPerWood)
		PlayerDataService:IncrementStat(player, "Repairs", wood)
	end
end

local function buildPost(ground: BasePart)
	local size = FortressConfig.Post.Size
	local post = Instance.new("Part")
	post.Name = "RepairPost"
	post.Anchored = true
	post.Size = size
	post.Color = FortressConfig.Post.Color
	post.Material = Enum.Material.Wood
	post.CFrame = ground.CFrame * CFrame.new(RepairConfig.Offset + Vector3.new(0, (ground.Size.Y + size.Y) / 2, 0))

	local repair = Instance.new("ProximityPrompt")
	repair.Name = "FortressRepairPrompt"
	repair.ActionText = `Repair (up to {RepairConfig.WoodPerUse} Wood)`
	repair.ObjectText = "Fortress"
	repair.KeyboardKeyCode = RepairConfig.Key
	repair.HoldDuration = RepairConfig.HoldDuration
	repair.MaxActivationDistance = RepairConfig.ActivationDistance
	repair.RequiresLineOfSight = false
	repair.Parent = post
	repair.Triggered:Connect(function(player)
		onRepair(player, post)
	end)
	prompt = repair
	post.Parent = ContainerService:GetPropsFolder()
end

function FortressService:Init()
	Workspace:SetAttribute("FortressMaxHealth", FortressConfig.MaxHealth)
	setHealth(health)
end

function FortressService:Start()
	local fortress = WorldService:GetFortress()
	buildPost(fortress.PrimaryPart :: BasePart)
	setHealth(health)
	CombatService:Register(fortress, {
		Team = "Crew",
		Damage = function(amount)
			local floor = FortressConfig.MaxHealth * FortressConfig.RaidHealthFloor
			setHealth(math.max(health - amount, math.min(health, floor)))
			return false
		end,
	})
end

-- Alat uji (DevService): `ratio` 0..1 dari HP maksimum.
function FortressService:SetHealthRatio(ratio: number)
	setHealth(FortressConfig.MaxHealth * ratio)
end

return FortressService
