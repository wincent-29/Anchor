--!strict
-- Pembuat model meriam kapal (Design Backlog SH-02). Model final: ServerStorage.Assets.ShipComponents.<CannonId>;
-- tanpa itu dipakai greybox. Kontrak hasil: Model berpivot di lantai, PrimaryPart "Base" (-Z = arah laras),
-- Part "Barrel" > Attachment "Muzzle".

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Build = Config.Combat.Cannon.Build

local CannonFactory = {}

local function addPart(parent: Instance, name: string, size: Vector3, cframe: CFrame, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.Parent = parent
	return part
end

local function greybox(): Model
	local cannon = Instance.new("Model")
	local baseSize = Build.BaseSize
	local base = addPart(cannon, "Base", baseSize, CFrame.new(0, baseSize.Y / 2, 0), Color3.fromRGB(95, 70, 45))
	base.PivotOffset = CFrame.new(0, -baseSize.Y / 2, 0)
	cannon.PrimaryPart = base

	-- Silinder berporos X: diputar 90 derajat agar poros menjadi arah laras (-Z lokal).
	local barrel = addPart(
		cannon,
		"Barrel",
		Vector3.new(Build.BarrelLength, Build.BarrelDiameter, Build.BarrelDiameter),
		CFrame.new(0, Build.BarrelHeight, -Build.BarrelLength / 2 + baseSize.Z / 2) * CFrame.Angles(0, math.rad(90), 0),
		Color3.fromRGB(40, 40, 44)
	)
	barrel.Shape = Enum.PartType.Cylinder
	barrel.CanCollide = false
	local muzzle = Instance.new("Attachment")
	muzzle.Name = "Muzzle"
	muzzle.Position = Vector3.new(Build.BarrelLength / 2, 0, 0)
	muzzle.Parent = barrel
	return cannon
end

function CannonFactory.build(cannonId: string): Model
	local assets = ServerStorage:FindFirstChild("Assets")
	local components = assets and assets:FindFirstChild("ShipComponents")
	local template = components and components:FindFirstChild(cannonId)
	if template and template:IsA("Model") and template.PrimaryPart then
		return template:Clone()
	end
	return greybox()
end

return CannonFactory
