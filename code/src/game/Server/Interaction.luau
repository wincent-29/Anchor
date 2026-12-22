--!strict
-- Syarat umum memakai benda di dunia, dicek di server saat ProximityPrompt terpicu: anggota kru sesi, hidup & tidak
-- tumbang, tangan bebas (tidak duduk di kemudi / meriam), dan cukup dekat.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local GameSessionService = require(script.Parent.Services.GameSessionService)
local CharacterCheck = require(script.Parent.World.CharacterCheck)

local InteractionConfig = Config.Interaction

local Interaction = {}

-- `distance` = MaxActivationDistance prompt-nya; toleransi latensi ditambahkan di sini.
function Interaction.canUse(player: Player, position: Vector3, distance: number): boolean
	return GameSessionService:IsMember(player)
		and not CharacterCheck.isSeated(player)
		and CharacterCheck.isNear(player, position, distance + InteractionConfig.DistanceTolerance)
end

return Interaction
