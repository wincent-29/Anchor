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

local GOAL_REACH = 1 -- studs

export type Fighter = {
	Body: Body.Body,
	Mind: Squad.Member,
	Melee: ToolsTypes.ToolInfo,
	Reach: number,
	WalkSpeed: number,
	NextAttack: number,
	MeleeDamage: () -> number,
	-- Tembak bila bisa. Hasilnya cooldown dan damage; nil = tidak menembak. Kosong = tidak punya senjata jarak jauh.
	Shoot: ((origin: Vector3, target: Vector3) -> (number?, number?))?,
}

local Duel = {}

-- Jangkauan pukul sebuah tool; 0 = tidak bisa memukul.
function Duel.reach(tool: ToolsTypes.ToolInfo): number
	return if tool.Melee then tool.Melee.Range else 0
end

local function move(fighter: Fighter, target: Vector3)
	local body, mind = fighter.Body, fighter.Mind
	local root, humanoid = body.Root, body.Humanoid
	local state, goal = mind.State, mind.Goal
	local far = Flat.distance(target, root.Position) > SquadConfig.NearRange
	if state == "Free" or (state ~= "Recover" and far) or (state == "Attack" and not goal) then
		-- Mendekat lewat jalur biasa, tanpa tempat khusus.
		local stand = if state == "Circle"
			then SquadConfig.Circle.MaxRadius
			else fighter.Reach * SquadConfig.Flank.ReachRatio
		if Body.walkLand(body, target, stand, fighter.WalkSpeed) then
			Facing.toward(root, humanoid, target)
		else
			Facing.release(root, humanoid)
		end
		return
	end
	Facing.toward(root, humanoid, target)
	if goal then
		Body.walkLand(body, goal, GOAL_REACH, fighter.WalkSpeed * Squad.pace(mind, os.clock()))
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
	local reach = if body.Mode == "Land" then fighter.Reach else 0
	if body.Mode == "Land" then
		move(fighter, target)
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
		if not Team.strike(mind, origin) then
			return false
		end
		damage, cooldown = fighter.MeleeDamage(), Team.finished(mind, fighter.Melee.UseCooldown, now) - now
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
