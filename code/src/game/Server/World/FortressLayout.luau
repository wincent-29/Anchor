--!strict
-- Membangun layout polos Fortress dari Plans/FortressPlan ke dalam Model Fortress (jadi daratan: peluru & haluan
-- kapal berhenti di sana). Bila model final ada (ServerStorage.Assets.Fortress, GM-25), blok-blok ini menjadi kolisi
-- tak terlihat, dan Folder "Core" berisi salinan berwarna batu yang lebih kecil supaya kamera tidak menembus tembok.
-- Inti tidak boleh sebidang dengan mesh (permukaannya berkedip): ukurannya dicek source/fortress.py saat ekspor.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Plan = require(ReplicatedStorage.Shared.Config.Plans.FortressPlan)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local WorldLabel = require(script.Parent.WorldLabel)

local LayoutConfig = Config.FortressLayout

local SHAPES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }

local FortressLayout = {}

-- Balok asli jadi kolisi tak terlihat; intinya dikecilkan di tiap sisi.
local function addCore(part: BasePart, ramp: boolean, parent: Instance)
	local core = LayoutConfig.Core
	part.Transparency = 1
	part.CastShadow = false
	local size = part.Size
	if math.min(size.X, size.Y, size.Z) < core.MinSize then
		return
	end
	local copy = part:Clone()
	copy:ClearAllChildren()
	copy.Name = "Core"
	copy.Color = core.Color
	copy.Transparency = 0
	local inset = Vector3.one * core.Inset * 2
	if ramp then -- undakan mesh berongga: intinya diturunkan, bukan dipendekkan
		copy.Size = size - Vector3.new(inset.X, 0, 0)
		copy.CFrame -= Vector3.yAxis * core.RampDrop
	else
		copy.Size = size - inset
	end
	copy.Parent = parent
end

local function place(block: Plan.Block, top: CFrame, cores: Instance?, parent: Instance)
	local part = Instance.new(SHAPES[block.Shape or "Block"]) :: BasePart
	part.Name = block.Name
	part.Anchored = true
	part.Size = block.Size
	part.Color = LayoutConfig.Tones[block.Tone or "Wall"]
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
	if not cores then
		return
	end
	if block.Shape == "Corner" or LayoutConfig.Core.Hidden[block.Name] then
		part.Transparency = 1
		part.CastShadow = false
	else
		addCore(part, block.Shape == "Ramp", cores)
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
	local cores: Folder? = nil
	if model then
		cores = Instance.new("Folder")
		cores.Name = "Core"
		addCore(ground, false, cores)
	end
	for _, block in LayoutConfig.Blocks do
		place(block, top, cores, folder)
	end
	folder.Parent = fortress
	if model and cores then
		cores.Parent = fortress
		local clone = model:Clone()
		clone.Name = "Model"
		clone:PivotTo(top)
		decorate(clone, top)
		clone.Parent = fortress
	end
end

return FortressLayout
