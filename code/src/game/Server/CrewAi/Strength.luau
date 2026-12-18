--!strict
-- Kekuatan kru AI: angka dasar (sama untuk semua Role) x ability Role. Fungsi murni, dipakai game dan panel SIM.
-- `config` = Config.AICrew (atau salinan percobaan dari panel SIM).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AICrewTypes = require(ReplicatedStorage.Shared.Config.AICrewConfig)

export type Ability = { [string]: number }

local Strength = {}

-- Ability lengkap sebuah Role: yang tidak disebut Role memakai nilai netral.
function Strength.ability(config: any, role: AICrewTypes.Role): Ability
	local ability: Ability = table.clone(config.NeutralAbility)
	for name, value in role.Ability do
		ability[name] = value
	end
	return ability
end

function Strength.bagSlots(config: any, ability: Ability): number
	return config.Bag.Slots + ability.ExtraBagSlots
end

-- Waktu menambal satu tingkat lubang (dtk).
function Strength.repairSeconds(config: any, ability: Ability): number
	return config.Stats.RepairSeconds / ability.RepairSpeed
end

-- HP per detik di luar combat: 0 sampai penuh dalam Life.FullRegenSeconds, berapa pun MaxHealth-nya.
function Strength.regenPerSecond(config: any): number
	return config.Stats.MaxHealth / config.Life.FullRegenSeconds
end

-- Damage satu pukulan. `roll` 0..1 acak; kurang dari peluangnya = pukulan keras.
function Strength.meleeDamage(config: any, ability: Ability, toolDamage: number, roll: number): number
	local heavy = if roll < ability.HeavyHitChance then config.HeavyHitMultiplier else 1
	return toolDamage * config.ToolDamageRatio * heavy
end

-- true bila tembakan meriam ini tidak memakai Cannonball.
function Strength.savesCannonball(ability: Ability, roll: number): boolean
	return roll < ability.FreeCannonballChance
end

return Strength
