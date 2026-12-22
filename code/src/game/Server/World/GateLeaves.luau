--!strict
-- Memasang daun gerbang (GM-26) dari ServerStorage.Assets.FortGates.<Outer|Inner> ke Model gerbang. Ayunannya diurus
-- FortGateController di klien. Kontrak: Model gerbang (Tag "FortGate") > Model "Leaf" / "Broken" (masing-masing 2)
--   > Part "Hinge" (Attribute Closed: CFrame saat tertutup, Swing: 1 / -1 arah putar ke dalam benteng).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ConfigTypes = require(ReplicatedStorage.Shared.Config.FortGatesConfig)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local GateLeaves = {}

local function place(template: Model, hingeAt: CFrame, swing: number, visible: boolean, parent: Model)
	local leaf = template:Clone()
	leaf:PivotTo(hingeAt)
	local hinge = leaf.PrimaryPart :: BasePart
	hinge:SetAttribute("Closed", hingeAt)
	hinge:SetAttribute("Swing", swing)
	for _, part in leaf:GetChildren() do
		if part:IsA("BasePart") and part ~= hinge then
			part.Transparency = if visible then 0 else 1
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = hinge
			weld.Part1 = part
			weld.Parent = part
			part.Anchored = false
			part.Massless = true
		end
	end
	leaf.Parent = parent
end

-- true bila modelnya ada. `top` = pusat permukaan tanah Fort.
function GateLeaves.attach(model: Model, info: ConfigTypes.Gate, top: CFrame): boolean
	local whole = AssetStore.find("FortGates", info.Leaf, "Leaf")
	local broken = AssetStore.find("FortGates", info.Leaf, "Broken")
	if not whole or not broken then
		return false
	end
	local base = CFrame.new(info.Position) * CFrame.Angles(0, math.rad(info.Yaw), 0)
	-- +Z dasar selalu menghadap ke dalam benteng, supaya daun membuka ke dalam.
	if base.ZVector:Dot(info.Position) > 0 then
		base *= CFrame.Angles(0, math.pi, 0)
	end
	base = top * base
	local half = info.Size.X / 2
	local left = base * CFrame.new(-half, 0, 0)
	local right = base * CFrame.new(half, 0, 0) * CFrame.Angles(0, math.pi, 0)
	for _, template in { whole, broken } do
		place(template, left, -1, template == whole, model)
		place(template, right, 1, template == whole, model)
	end
	CollectionService:AddTag(model, "FortGate")
	return true
end

return GateLeaves
