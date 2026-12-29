--!strict
-- Berjalan ke samping tanpa meluncur: pinggul (sendi Root) diputar ke arah jalan, lalu pinggang & leher diputar balik
-- supaya dada dan kepala tetap menghadap lawan. LegTwist.aim(twist, sudut, dt) tiap frame.
-- Yang diputar C0, bukan Transform: Animator menulis Transform sesudah PreSimulation, jadi perubahan di sana tertimpa.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Strafe = Config.EnemyAnimations.Strafe
local REST = math.rad(0.5) -- perubahan sekecil ini tidak ditulis

type Joint = {
	Motor: Motor6D,
	Share: number, -- bagian sudut untuk sendi ini
	Rest: CFrame,
}
export type Twist = { Joints: { Joint }, Angle: number, Written: number }

local LegTwist = {}

local function joint(model: Instance, partName: string, motorName: string, share: number): Joint?
	local part = model:FindFirstChild(partName)
	local motor = part and part:FindFirstChild(motorName)
	if not motor or not motor:IsA("Motor6D") then
		return nil
	end
	return { Motor = motor, Share = share, Rest = motor.C0 }
end

function LegTwist.new(model: Instance): Twist?
	local hips = joint(model, "LowerTorso", "Root", 1)
	local chest = joint(model, "UpperTorso", "Waist", -Strafe.Chest)
	local head = joint(model, "Head", "Neck", -Strafe.Head)
	if not hips or not chest or not head then
		return nil
	end
	return { Joints = { hips, chest, head }, Angle = 0, Written = 0 }
end

function LegTwist.aim(twist: Twist, angle: number, dt: number)
	local target = math.clamp(angle, -Strafe.MaxHips, Strafe.MaxHips)
	twist.Angle += (target - twist.Angle) * math.min(Strafe.Smoothing * dt, 1)
	if math.abs(twist.Angle - twist.Written) < REST then
		return
	end
	twist.Written = twist.Angle
	for _, item in twist.Joints do
		local rest = item.Rest
		item.Motor.C0 = CFrame.new(rest.Position) * CFrame.Angles(0, twist.Angle * item.Share, 0) * rest.Rotation
	end
end

return LegTwist
