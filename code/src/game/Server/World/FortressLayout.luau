--!strict
-- Membangun layout polos Fortress dari FortressLayoutConfig ke dalam Model Fortress (jadi daratan: peluru & haluan
-- kapal berhenti di sana). Bila model final ada (ServerStorage.Assets.Fortress, GM-25), blok-blok ini tetap menjadi
-- kolisi & inti berwarna batu di dalam mesh, supaya kamera tidak menembus tembok.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local LayoutTypes = require(ReplicatedStorage.Shared.Config.FortressLayoutConfig)
local AssetStore = require(script.Parent.AssetStore)
local WorldLabel = require(script.Parent.WorldLabel)

local LayoutConfig = Config.FortressLayout

local SHAPES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }

local FortressLayout = {}

local function place(block: LayoutTypes.Block, top: CFrame, shift: Vector3, hasModel: boolean, parent: Instance)
	local part = Instance.new(SHAPES[block.Shape or "Block"]) :: BasePart
	part.Name = block.Name
	part.Anchored = true
	part.Size = block.Size
	part.Color = if hasModel then LayoutConfig.Core.Color else LayoutConfig.Tones[block.Tone or "Wall"]
	if hasModel and (block.Shape or LayoutConfig.Core.Hidden[block.Name]) then
		part.Transparency = 1
		part.CastShadow = false
	end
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
	-- Undakan mesh berongga di tanjakan tak terlihat: inti yang lebih rendah menahan kamera & pandangan ke dalamnya.
	if hasModel and block.Shape == "Ramp" then
		local core = part:Clone()
		core.Name = "RampCore"
		core.Transparency = 0
		core.CFrame -= Vector3.yAxis * LayoutConfig.Core.RampDrop
		core.Parent = parent
	end
end

function FortressLayout.build(fortress: Model)
	local ground = fortress.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	local model = AssetStore.find("Fortress")
	local folder = Instance.new("Folder")
	folder.Name = "Layout"
	for _, block in LayoutConfig.Blocks do
		for index = 0, (block.Count or 1) - 1 do
			place(block, top, (block.Step or Vector3.zero) * index, model ~= nil, folder)
		end
	end
	folder.Parent = fortress
	if model then
		local clone = model:Clone()
		clone.Name = "Model"
		clone:PivotTo(top)
		clone.Parent = fortress
	end
end

return FortressLayout
