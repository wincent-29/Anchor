--!strict
-- Meletakkan tangan tepat di tempatnya (kiri di gagang, kanan di pedang yang dipikul): IK dua tulang (bahu, siku, pergelangan) dari pose animasi.
-- IKControl bawaan tidak dipakai: di sendi AnimationConstraint ia meleset sampai 1 stud walau gagangnya terjangkau.
--   local arm = ArmIk.new(character)        nil bila badannya bukan R15 lengkap
--   ArmIk.solve(arm, offset, weight)        HANYA di dalam BindToSimulation (setelah Animator). Di PreSimulation, dst.
--                                           tulisannya ditimpa Animator.
-- `offset` = letak tangan kiri terhadap tangan kanan.
--   ArmIk.follow(arm, grip, offset, weight) tangan kiri ke titik di gagang senjata bersendi sendiri
--   ArmIk.carry(arm, grip, target, grasp, weight)   senjata bersendi sendiri ke `target` (ruang UpperTorso), tangan kanan ke
--                                           titik `grasp` di gagangnya. Panggil sebelum follow.
-- Tangan selalu lurus dengan lengan bawah: pergelangan tidak pernah diputar di sini (user 2026-12-29).

local LimbIk = require(script.Parent.LimbIk)

export type Arm = { Character: Model, Right: LimbIk.Limb, Left: LimbIk.Limb }

local ArmIk = {}

local function chain(character: Model, side: string): LimbIk.Limb?
	return LimbIk.chain(
		character,
		{ { `{side}UpperArm`, `{side}Shoulder` }, { `{side}LowerArm`, `{side}Elbow` }, { `{side}Hand`, `{side}Wrist` } }
	)
end

function ArmIk.new(character: Model): Arm?
	local right, left = chain(character, "Right"), chain(character, "Left")
	return if right and left then { Character = character, Right = right, Left = left } else nil
end

-- Letak senjata bersendi sendiri di ruang UpperTorso (seolah tangan kanan memegangnya kaku).
local function heldAt(arm: Arm, grip: Motor6D): CFrame
	return LimbIk.tip(arm.Right) * grip.C0 * grip.Transform * grip.C0:Inverse()
end

function ArmIk.carry(arm: Arm, grip: Motor6D, target: CFrame, grasp: Vector3, weight: number)
	local held = heldAt(arm, grip):Lerp(target, weight)
	LimbIk.reach(arm.Right, held * grasp, weight)
	grip.Transform = (LimbIk.tip(arm.Right) * grip.C0):Inverse() * held * grip.C0
end

function ArmIk.solve(arm: Arm, offset: CFrame, weight: number)
	LimbIk.reach(arm.Left, LimbIk.tip(arm.Right) * offset.Position, weight)
end

-- Senjata bersendi sendiri (MoveSet.FreeWeapon): tangan kiri menyusul titik `offset` di gagang.
function ArmIk.follow(arm: Arm, grip: Motor6D, offset: Vector3, weight: number)
	LimbIk.reach(arm.Left, heldAt(arm, grip) * offset, weight)
end

return ArmIk
