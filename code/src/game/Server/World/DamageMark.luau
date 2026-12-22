--!strict
-- Tanda kerusakan tingkat 1-5, satu bentuk untuk semua bahan: lubang kapal, retakan Fortress, gerbang, dan apa pun yang
-- nanti bisa ditambal. Sumbu X Part = keluar dari permukaan, Y = atas. Angka tampilan: HullConfig.Visual.
--   local mark = DamageMark.new("FortCrack", putaran)   -- Part dasar: tempat prompt, Attribute, dan partikel
--   DamageMark.resize(mark, level, skala)               -- skala milik komponennya (kapal kecil, tembok besar)
-- Model: ServerStorage.Assets.DamageMarks.<L1..L5> (code/assets/generators/DamageMarks.luau). Belum ada = cakram gelap.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local Visual = Config.Hull.Visual
local MODEL_NAME = "Mark"
local SHOWN, ROLL = "ShownMark", "MarkRoll"

local DamageMark = {}

local function passive(part: BasePart)
	part.Anchored = false
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Massless = true
end

-- `roll` (derajat) memutar gambar retakannya supaya dua retakan berdekatan tidak kembar.
function DamageMark.new(name: string, roll: number?): Part
	local root = Instance.new("Part")
	root.Name = name
	root.Shape = Enum.PartType.Cylinder
	root.Material = Enum.Material.SmoothPlastic
	root.Color = Visual.Color
	passive(root)
	root:SetAttribute(ROLL, roll or 0)
	return root
end

function DamageMark.resize(root: BasePart, level: number, scale: number)
	local shown = `{level}x{scale}`
	if root:GetAttribute(SHOWN) == shown then
		return
	end
	root:SetAttribute(SHOWN, shown)
	local old = root:FindFirstChild(MODEL_NAME)
	if old then
		old:Destroy()
	end
	local diameter = (Visual.BaseDiameter + (level - 1) * Visual.StepDiameter) * scale
	root.Size = Vector3.new(Visual.Thickness, diameter, diameter)

	local template = AssetStore.find("DamageMarks", `L{level}`)
	root.Transparency = if template then 1 else 0
	if not template then
		return
	end
	local origin = (template.PrimaryPart :: BasePart).CFrame
	local roll = CFrame.Angles(math.rad(root:GetAttribute(ROLL) :: number), 0, 0)
	local model = Instance.new("Model")
	model.Name = MODEL_NAME
	for _, source in template:GetChildren() do
		if not source:IsA("BasePart") or source == template.PrimaryPart then
			continue
		end
		local offset = origin:ToObjectSpace(source.CFrame)
		local part = source:Clone()
		passive(part)
		-- Tebalnya tetap, hanya lebar & tingginya yang diskalakan.
		part.Size = source.Size * Vector3.new(1, scale, scale)
		local weld = Instance.new("Weld")
		weld.Part0 = root
		weld.Part1 = part
		weld.C0 = roll * (CFrame.new(offset.Position * Vector3.new(1, scale, scale)) * offset.Rotation)
		weld.Parent = part
		part.CFrame = root.CFrame * weld.C0
		part.Parent = model
	end
	model.Parent = root
end

return DamageMark
