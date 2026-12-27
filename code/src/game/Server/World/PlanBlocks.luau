--!strict
-- Membuat satu balok polos dari data Config/Plans (dipakai FortressLayout & IslandLayout).
--   PlanBlocks.create(block, top, tones, unnamed?) ; `unnamed` = tanpa tulisan; `top` = pusat permukaan tanah. Hasilnya belum diberi Parent.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Plan = require(ReplicatedStorage.Shared.Config.Plans.FortressPlan)
local WorldLabel = require(script.Parent.WorldLabel)

local LayoutConfig = Config.FortressLayout
local SHAPES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }

local PlanBlocks = {}

function PlanBlocks.create(block: Plan.Block, top: CFrame, tones: { [string]: Color3 }, unnamed: boolean?): BasePart
	local part = Instance.new(SHAPES[block.Shape or "Block"]) :: BasePart
	part.Name = block.Name
	part.Anchored = true
	part.Size = block.Size
	part.Color = tones[block.Tone or "Wall"]
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CFrame = top
		* CFrame.new(block.Position + Vector3.new(0, block.Size.Y / 2, 0))
		* CFrame.Angles(0, math.rad(block.Yaw or 0), 0)
		* CFrame.Angles(math.rad((block :: any).Pitch or 0), 0, 0)
	if block.Label and not unnamed then
		WorldLabel.create(part, block.Label, {
			Height = block.Size.Y / 2 + LayoutConfig.LabelHeight,
			MaxDistance = LayoutConfig.LabelDistance,
		})
	end
	return part
end

return PlanBlocks
