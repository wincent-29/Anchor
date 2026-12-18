--!strict
-- Aksi "Fight" & "Protect": lawan musuh darat dengan paket tool Role (jarak dekat atau jauh).
-- Protect melawan musuh yang mengancam teman yang tumbang.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local CombatService = require(script.Parent.Parent.Parent.Services.CombatService)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Types = require(script.Parent.Parent.Types)

local CrewConfig = Config.AICrew
local MELEE_STOP = 0.6 -- berhenti pada bagian ini dari jangkauan pukul, supaya tidak meleset saat musuh bergerak

local function clearShot(origin: Vector3, target: Vector3): boolean
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	if not landmasses then
		return true
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { landmasses }
	params.RespectCanCollide = true
	return Workspace:Raycast(origin, target - origin, params) == nil
end

local function attack(crew: Types.Crew, enemy: Model)
	Crew.show(crew, "Fighting")
	local body = crew.Body
	local tool = crew.Tool
	local target = enemy:GetPivot().Position
	local origin = body.Root.Position
	local distance = (target - origin).Magnitude
	local ranged, melee = tool.Ranged, tool.Melee
	local range, damage, stopDistance = 0, 0, 0
	if ranged then
		range, damage, stopDistance = ranged.Range, ranged.Damage, CrewConfig.RangedStandoff
	elseif melee then
		range, damage, stopDistance = melee.Range, melee.Damage, melee.Range * MELEE_STOP
	end

	local canHit = distance <= range and (not ranged or clearShot(origin, target))
	if body.Mode == "Land" then
		-- Terhalang = terus mendekat sampai sasaran terlihat.
		Body.walkLand(body, target, if canHit then stopDistance else 1, crew.Role.WalkSpeed)
	end
	if not canHit or os.clock() < crew.NextAttack then
		return
	end
	crew.NextAttack = os.clock() + tool.UseCooldown
	Body.face(body, target)
	CombatService:Damage(enemy, damage * CrewConfig.ToolDamageRatio, { Position = target, ByCrewAi = true })
	if ranged then
		Net.event("CombatEvent"):FireAllClients({ Type = "Shot", Origin = origin, Position = target })
	end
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
