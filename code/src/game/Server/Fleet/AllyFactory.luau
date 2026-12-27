--!strict
-- Model kapal sekutu: salinan kapal kru (ServerStorage.Assets.Ships) tanpa kursi & tabrakan, meriam pajangan di kedua
-- sisi, dan awak greybox yang dilas ke dek (tidak bisa turun dari kapalnya). Tanpa cetakan = balok lambung polos.
-- Kontrak: Workspace.World.Fleet > Model (Tag "AllyShip"; PrimaryPart "Hull" + Attachment "Muzzle"; Attribute
-- CaptainId, DisplayName, Health, MaxHealth).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipOrdersTypes = require(ReplicatedStorage.Shared.Config.ShipOrdersConfig)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local CannonFactory = require(script.Parent.Parent.World.CannonFactory)

local FleetConfig = Config.ShipOrders.Fleet
local TAG = "AllyShip"
local SKIN = Color3.fromRGB(236, 196, 158)
local HULL_COLOR = Color3.fromRGB(150, 110, 70)
local GREYBOX_SIZE = Vector3.new(12, 6, 34)

local AllyFactory = {}
AllyFactory.Tag = TAG

function AllyFactory.folder(): Folder
	local world = Workspace:WaitForChild("World")
	local folder = world:FindFirstChild("Fleet")
	if not folder then
		local created = Instance.new("Folder")
		created.Name = "Fleet"
		created.Parent = world
		return created
	end
	return folder :: Folder
end

local function weld(hull: BasePart, part: BasePart, offset: CFrame, parent: Instance)
	part.Anchored = false
	part.Massless = true
	part.CFrame = hull.CFrame * offset
	local joint = Instance.new("Weld")
	joint.Part0 = hull
	joint.Part1 = part
	joint.C0 = offset
	joint.Parent = part
	part.Parent = parent
end

local function greybox(): Model
	local model = Instance.new("Model")
	local hull = Instance.new("Part")
	hull.Name = "Hull"
	hull.Size = GREYBOX_SIZE
	hull.Color = HULL_COLOR
	hull.Material = Enum.Material.Wood
	hull.Parent = model
	model.PrimaryPart = hull
	return model
end

local function addCrew(model: Model, hull: BasePart, color: Color3)
	local size, head = FleetConfig.CrewSize, FleetConfig.CrewHeadSize
	for index, spot in FleetConfig.CrewSpots do
		local body = Instance.new("Part")
		body.Name = `Crew{index}`
		body.Size = size
		body.Color = color
		body.Material = Enum.Material.SmoothPlastic
		weld(hull, body, CFrame.new(spot + Vector3.new(0, size.Y / 2, 0)), model)
		local top = Instance.new("Part")
		top.Name = `Crew{index}Head`
		top.Size = Vector3.one * head
		top.Color = SKIN
		top.Material = Enum.Material.SmoothPlastic
		weld(hull, top, CFrame.new(spot + Vector3.new(0, size.Y + head / 2, 0)), model)
	end
end

local function addCannons(model: Model, hull: BasePart)
	local stats = Config.Ships.Stats[FleetConfig.ShipId]
	for _, relative in stats.Cannons do
		local cannon = CannonFactory.build(stats.CannonId)
		local pivot = cannon:GetPivot()
		local barrel = cannon:FindFirstChild("Barrel")
		local tip = barrel and barrel:FindFirstChild("Muzzle")
		local muzzle = Instance.new("Attachment")
		muzzle.Name = "Muzzle"
		muzzle.Position = if tip and tip:IsA("Attachment")
			then (relative * pivot:PointToObjectSpace(tip.WorldPosition))
			else relative.Position
		muzzle.Parent = hull
		for _, part in cannon:GetDescendants() do
			if part:IsA("BasePart") then
				local offset = relative * pivot:ToObjectSpace(part.CFrame)
				weld(hull, part, offset, model)
			end
		end
		cannon:Destroy()
	end
end

-- Hasil belum diberi Parent & fisika.
function AllyFactory.build(captainId: string, captain: ShipOrdersTypes.Captain, cframe: CFrame): (Model, BasePart)
	local template = AssetStore.find("Ships", FleetConfig.ShipId)
	local model = if template then template:Clone() else greybox()
	model.Name = `Ally_{captainId}`
	model:PivotTo(cframe)
	local hull = model.PrimaryPart :: BasePart
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("Seat") then
			descendant:Destroy()
		end
	end
	addCannons(model, hull)
	addCrew(model, hull, captain.Color)
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.Anchored = false
			descendant.CanCollide = false -- kapal kru tidak boleh terlontar, sama seperti kapal musuh
			descendant.CanTouch = false
			descendant.Massless = descendant ~= hull
		end
	end
	local health = FleetConfig.Ship.Health
	model:SetAttribute("CaptainId", captainId)
	model:SetAttribute("DisplayName", captain.DisplayName)
	model:SetAttribute("Health", health)
	model:SetAttribute("MaxHealth", health)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	CollectionService:AddTag(model, TAG)
	return model, hull
end

return AllyFactory
