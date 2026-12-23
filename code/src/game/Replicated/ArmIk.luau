--!strict
-- Meletakkan tangan tepat di tempatnya (kiri di gagang, kanan di letak pedang yang dipikul): IK dua tulang (bahu, siku, pergelangan) dari pose animasi.
-- IKControl bawaan tidak dipakai: di sendi AnimationConstraint ia meleset sampai 1 stud walau gagangnya terjangkau.
--   local arm = ArmIk.new(character)        nil bila badannya bukan R15 lengkap
--   ArmIk.solve(arm, offset, weight)        HANYA di dalam BindToSimulation (setelah Animator). Di PreSimulation, dst.
--                                           tulisannya ditimpa Animator.
-- `offset` = letak tangan kiri terhadap tangan kanan.
--   ArmIk.hold(arm, target, weight)         tangan KANAN ke `target` (ruang UpperTorso). Panggil sebelum solve.

local REACH = 0.999 -- lengan tidak pernah lurus sempurna (siku tidak tersentak)
local EPSILON = 1e-4

type Joint = { Constraint: AnimationConstraint, From: Attachment, To: Attachment }
export type Arm = { Character: Model, Right: { Joint }, Left: { Joint } }

local ArmIk = {}

local function chain(character: Model, side: string): { Joint }?
	local joints: { Joint } = {}
	for _, names in { { "UpperArm", "Shoulder" }, { "LowerArm", "Elbow" }, { "Hand", "Wrist" } } do
		local part = character:FindFirstChild(side .. names[1])
		local constraint = part and part:FindFirstChild(side .. names[2])
		if not constraint or not constraint:IsA("AnimationConstraint") then
			return nil
		end
		local from, to = constraint.Attachment0, constraint.Attachment1
		if not from or not to then
			return nil
		end
		table.insert(joints, { Constraint = constraint, From = from, To = to })
	end
	return joints
end

function ArmIk.new(character: Model): Arm?
	local right, left = chain(character, "Right"), chain(character, "Left")
	return if right and left then { Character = character, Right = right, Left = left } else nil
end

-- Letak bagian badan ini di ruang induknya, dari pose animasi sekarang.
local function forward(parent: CFrame, joint: Joint): CFrame
	return parent * joint.From.CFrame * joint.Constraint.Transform * joint.To.CFrame:Inverse()
end

local function aim(joint: Joint, parent: CFrame, part: CFrame)
	joint.Constraint.Transform = (parent * joint.From.CFrame):Inverse() * part * joint.To.CFrame
end

-- Putaran terpendek yang membawa arah `from` ke arah `to`.
local function rotation(from: Vector3, to: Vector3): CFrame
	local axis = from:Cross(to)
	if axis.Magnitude < EPSILON * from.Magnitude * to.Magnitude then
		return CFrame.identity
	end
	return CFrame.fromAxisAngle(axis.Unit, from:Angle(to))
end

-- Putar satu tulang di sendinya: titik `pivot` tetap, arah pivot->tip menjadi pivot->goal.
local function swing(part: CFrame, pivot: Vector3, tip: Vector3, goal: Vector3): CFrame
	return CFrame.new(pivot) * rotation(tip - pivot, goal - pivot) * CFrame.new(-pivot) * part
end

-- Satu lengan: tangannya ke `target`, sebanyak `weight`. Semua di ruang UpperTorso.
local function place(joints: { Joint }, target: CFrame, weight: number)
	local shoulderJoint, elbowJoint, wristJoint = joints[1], joints[2], joints[3]
	local upper = forward(CFrame.identity, shoulderJoint)
	local lower = forward(upper, elbowJoint)
	local hand = forward(lower, wristJoint):Lerp(target, weight)

	local shoulder = shoulderJoint.From.CFrame.Position
	local elbow = (upper * elbowJoint.From.CFrame).Position
	local wrist = (lower * wristJoint.From.CFrame).Position
	local goal = (hand * wristJoint.To.CFrame).Position
	local a, b = (elbow - shoulder).Magnitude, (wrist - elbow).Magnitude
	local reach = goal - shoulder
	local span = math.clamp(reach.Magnitude, math.abs(a - b) + EPSILON, (a + b) * REACH)
	if reach.Magnitude < EPSILON then
		return
	end
	local axis = reach.Unit
	-- Siku tetap menekuk ke sisi yang digambar animasi.
	local bend = elbow - shoulder
	bend -= axis * bend:Dot(axis)
	if bend.Magnitude < EPSILON then
		return
	end
	local along = (a * a - b * b + span * span) / (2 * span)
	local newElbow = shoulder + axis * along + bend.Unit * math.sqrt(math.max(a * a - along * along, 0))
	local newWrist = shoulder + axis * span

	local newUpper = swing(upper, shoulder, elbow, newElbow)
	local carried = forward(newUpper, elbowJoint)
	local newLower = swing(carried, newElbow, (carried * wristJoint.From.CFrame).Position, newWrist)
	aim(shoulderJoint, CFrame.identity, newUpper)
	aim(elbowJoint, newUpper, newLower)
	-- Bila gagangnya di luar jangkauan, tangan berhenti di ujung lengan.
	aim(wristJoint, newLower, hand + (newWrist - goal))
end

function ArmIk.hold(arm: Arm, target: CFrame, weight: number)
	place(arm.Right, target, weight)
end

function ArmIk.solve(arm: Arm, offset: CFrame, weight: number)
	local rightHand = CFrame.identity
	for _, joint in arm.Right do
		rightHand = forward(rightHand, joint)
	end
	place(arm.Left, rightHand * offset, weight)
end

return ArmIk
