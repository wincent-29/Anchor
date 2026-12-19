--!strict
-- Retakan di kedua sisi tiap daun gerbang (World/DamageMark), ikut berayun bersama engselnya. Tanpa model daun
-- (greybox) tidak ada retakan. Kontrak: Model gerbang > "Leaf" > "Hinge" > Part "GateMark<1|-1>".

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ConfigTypes = require(ReplicatedStorage.Shared.Config.FortGatesConfig)
local DamageMark = require(script.Parent.DamageMark)

local GatesConfig = Config.FortGates
local NAME = "GateMark"

local GateMarks = {}

local function create(hinge: BasePart, info: ConfigTypes.Gate, side: number, index: number)
	local root = DamageMark.new(NAME .. side, index * Config.Hull.Visual.RollStep)
	-- Daun membentang ke +X dari engsel bawahnya; sumbu X tanda diarahkan ke depan / belakang daun.
	local weld = Instance.new("Weld")
	weld.Part0 = hinge
	weld.Part1 = root
	weld.C0 = CFrame.new(info.Size.X / 4, info.Size.Y / 2, side * GatesConfig.MarkLift)
		* CFrame.Angles(0, -side * math.pi / 2, 0)
	weld.Parent = root
	root.CFrame = hinge.CFrame * weld.C0
	root.Parent = hinge
end

-- level 0 = utuh; gerbang hancur memakai model sisa daun, jadi pemanggil mengirim 0.
function GateMarks.update(model: Model, info: ConfigTypes.Gate, level: number)
	local index = 0
	for _, leaf in model:GetChildren() do
		local hinge = if leaf.Name == "Leaf" then leaf:FindFirstChild("Hinge") else nil
		if not hinge or not hinge:IsA("BasePart") then
			continue
		end
		for _, side in { 1, -1 } do
			index += 1
			if level > 0 and not hinge:FindFirstChild(NAME .. side) then
				create(hinge, info, side, index)
			end
		end
		for _, mark in hinge:GetChildren() do
			if not mark:IsA("BasePart") then
				continue
			elseif level > 0 then
				DamageMark.resize(mark, level, GatesConfig.MarkScale)
			else
				mark:Destroy()
			end
		end
	end
end

return GateMarks
