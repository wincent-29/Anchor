--!strict
-- IK dua tulang untuk lengan & kaki R15 (sendi AnimationConstraint), dari pose animasi yang sedang berjalan.
--   LimbIk.chain(character, { { part, sendi } x3 })   pangkal -> ujung; nil bila tidak lengkap
--   LimbIk.tip(limb)                                  letak ujungnya (tangan / telapak) di ruang induk
--   LimbIk.measure(limb, tip, parent)                 letak pergelangan & pangkal, panjang tungkai
--   LimbIk.place(limb, target, weight)                ujungnya ke `target` (ruang induk)
--   LimbIk.reach(limb, point, weight)                 pusat ujungnya ke `point`; sendi terakhir (pergelangan) tidak diputar
-- Ruang induk = UpperTorso untuk lengan, LowerTorso untuk kaki. HANYA di dalam BindToSimulation (setelah Animator).

local REACH = 0.999 -- tidak pernah lurus sempurna (siku & lutut tidak tersentak)
local EPSILON = 1e-4
local PASSES = 3 -- ujungnya ikut berputar bersama tungkai, jadi sasarannya didekati bertahap

export type Joint = { Constraint: AnimationConstraint, From: Attachment, To: Attachment }
export type Limb = { Joint }

local LimbIk = {}

function LimbIk.joint(character: Model, partName: string, jointName: string): Joint?
	local part = character:FindFirstChild(partName)
	local constraint = part and part:FindFirstChild(jointName)
	if not constraint or not constraint:IsA("AnimationConstraint") then
		return nil
	end
	local from, to = constraint.Attachment0, constraint.Attachment1
	return if from and to then { Constraint = constraint, From = from, To = to } else nil
end

function LimbIk.chain(character: Model, names: { { string } }): Limb?
	local limb: Limb = {}
	for _, name in names do
		local joint = LimbIk.joint(character, name[1], name[2])
		if not joint then
			return nil
		end
		table.insert(limb, joint)
	end
	return limb
end

-- Letak bagian badan ini di ruang induknya, dari pose animasi sekarang.
function LimbIk.forward(parent: CFrame, joint: Joint): CFrame
	return parent * joint.From.CFrame * joint.Constraint.Transform * joint.To.CFrame:Inverse()
end

function LimbIk.aim(joint: Joint, parent: CFrame, part: CFrame)
	joint.Constraint.Transform = (parent * joint.From.CFrame):Inverse() * part * joint.To.CFrame
end

local forward = LimbIk.forward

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

function LimbIk.tip(limb: Limb): CFrame
	local tip = CFrame.identity
	for _, joint in limb do
		tip = forward(tip, joint)
	end
	return tip
end

-- (pergelangan, pangkal, panjang tungkai) bila ujungnya berada di `tip`; keduanya di ruang yang sama dengan `parent`.
function LimbIk.measure(limb: Limb, tip: CFrame, parent: CFrame): (Vector3, Vector3, number)
	local root, middle, last = limb[1], limb[2], limb[3]
	local length = (middle.From.Position - root.To.Position).Magnitude
		+ (last.From.Position - middle.To.Position).Magnitude
	return (tip * last.To.CFrame).Position, (parent * root.From.CFrame).Position, length
end

-- Nama di bawah memakai lengan; untuk kaki: bahu = pangkal paha, siku = lutut, tangan = telapak.
function LimbIk.place(joints: Limb, target: CFrame, weight: number)
	local shoulderJoint, elbowJoint, wristJoint = joints[1], joints[2], joints[3]
	local upper = forward(CFrame.identity, shoulderJoint)
	local lower = forward(upper, elbowJoint)
	local hand = forward(lower, wristJoint):Lerp(target, weight)

	-- Dari sisi lengannya, bukan dari badan: klip boleh menggeser bahu sedikit keluar dari torso, dan geseran itu dipertahankan.
	local shoulder = (upper * shoulderJoint.To.CFrame).Position
	local elbow = (upper * elbowJoint.From.CFrame).Position
	local wrist = (lower * wristJoint.From.CFrame).Position
	local goal = (hand * wristJoint.To.CFrame).Position
	local a, b = (elbow - shoulder).Magnitude, (wrist - elbow).Magnitude
	local path = goal - shoulder
	local span = math.clamp(path.Magnitude, math.abs(a - b) + EPSILON, (a + b) * REACH)
	if path.Magnitude < EPSILON then
		return
	end
	local axis = path.Unit
	-- Siku / lutut tetap menekuk ke sisi yang digambar animasi.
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
	LimbIk.aim(shoulderJoint, CFrame.identity, newUpper)
	LimbIk.aim(elbowJoint, newUpper, newLower)
	-- Bila gagangnya di luar jangkauan, tangan berhenti di ujung lengan.
	LimbIk.aim(wristJoint, newLower, hand + (newWrist - goal))
end

function LimbIk.reach(joints: Limb, point: Vector3, weight: number)
	local wrist = joints[3].Constraint
	local bend = wrist.Transform
	local goal = LimbIk.tip(joints).Position:Lerp(point, weight)
	for _ = 1, PASSES do
		LimbIk.place(joints, LimbIk.tip(joints).Rotation + goal, 1)
		wrist.Transform = bend
	end
end

return LimbIk
