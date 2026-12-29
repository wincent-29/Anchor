--!strict
-- Cara NPC tim kita (kru AI, guard) bertarung melawan satu musuh menurut state dari otak kelompok (Squad/Team):
-- maju memukul saat memegang giliran; selain itu mengitari, mundur, atau menutup teman sambil menembak bila bisa.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local CombatService = require(script.Parent.Parent.Services.CombatService)
local CrewTraining = require(script.Parent.Parent.Fort.CrewTraining)
local Squad = require(script.Parent.Parent.Squad)
local Facing = require(script.Parent.Parent.Squad.Facing)
local Team = require(script.Parent.Parent.Squad.Team)
local Body = require(script.Parent.Body)

local SquadConfig = Config.Squad

local MELEE_STOP = 0.6 -- berhenti pada bagian ini dari jangkauan pukul, supaya tidak meleset saat musuh bergerak
local GOAL_REACH = 1 -- studs

export type Fighter = {
	Body: Body.Body,
	Mind: Squad.Member,
	Melee: ToolsTypes.ToolInfo,
	WalkSpeed: number,
	NextAttack: number,
	MeleeDamage: () -> number,
	-- Tembak bila bisa. Hasilnya cooldown dan damage; nil = tidak menembak. Kosong = tidak punya senjata jarak jauh.
	Shoot: ((origin: Vector3, target: Vector3) -> (number?, number?))?,
}

local Duel = {}

local function move(fighter: Fighter, target: Vector3, reach: number)
	local body, mind = fighter.Body, fighter.Mind
	local root, humanoid = body.Root, body.Humanoid
	local distance = Flat.distance(target, root.Position)
	if mind.State == "Attack" or mind.State == "Free" then
		if Body.walkLand(body, target, reach * MELEE_STOP, fighter.WalkSpeed) then
			Facing.toward(root, humanoid, target)
		else
			Facing.release(root, humanoid)
		end
		return
	end
	if mind.State ~= "Recover" and distance > SquadConfig.NearRange then
		Facing.release(root, humanoid)
		Body.walkLand(body, target, SquadConfig.Circle.MaxRadius, fighter.WalkSpeed)
		return
	end
	Facing.toward(root, humanoid, target)
	local goal = mind.Goal
	if goal then
		local ratio = if mind.State == "Circle"
			then SquadConfig.Circle.SpeedRatio
			elseif mind.State == "Recover" then SquadConfig.Recover.SpeedRatio
			else 1
		Body.walkLand(body, goal, GOAL_REACH, fighter.WalkSpeed * ratio)
	else
		Body.stop(body)
	end
end

-- Satu keputusan. true bila menyerang.
function Duel.step(fighter: Fighter, enemy: Model): boolean
	local body, mind = fighter.Body, fighter.Mind
	local target = enemy:GetPivot().Position
	local origin = body.Root.Position
	local distance = (target - origin).Magnitude
	local melee = fighter.Melee.Melee
	local reach = if body.Mode == "Land" and melee then melee.Range else 0
	if body.Mode == "Land" then
		move(fighter, target, reach)
	end

	local now = os.clock()
	local inReach = distance <= reach
	if inReach then
		mind.InReachAt = now
	end
	if now < fighter.NextAttack then
		return false
	end
	local damage, cooldown: number? = 0, nil
	if inReach and mind.Token then
		if not Team.strike(mind, origin, now) then
			return false
		end
		Squad.finished(mind)
		damage, cooldown = fighter.MeleeDamage(), fighter.Melee.UseCooldown
	elseif not inReach and fighter.Shoot then
		local shotCooldown, shotDamage = fighter.Shoot(origin, target)
		if shotCooldown then
			cooldown, damage = shotCooldown, shotDamage or 0
			if body.Mode == "Ship" then
				Body.face(body, target)
			end
		end
	end
	if not cooldown then
		return false
	end
	fighter.NextAttack = now + cooldown
	CombatService:Damage(enemy, CrewTraining.apply(damage), { Position = target, Source = body.Model, ByCrewAi = true })
	return true
end

-- Selesai bertarung: menghadap arah jalannya lagi.
function Duel.stop(fighter: Fighter)
	Facing.release(fighter.Body.Root, fighter.Body.Humanoid)
	Squad.leave(fighter.Mind)
end

return Duel
