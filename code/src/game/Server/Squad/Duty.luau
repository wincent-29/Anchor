--!strict
-- Perubahan peran satu anggota kelompok: state-nya, dan tempatnya sebagai penyerang / penembak aktif (Token).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Types = require(script.Parent.Types)
local SquadConfig = require(ReplicatedStorage.Shared.Config).Squad

local Turn = SquadConfig.Turn

local random = Random.new()

local Duty = {}

function Duty.set(member: Types.Member, state: Types.State, now: number)
	if member.State == state then
		return
	end
	member.State = state
	member.StateAt = now
	member.Goal = nil
	if state == "Recover" then
		member.RecoverReadyAt = now + SquadConfig.Recover.CooldownSeconds
	end
end

function Duty.grant(member: Types.Member, now: number)
	member.Token = true
	member.HoldUntil = now + random:NextNumber(Turn.HoldMin, Turn.HoldMax)
	member.InReachAt = now
	member.Shift, member.Depth = 0, SquadConfig.Flank.ReachRatio
end

function Duty.release(member: Types.Member, now: number)
	if member.Token then
		member.Token = false
		member.WaitSince = now
	end
end

-- Melepas tempatnya bila sudah lama, atau terlalu lama tidak bisa menjangkau sasaran.
function Duty.expire(member: Types.Member, now: number)
	if not member.Token or member.Busy then
		return
	end
	if now > member.HoldUntil then
		Duty.release(member, now)
		member.RestUntil = now + Turn.RestSeconds
	elseif now - member.InReachAt > Turn.ReachSeconds then
		Duty.release(member, now)
	end
end

return Duty
