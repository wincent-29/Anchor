--!strict
-- Merakit monolith Beacon di atas tanah. Mesh batunya dari ServerStorage.Assets.Monolith (hanya tampilan); kolisi,
-- celah, dan bara dibuat dari BeaconConfig.Shape. Tanpa aset itu, balok kolisinya tampil sebagai greybox.
-- Kontrak untuk klien (Client/Beacons), di Model daratannya: Attribute BeaconFoot (Vector3), BeaconScale, BeaconFinal.
-- Dipakai klien walau pulaunya belum ter-streaming. Part celah & bara: Tag GlowTag, Attribute Step (1 = terbawah).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local BeaconConfig = Config.Beacon
local Shape = BeaconConfig.Shape

export type Options = { Scale: number, Tint: Color3, IsFinal: boolean }
type Block = { Size: Vector3, Y: number }

local Monolith = {}

Monolith.GlowTag = "BeaconGlow"
Monolith.PromptSpot = "PromptSpot"

local function block(name: string, shape: Block, foot: CFrame, scale: number, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = shape.Size * scale
	part.CFrame = foot * CFrame.new(0, shape.Y * scale, 0)
	part.Color = BeaconConfig.UnlitColor
	part.Material = Enum.Material.Slate
	part.CastShadow = false
	part.Parent = parent
	return part
end

-- Mengembalikan Part "Beacon" (inti) yang dipakai BeaconService.
function Monolith.build(land: Model, foot: CFrame, options: Options): Part
	local scale = options.Scale
	local model = Instance.new("Model")
	model.Name = "Monolith"

	local template = AssetStore.find("Monolith")
	for _, shape in Shape.Blockers do
		local blocker = block("Blocker", shape, foot, scale, model)
		blocker.Color = options.Tint
		blocker.Transparency = if template then 1 else 0
	end
	for step, shape in Shape.Glow do
		local glow = block("Glow", shape, foot, scale, model)
		glow.CanCollide = false
		glow.CanQuery = false
		glow:SetAttribute("Step", step)
		CollectionService:AddTag(glow, Monolith.GlowTag)
	end
	local coal = block("Coal", Shape.Coal, foot, scale, model)
	coal.CanCollide = false
	coal:SetAttribute("Step", #Shape.Glow)
	CollectionService:AddTag(coal, Monolith.GlowTag)

	if template then
		local stone = template:Clone()
		stone.Name = "Stone"
		stone:ScaleTo(scale)
		stone:PivotTo(foot)
		for _, surface in stone:GetDescendants() do
			if surface:IsA("SurfaceAppearance") then
				surface.Color = options.Tint
			end
		end
		stone.Parent = model
	end
	model.Parent = land

	local beacon = block("Beacon", Shape.Core, foot, scale, land)
	local spot = Instance.new("Attachment")
	spot.Name = Monolith.PromptSpot
	spot.Position = Vector3.new(0, BeaconConfig.PromptHeight - Shape.Core.Y * scale, 0)
	spot.Parent = beacon

	land:SetAttribute("BeaconFoot", foot.Position)
	land:SetAttribute("BeaconScale", scale)
	land:SetAttribute("BeaconFinal", options.IsFinal)
	return beacon
end

return Monolith
