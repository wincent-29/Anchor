--!strict
-- EnemyRewardService: hadiah musuh mati. Gold dibagi rata ke seluruh kru (TradeMath.share) hanya bila dikalahkan
-- pemain atau kru AI; semua klien menerima GameNotify { Type = "EnemyDefeated", Name, Gold = bagian }.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local TradeMath = require(ReplicatedStorage.GameShared.TradeMath)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)

local EnemyRewardService = {}

function EnemyRewardService:Defeated(displayName: string, gold: number, attacker: Player?, byCrewAi: boolean?)
	if not (attacker or byCrewAi) or gold <= 0 then
		return
	end
	local receivers = GameSessionService:GetMembers()
	if #receivers == 0 then
		return
	end
	local share = TradeMath.share(gold, #receivers)
	for _, player in receivers do
		GoldService:Add(player, share)
	end
	Net.event("GameNotify"):FireAllClients({ Type = "EnemyDefeated", Name = displayName, Gold = share })
end

return EnemyRewardService
