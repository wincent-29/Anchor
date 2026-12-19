--!strict
-- Cakram gelap penanda lubang (greybox) untuk lubang kapal dan retakan Fortress. Sumbu cakram = sumbu X.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Visual = Config.Hull.Visual

local HoleDisc = {}

function HoleDisc.new(name: string): Part
	local disc = Instance.new("Part")
	disc.Name = name
	disc.Shape = Enum.PartType.Cylinder
	disc.Material = Enum.Material.SmoothPlastic
	disc.Color = Visual.Color
	disc.Anchored = false
	disc.CanCollide = false
	disc.CanQuery = false
	disc.CanTouch = false
	disc.CastShadow = false
	disc.Massless = true
	return disc
end

-- Ukuran mengikuti tingkat lubang.
function HoleDisc.resize(disc: BasePart, level: number, scale: number)
	local diameter = (Visual.DiscBaseDiameter + (level - 1) * Visual.DiscStepDiameter) * scale
	disc.Size = Vector3.new(Visual.DiscThickness, diameter, diameter)
end

return HoleDisc
