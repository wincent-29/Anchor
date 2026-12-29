--!strict
-- Badan NPC menghadap satu titik sambil berjalan ke arah lain (mengitari, mundur). Dilepas = menghadap arah jalannya lagi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local NAME = "SquadFacing"

local Facing = {}

local function find(root: BasePart): AlignOrientation?
	local align = root:FindFirstChild(NAME)
	return if align and align:IsA("AlignOrientation") then align else nil
end

function Facing.toward(root: BasePart, humanoid: Humanoid, point: Vector3)
	local direction = Flat.vector(point - root.Position)
	if direction.Magnitude < 0.1 then
		return
	end
	local align = find(root)
	if not align then
		local attachment = Instance.new("Attachment")
		attachment.Name = NAME .. "Point"
		attachment.Parent = root
		align = Instance.new("AlignOrientation");
		(align :: AlignOrientation).Name = NAME;
		(align :: AlignOrientation).Mode = Enum.OrientationAlignmentMode.OneAttachment;
		(align :: AlignOrientation).Attachment0 = attachment;
		(align :: AlignOrientation).Responsiveness = Config.Squad.FacingResponsiveness;
		(align :: AlignOrientation).MaxTorque = math.huge;
		(align :: AlignOrientation).Parent = root
	end
	local constraint = align :: AlignOrientation
	constraint.CFrame = CFrame.lookAlong(Vector3.zero, direction.Unit)
	constraint.Enabled = true
	humanoid.AutoRotate = false
end

function Facing.release(root: BasePart, humanoid: Humanoid)
	local align = find(root)
	if align and align.Enabled then
		align.Enabled = false
		humanoid.AutoRotate = true
	end
end

return Facing
