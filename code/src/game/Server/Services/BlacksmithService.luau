--!strict
-- BlacksmithService: NPC Blacksmith di Fortress untuk menaikkan tier tool pemain (T1 -> T4) dengan Gold.
-- Biaya & aturan: Config.ToolUpgrades (angka di Balancing/LootAndEconomy).
-- Kontrak: Workspace.World.Props > Model "Blacksmith" (Tag "Blacksmith") > ProximityPrompt "BlacksmithPrompt".

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GoldService = require(script.Parent.GoldService)
local HotbarService = require(script.Parent.HotbarService)
local WorldService = require(script.Parent.WorldService)

local UpgradeConfig = Config.ToolUpgrades
local ToolsConfig = Config.Tools

local BLACKSMITH_TAG = "Blacksmith"
local PROMPT_NAME = "BlacksmithPrompt"

local BlacksmithService = {}

local smiths: { Model } = {}

local function fortressSpot(): CFrame
	local fortress = WorldService:GetFortress()
	local model = fortress:FindFirstChild("Model")
	local stalls = model and model:FindFirstChild("Stalls")
	local spot = stalls and stalls:FindFirstChild("BlacksmithSpot")
	if spot and spot:IsA("BasePart") then
		return CFrame.new(spot.Position.X, spot.Position.Y - spot.Size.Y / 2, spot.Position.Z) * spot.CFrame.Rotation
	end
	return WorldService:GetFortressTop() * CFrame.new(UpgradeConfig.FallbackOffset)
end

local function spawnBlacksmith(cframe: CFrame): Model
	local model = PropFactory.build("Blacksmith", cframe)
	model.Name = "Blacksmith"
	local root = model.PrimaryPart :: BasePart
	local anchor = Instance.new("Attachment")
	anchor.Name = "PromptAnchor"
	anchor.Position = Vector3.new(0, 2.5, 0)
	anchor.Parent = root
	Prompts.create(anchor, {
		Name = PROMPT_NAME,
		ActionText = "Upgrade Weapons",
		ObjectText = "Blacksmith",
		MaxActivationDistance = UpgradeConfig.PromptDistance,
	})
	CollectionService:AddTag(model, BLACKSMITH_TAG)
	model.Parent = ContainerService:GetPropsFolder()
	table.insert(smiths, model)
	return model
end

local function resolve(player: Player, model: Instance): (Model?, string?)
	for _, smith in smiths do
		if smith == model and smith.Parent then
			local reach = UpgradeConfig.CloseDistance + UpgradeConfig.DistanceTolerance
			if CharacterCheck.isNear(player, smith:GetPivot().Position, reach) then
				return smith, nil
			end
			return nil, "TooFar"
		end
	end
	return nil, "Invalid"
end

-- request = { Blacksmith: Model, Slot: number }.
function BlacksmithService:Upgrade(player: Player, request: any): (boolean, string?)
	local smith, problem = resolve(player, request.Blacksmith)
	if not smith then
		return false, problem
	end
	local slot = request.Slot
	if type(slot) ~= "number" or slot ~= math.floor(slot) or slot < 1 or slot > EquippedTool.slotCount(player) then
		return false, "Invalid"
	end
	local currentId = HotbarService:GetSlot(player, slot)
	local current = if currentId then ToolsConfig.Tools[currentId] else nil
	if not current then
		return false, "Unavailable"
	end
	if current.Tier >= UpgradeConfig.MaxTier then
		return false, "MaxTier"
	end
	local nextId = `{current.Weapon}T{current.Tier + 1}`
	local nextInfo = ToolsConfig.Tools[nextId]
	local cost = UpgradeConfig.Gold[current.Tier]
	if not nextInfo or not cost then
		return false, "CannotUpgrade"
	end
	if not GoldService:Spend(player, cost) then
		return false, "NotEnoughGold"
	end
	if not HotbarService:SetSlot(player, slot, nextId) then
		GoldService:Add(player, cost)
		return false, "Unavailable"
	end
	Net.event("GameNotify"):FireClient(player, {
		Type = "ToolUpgraded",
		ToolId = nextId,
		Cost = cost,
	})
	return true, nil
end

function BlacksmithService:Start()
	spawnBlacksmith(fortressSpot())
end

return BlacksmithService
