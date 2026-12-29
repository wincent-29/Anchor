--!strict
-- Mata kru AI: membaca dunia menjadi View (untuk aksi) dan Brain.Situation (untuk keputusan).
-- `scan()` dipanggil sekali per putaran, lalu `view()` sekali per AI.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local CombatService = require(script.Parent.Parent.Services.CombatService)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local LifeService = require(script.Parent.Parent.Services.LifeService)
local Sight = require(script.Parent.Parent.World.Sight)
local Brain = require(script.Parent.Brain)
local Crew = require(script.Parent.Crew)
local Places = require(script.Parent.Places)
local Types = require(script.Parent.Types)
local Vitals = require(script.Parent.Vitals)
local Weapons = require(script.Parent.Weapons)

local CrewConfig = Config.AICrew

type Enemy = { Model: Model, Position: Vector3 }
export type Scene = { Enemies: { Enemy }, Downed: { Types.DownedTarget } }

local Perception = {}

local function nearestEnemy(enemies: { Enemy }, position: Vector3, leash: Vector3?): (Model?, number)
	local best: Model? = nil
	local bestDistance = math.huge
	for _, enemy in enemies do
		local distance = (enemy.Position - position).Magnitude
		if distance < bestDistance and (not leash or (enemy.Position - leash).Magnitude <= CrewConfig.LeashRange) then
			best, bestDistance = enemy.Model, distance
		end
	end
	return best, bestDistance
end

-- Musuh yang boleh dilawan dari `position`, dalam batas `leash`.
local function reachable(enemies: { Enemy }, position: Vector3, leash: Vector3): { Model }
	local list: { Model } = {}
	for _, enemy in enemies do
		if
			(enemy.Position - position).Magnitude <= CrewConfig.Brain.FightRange
			and (enemy.Position - leash).Magnitude <= CrewConfig.LeashRange
		then
			table.insert(list, enemy.Model)
		end
	end
	return list
end

function Perception.scan(): Scene
	local enemies: { Enemy } = {}
	for _, model in CombatService:GetModels("Enemy") do
		if CombatService:IsKind(model, "Land") then
			table.insert(enemies, { Model = model, Position = model:GetPivot().Position })
		end
	end

	local downed: { Types.DownedTarget } = {}
	local function add(target: any)
		-- Di laut tidak bisa dijangkau.
		if Places.at(target.Position) then
			target.Threat, target.ThreatDistance = nearestEnemy(enemies, target.Position)
			table.insert(downed, target)
		end
	end
	local now = Workspace:GetServerTimeNow()
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if player:GetAttribute("LifeState") == "Downed" and root and root:IsA("BasePart") then
			add({
				Key = player,
				Position = root.Position,
				SecondsLeft = math.max(((player:GetAttribute("LifeEndsAt") or now) :: number) - now, 0),
				IsPlayer = true,
				StartHelp = function(helper: Types.Crew)
					return LifeService:StartHelp(player, helper)
				end,
				StopHelp = function(helper: Types.Crew)
					LifeService:StopHelp(player, helper)
				end,
				Finish = function(helper: Types.Crew)
					LifeService:Revive(player, helper)
				end,
			})
		end
	end
	for _, other in Vitals.downed() do
		add({
			Key = other,
			Position = other.Body.Root.Position,
			SecondsLeft = Vitals.secondsLeft(other),
			IsPlayer = false,
			StartHelp = function(helper: Types.Crew)
				return Vitals.startHelp(other, helper)
			end,
			StopHelp = function(helper: Types.Crew)
				Vitals.stopHelp(other, helper)
			end,
			Finish = function()
				Vitals.revive(other)
			end,
		})
	end
	return { Enemies = enemies, Downed = downed }
end

-- Pemain yang diikuti; bila ia keluar, anggota kru pertama menggantikannya.
local function leaderPosition(crew: Types.Crew): Vector3?
	local leader = crew.Leader
	if not leader or not leader.Parent then
		leader = GameSessionService:GetMembers()[1]
		crew.Leader = leader
	end
	local character = leader and leader.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root.Position else nil
end

-- Pemain didahulukan, lalu yang waktunya paling sedikit.
local function pickDowned(crew: Types.Crew, downed: { Types.DownedTarget }): Types.DownedTarget?
	local position = crew.Body.Root.Position
	local best: Types.DownedTarget? = nil
	for _, target in downed do
		if
			target.Key ~= crew
			and Crew.isFree(crew, target.Key)
			and (target.Position - position).Magnitude <= CrewConfig.ReviveRange
		then
			if
				not best
				or (target.IsPlayer and not best.IsPlayer)
				or (target.IsPlayer == best.IsPlayer and target.SecondsLeft < best.SecondsLeft)
			then
				best = target
			end
		end
	end
	return best
end

function Perception.view(crew: Types.Crew, scene: Scene): (Types.View, Brain.Situation)
	local body = crew.Body
	local position = body.Root.Position
	local leader = leaderPosition(crew)

	-- Tidak mengejar musuh terlalu jauh dari pemain / titik loot. Perintah lain: hanya membela diri.
	local leash = position
	if crew.Order == "Loot" and crew.LootPoint then
		leash = crew.LootPoint
	elseif crew.Order == "Follow" and leader and body.Mode == "Land" then
		leash = leader
	end
	local enemy: Model? = nil
	local enemyDistance = math.huge
	if body.Mode == "Land" or Weapons.canShoot(crew) then
		enemy, enemyDistance = nearestEnemy(scene.Enemies, position, leash)
	end
	-- Dari dek hanya musuh yang bisa ditembak; selain itu AI lebih berguna mengurus kapal.
	if enemy and body.Mode ~= "Land" then
		local inRange = enemyDistance <= CrewConfig.Brain.FightRange
		if not inRange or not Sight.clear(position, enemy:GetPivot().Position) then
			enemy, enemyDistance = nil, math.huge
		end
	end

	local target = pickDowned(crew, scene.Downed)
	return {
		Enemy = enemy,
		Enemies = if body.Mode == "Land" then reachable(scene.Enemies, position, leash) else {},
		EnemyDistance = enemyDistance,
		Downed = target,
		LeaderPosition = leader,
	}, {
		HealthRatio = crew.Health / CrewConfig.Stats.MaxHealth,
		WalkSpeed = CrewConfig.Stats.WalkSpeed,
		EnemyDistance = enemyDistance,
		Downed = if target
			then {
				Distance = (target.Position - position).Magnitude,
				SecondsLeft = target.SecondsLeft,
				EnemyDistance = target.ThreatDistance,
				IsPlayer = target.IsPlayer,
			}
			else nil,
		Current = crew.Action,
	}
end

return Perception
