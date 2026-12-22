--!strict
-- Aksi "Fight" & "Protect": lawan musuh darat dengan paket tool tetap: Flintlock dari jauh, Cutlass dari dekat (Weapons).
-- Protect melawan musuh yang mengancam teman yang tumbang.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local CombatService = require(script.Parent.Parent.Parent.Services.CombatService)
local CrewTraining = require(script.Parent.Parent.Parent.Fort.CrewTraining)
local Bag = require(script.Parent.Parent.Bag)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Strength = require(script.Parent.Parent.Strength)
local Types = require(script.Parent.Parent.Types)
local Weapons = require(script.Parent.Parent.Weapons)

local CrewConfig = Config.AICrew
local MELEE_STOP = 0.6 -- berhenti pada bagian ini dari jangkauan pukul, supaya tidak meleset saat musuh bergerak

local random = Random.new()

local function attack(crew: Types.Crew, enemy: Model)
	Crew.show(crew, "Fighting")
	local body = crew.Body
	local target = enemy:GetPivot().Position
	local origin = body.Root.Position
	local distance = (target - origin).Magnitude
	local tool = Weapons.pick(crew, distance)
	local ranged, melee = tool.Ranged, tool.Melee
	local range, stopDistance = 0, 0
	if ranged then
		range, stopDistance = ranged.Range, CrewConfig.RangedStandoff
	elseif melee then
		range, stopDistance = melee.Range, melee.Range * MELEE_STOP
	end

	local canHit = distance <= range and (not ranged or Weapons.clearShot(origin, target))
	if body.Mode == "Land" then
		-- Terhalang = terus mendekat sampai sasaran terlihat.
		Body.walkLand(body, target, if canHit then stopDistance else 1, CrewConfig.Stats.WalkSpeed)
	end
	local now = os.clock()
	if not canHit or now < crew.NextAttack then
		return
	end
	crew.NextAttack = now + tool.UseCooldown
	crew.CombatAt = now
	Body.face(body, target)
	local damage = 0
	if ranged then
		Bag.take(crew, ranged.Ammo, ranged.AmmoPerShot)
		damage = ranged.Damage * CrewConfig.ToolDamageRatio
		Net.event("CombatEvent"):FireAllClients({ Type = "Shot", Origin = origin, Position = target })
	elseif melee then
		damage = Strength.meleeDamage(CrewConfig, crew.Ability, melee.Damage, random:NextNumber())
	end
	CombatService:Damage(enemy, CrewTraining.apply(damage), { Position = target, ByCrewAi = true })
end

local Fight: Types.Action = {
	step = function(crew, view)
		if view.Enemy then
			attack(crew, view.Enemy)
		end
	end,
}

local Protect: Types.Action = {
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
}

return { Fight = Fight, Protect = Protect }
