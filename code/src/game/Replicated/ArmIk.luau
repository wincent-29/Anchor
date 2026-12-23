--!strict
-- Meletakkan tangan tepat di tempatnya (kiri di gagang, kanan di letak pedang yang dipikul): IK dua tulang (bahu, siku, pergelangan) dari pose animasi.
-- IKControl bawaan tidak dipakai: di sendi AnimationConstraint ia meleset sampai 1 stud walau gagangnya terjangkau.
--   local arm = ArmIk.new(character)        nil bila badannya bukan R15 lengkap
--   ArmIk.solve(arm, offset, weight)        HANYA di dalam BindToSimulation (setelah Animator). Di PreSimulation, dst.
--                                           tulisannya ditimpa Animator.
-- `offset` = letak tangan kiri terhadap tangan kanan.
--   ArmIk.hold(arm, target, weight)         tangan KANAN ke `target` (ruang UpperTorso). Panggil sebelum solve.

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

function ArmIk.hold(arm: Arm, target: CFrame, weight: number)
	LimbIk.place(arm.Right, target, weight)
end

function ArmIk.solve(arm: Arm, offset: CFrame, weight: number)
	LimbIk.place(arm.Left, LimbIk.tip(arm.Right) * offset, weight)
end

return ArmIk
