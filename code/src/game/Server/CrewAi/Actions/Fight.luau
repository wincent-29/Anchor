--!strict
-- Aksi "Fight" & "Protect": lawan musuh darat dengan paket tool tetap: Flintlock dari jauh, Cutlass dari dekat (Duel).
-- Siapa lawannya & kapan maju diputuskan otak kelompok (CrewAiService -> Squad/Team).
-- Protect melawan musuh yang mengancam teman yang tumbang.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Squad = require(script.Parent.Parent.Parent.Squad)
local Sight = require(script.Parent.Parent.Parent.World.Sight)
local Bag = require(script.Parent.Parent.Bag)
local Crew = require(script.Parent.Parent.Crew)
local Duel = require(script.Parent.Parent.Duel)
local Strength = require(script.Parent.Parent.Strength)
local Types = require(script.Parent.Parent.Types)
local Weapons = require(script.Parent.Parent.Weapons)

local CrewConfig = Config.AICrew

local random = Random.new()

-- Flintlock: dalam jangkauan, ada peluru, dan tidak terhalang.
local function shoot(crew: Types.Crew, origin: Vector3, target: Vector3): (number?, number?)
	local ranged = crew.Ranged.Ranged
	if
		not ranged
		or not Weapons.canShoot(crew)
		or (target - origin).Magnitude > ranged.Range
		or not Sight.clear(origin, target)
	then
		return nil, nil
	end
	Bag.take(crew, ranged.Ammo, ranged.AmmoPerShot)
	Net.event("CombatEvent"):FireAllClients({ Type = "Shot", Origin = origin, Position = target })
	return crew.Ranged.UseCooldown, ranged.Damage * CrewConfig.ToolDamageRatio.Ranged
end

local function attack(crew: Types.Crew, enemy: Model)
	Crew.show(crew, "Fighting")
	if Duel.step(crew.Fighter, enemy) then
		crew.CombatAt = os.clock()
	end
end

local function stop(crew: Types.Crew)
	Duel.stop(crew.Fighter)
end

local Fight = {}

-- Data bertarung satu kru AI (dibuat sekali oleh CrewAiService).
function Fight.fighter(crew: Types.Crew): Duel.Fighter
	return {
		Body = crew.Body,
		Mind = Squad.member(crew.Body.Model, function(key)
			Crew.say(crew, key)
		end),
		Melee = crew.Melee,
		Reach = Duel.reach(crew.Melee),
		WalkSpeed = CrewConfig.Stats.WalkSpeed,
		NextAttack = 0,
		MeleeDamage = function()
			local melee = crew.Melee.Melee
			local base = if melee then melee.Damage else 0
			return Strength.meleeDamage(CrewConfig, crew.Ability, base, random:NextNumber())
		end,
		Shoot = function(origin, target)
			return shoot(crew, origin, target)
		end,
	}
end

Fight.Fight = {
	step = function(crew, view)
		if view.Enemy then
			attack(crew, view.Enemy)
		end
	end,
	stop = stop,
} :: Types.Action

Fight.Protect = {
	step = function(crew, view)
		local downed = view.Downed
		local threat = if downed then downed.Threat else nil
		if not downed or not threat then
			return
		end
		Crew.say(crew, "Protect")
		if crew.Body.Mode == "Land" then
			attack(crew, threat)
		else
			Crew.travel(crew, downed.Position, CrewConfig.Follow.Distance) -- turun ke pulaunya dulu
		end
	end,
	stop = stop,
} :: Types.Action

return Fight
