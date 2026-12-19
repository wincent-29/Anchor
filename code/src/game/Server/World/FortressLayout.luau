--!strict
-- Membangun layout polos Fortress dari Plans/FortressPlan ke dalam Model Fortress (jadi daratan: peluru & haluan
-- kapal berhenti di sana). Bila model final ada (ServerStorage.Assets.Fortress, GM-25), blok-blok ini tetap menjadi
-- kolisi & inti berwarna batu di dalam mesh, supaya kamera tidak menembus tembok.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Plan = require(ReplicatedStorage.Shared.Config.Plans.FortressPlan)
local AssetStore = require(script.Parent.AssetStore)
local WorldLabel = require(script.Parent.WorldLabel)

local LayoutConfig = Config.FortressLayout

local SHAPES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }

local FortressLayout = {}

local function place(block: Plan.Block, top: CFrame, hasModel: boolean, parent: Instance)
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
		* CFrame.new(block.Position + Vector3.new(0, block.Size.Y / 2, 0))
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

-- Tanaman: cetakannya di Model Fortress.Decor, letaknya dari FortressPlan.Decor.
local function decorate(model: Instance, top: CFrame)
	local decor = model:FindFirstChild("Decor")
	if not decor then
		return
	end
	local templates: { [string]: Model } = {}
	for _, child in decor:GetChildren() do
		templates[child.Name] = child :: Model
		child.Parent = nil -- bukan Destroy: isinya masih disalin di bawah
	end
	for _, entry in Plan.Decor do
		local template = templates[entry.Name]
		if template then
			local copy = template:Clone()
			copy:ScaleTo(entry.Scale or 1)
			copy:PivotTo(top * CFrame.new(entry.Position) * CFrame.Angles(0, math.rad(entry.Yaw or 0), 0))
			copy.Parent = decor
		end
	end
end

function FortressLayout.build(fortress: Model)
	local ground = fortress.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	local model = AssetStore.find("Fortress")
	local folder = Instance.new("Folder")
	folder.Name = "Layout"
	for _, block in LayoutConfig.Blocks do
		place(block, top, model ~= nil, folder)
	end
	folder.Parent = fortress
	if model then
		local clone = model:Clone()
		clone.Name = "Model"
		clone:PivotTo(top)
		decorate(clone, top)
		clone.Parent = fortress
	end
end

return FortressLayout
