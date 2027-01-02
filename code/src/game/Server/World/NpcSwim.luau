--!strict
-- Membuat NPC (musuh darat & kru AI) mengapung/berenang di permukaan air buatan (WaterPool, mis. danau Floodgate Valley)
-- supaya tidak jatuh menembus ke dasar seolah air tidak berefek pada mereka.
-- Memakai AlignPosition sumbu Y saja agar Humanoid:MoveTo tetap berjalan mulus untuk keluar ke tepi darat.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local WaterPools = require(ReplicatedStorage.GameShared.WaterPools)

local FLOAT_NAME = "NpcSwimFloat"
local FLOAT_DEPTH = Config.Waves.Swim.FloatDepth
local ENTER_DEPTH = 0.6 -- mulai mengapung bila pusat badan turun sekian stud di bawah permukaan air

local NpcSwim = {}

local function getOrCreateFloat(root: BasePart): AlignPosition
	local existing = root:FindFirstChild(FLOAT_NAME)
	if existing and existing:IsA("AlignPosition") then
		return existing
	end
	local attachment = root:FindFirstChild("RootAttachment")
	if not attachment or not attachment:IsA("Attachment") then
		local created = Instance.new("Attachment")
		created.Name = "RootAttachment"
		created.Parent = root
		attachment = created
	end
	local align = Instance.new("AlignPosition")
	align.Name = FLOAT_NAME
	align.Mode = Enum.PositionAlignmentMode.OneAttachment
	align.Attachment0 = attachment :: Attachment
	align.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	align.MaxAxesForce = Vector3.new(0, 1e6, 0)
	align.Responsiveness = 18
	align.Enabled = false
	align.Parent = root
	return align
end

-- Dipanggil tiap Heartbeat untuk NPC yang sedang di darat.
function NpcSwim.step(root: BasePart, humanoid: Humanoid)
	if root.Anchored or humanoid.Health <= 0 then
		local existing = root:FindFirstChild(FLOAT_NAME)
		if existing and existing:IsA("AlignPosition") and existing.Enabled then
			existing.Enabled = false
		end
		return
	end

	local poolY = WaterPools.at(root.Position)
	if poolY and root.Position.Y <= poolY - ENTER_DEPTH then
		local align = getOrCreateFloat(root)
		align.Position = Vector3.new(root.Position.X, poolY - FLOAT_DEPTH, root.Position.Z)
		if not align.Enabled then
			align.Enabled = true
		end
		-- Redam jatuh vertikal agar NPC langsung mengapung tenang di permukaan air.
		local vel = root.AssemblyLinearVelocity
		if vel.Y < -4 then
			root.AssemblyLinearVelocity = Vector3.new(vel.X, 0, vel.Z)
		end
	else
		local existing = root:FindFirstChild(FLOAT_NAME)
		if existing and existing:IsA("AlignPosition") and existing.Enabled then
			existing.Enabled = false
		end
	end
end

return NpcSwim
