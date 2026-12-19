--!strict
-- Membangun layout polos Fortress dari FortressLayoutConfig ke dalam Model Fortress (jadi daratan: peluru & haluan
-- kapal berhenti di sana). Model final kelak menggantikan blok-blok ini dengan ukuran yang sama.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local LayoutTypes = require(ReplicatedStorage.Shared.Config.FortressLayoutConfig)
local WorldLabel = require(script.Parent.WorldLabel)

local LayoutConfig = Config.FortressLayout

local SHAPES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }

local FortressLayout = {}

local function place(block: LayoutTypes.Block, top: CFrame, shift: Vector3, parent: Instance)
	local part = Instance.new(SHAPES[block.Shape or "Block"]) :: BasePart
	part.Name = block.Name
	part.Anchored = true
	part.Size = block.Size
	part.Color = LayoutConfig.Tones[block.Tone or "Wall"]
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CFrame = top
		* CFrame.new(block.Position + shift + Vector3.new(0, block.Size.Y / 2, 0))
		* CFrame.Angles(0, math.rad(block.Yaw or 0), 0)
	if block.Label then
		WorldLabel.create(part, block.Label, {
			Height = block.Size.Y / 2 + LayoutConfig.LabelHeight,
			MaxDistance = LayoutConfig.LabelDistance,
		})
	end
	part.Parent = parent
end

function FortressLayout.build(fortress: Model)
	local ground = fortress.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	local folder = Instance.new("Folder")
	folder.Name = "Layout"
	for _, block in LayoutConfig.Blocks do
		for index = 0, (block.Count or 1) - 1 do
			place(block, top, (block.Step or Vector3.zero) * index, folder)
		end
	end
	folder.Parent = fortress
end

return FortressLayout
