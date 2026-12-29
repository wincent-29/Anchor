--!strict
-- Mastery Boarding Axe (kontrak: Services/MoveHitService): Cleave Down yang mengalahkan sasaran utamanya mengisi penuh skill-nya.
-- Korban guncangan (Splash) tidak dihitung, supaya skill tidak bisa dipakai tanpa henti di tengah gerombolan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)

local BoardingAxe = {}

function BoardingAxe.OnHit(context: any, _model: Model, hit: any, _point: Vector3, killed: boolean)
	local state = context.State
	if killed and not hit.Splash and state.IsSkill and state.Tier >= context.Set.Extra.RefillTier then
		MoveSimulation.refill(context.Root, state.Slot)
	end
end

return BoardingAxe
