--!strict
-- Membangun layout polos Fortress dari Plans/FortressPlan ke dalam Model Fortress (jadi daratan: peluru & haluan
-- kapal berhenti di sana). Bila model final ada (ServerStorage.Assets.Fortress, GM-25), blok-blok ini menjadi kolisi
-- tak terlihat, dan Folder "Core" berisi salinan berwarna batu yang lebih kecil supaya kamera tidak menembus tembok.
-- Inti tidak boleh sebidang dengan mesh (permukaannya berkedip): ukurannya dicek source/fortress.py saat ekspor.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Plan = require(ReplicatedStorage.Shared.Config.Plans.FortressPlan)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local PlanBlocks = require(script.Parent.PlanBlocks)
local PlanCore = require(script.Parent.PlanCore)

local LayoutConfig = Config.FortressLayout

local FortressLayout = {}

local function place(block: Plan.Block, top: CFrame, cores: Instance?, parent: Instance)
	local part = PlanBlocks.create(block, top, LayoutConfig.Tones)
	part.Parent = parent
	if not cores then
		return
	end
	if block.Shape == "Corner" or LayoutConfig.Core.Hidden[block.Name] then
		PlanCore.hide(part)
	else
		PlanCore.addCore(part, block.Shape == "Ramp", LayoutConfig.Core, cores)
	end
end

-- Tanaman: cetakannya di Model Fortress.Decor, letaknya dari FortressPlan.Decor.
local function decorate(model: Instance, top: CFrame)
	local decor = model:FindFirstChild("Decor")
	if not decor then
		return
	end
	local templates = Instance.new("Folder")
	for _, child in decor:GetChildren() do
		child.Parent = templates
	end
	PlanCore.decorate(Plan.Decor, { templates }, top, decor)
	templates:Destroy()
end

function FortressLayout.build(fortress: Model)
	local ground = fortress.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	-- Balok digeser user sejak modelnya dibuat: tampilkan layout polosnya (Shared/Design/LivePlans).
	local model = if (Plan :: any).Edited then nil else AssetStore.find("Fortress")
	local folder = Instance.new("Folder")
	folder.Name = "Layout"
	local cores: Folder? = nil
	if model then
		cores = Instance.new("Folder")
		cores.Name = "Core"
		PlanCore.addCore(ground, false, LayoutConfig.Core, cores)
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
