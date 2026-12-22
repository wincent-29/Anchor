--!strict
-- Mastery Boarding Axe (kontrak: Services/MoveHitService): Cleave Down yang mengalahkan musuh mengisi penuh skill-nya.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)

local BoardingAxe = {}

function BoardingAxe.OnHit(context: any, _model: Model, _hit: any, _point: Vector3, killed: boolean)
	local state = context.State
	if killed and state.IsSkill and state.Tier >= context.Set.Extra.RefillTier then
		MoveSimulation.refill(context.Root, state.Slot)
	end
end

return BoardingAxe
