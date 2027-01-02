--!strict
-- EnemyService: musuh darat (jenisnya di EnemiesConfig.Land). Satu loop untuk semua musuh; keputusan AI ada di Enemies/LandBrain,
-- cara bertarung bersama (giliran, mundur, menutup teman) di Squad.
-- API: Spawn(enemyId, cframe, island, options?) -> Model? (cframe = titik di permukaan tanah pulau), Clear(),
--   Remove(model) (tanpa hadiah), Banish(model) (sama, tetapi larut seperti saat kalah), sinyal Died (DeathInfo),
--   ClearAbove(layer) (hapus musuh di layer yang lebih jauh dari itu).
-- Kontrak: Model di Workspace.World.Enemies, Tag "Enemy", Attribute EnemyId/DisplayName/Health/MaxHealth/Attacking/
--   StaggerCount (naik tiap terhuyung)/SpawnedAt/Dead.
-- Terdaftar di CombatService (Team "Enemy", DamageStat "EnemyDamage"). Mati -> Gold (EnemyRewardService),
-- jatuhan "EnemyDrop", lalu muncul lagi di titik asal setelah RespawnSeconds bila tidak ada pemain di dekatnya.
-- Attribute Workspace "DevEnemiesFrozen" = true membuat semua musuh diam.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local Knock = require(script.Parent.Parent.Enemies.Knock)
local LandBrain = require(script.Parent.Parent.Enemies.LandBrain)
local Route = require(script.Parent.Parent.Enemies.Route)
local Shooter = require(script.Parent.Parent.Enemies.Shooter)
local Targets = require(script.Parent.Parent.Enemies.Targets)
local Squad = require(script.Parent.Parent.Squad)
local NpcSwim = require(script.Parent.Parent.World.NpcSwim)
local Surface = require(script.Parent.Parent.World.Surface)
local CombatService = require(script.Parent.CombatService)
local ContainerService = require(script.Parent.ContainerService)
local EnemyRewardService = require(script.Parent.EnemyRewardService)
local GameSessionService = require(script.Parent.GameSessionService)

local EnemiesConfig = Config.Enemies
local EnemyAnimations = Config.EnemyAnimations
local LandSpawn = EnemiesConfig.LandSpawn

-- SpotId ditulis ke Attribute model. OneTime = tidak muncul lagi setelah mati (musuh quest). Hunt = mengejar tanpa
-- DetectRange & batas pulang (LandBrain). NoReward = tanpa Gold & jatuhan. Prey = Candidate.Key yang diincar lebih dulu.
export type SpawnOptions = {
	SpotId: string?,
	OneTime: boolean?,
	Hunt: boolean?,
	NoReward: boolean?,
	Prey: Instance?,
	HealthScale: number?, -- pengali HP jenisnya (miniboss misi / Final Siege)
	DamageScale: number?, -- pengali damage serangan (Final Siege)
	DisplayName: string?,
}
export type DeathInfo = { Model: Model, EnemyId: string, SpotId: string?, Island: Model, Position: Vector3 }
type Pending = { At: number, EnemyId: string, Point: Vector3, Island: Model }

local EnemyService = {}

local diedEvent = Instance.new("BindableEvent")
EnemyService.Died = diedEvent.Event -- (DeathInfo), setelah HP habis

local random = Random.new()
local enemies: { [Model]: LandBrain.Enemy } = {}
local pending: { Pending } = {}
local accumulator = 0
local squad = Squad.new(Config.Squad.Modes.Easy)

local function groundOf(island: Model): BasePart?
	local ground = island.PrimaryPart or island:FindFirstChild("Ground")
	return if ground and ground:IsA("BasePart") then ground else nil
end

-- Berhenti bertarung lalu memudar.
local function collapse(enemy: LandBrain.Enemy)
	enemy.Dead = true
	local model = enemy.Model
	CombatService:Unregister(model)
	enemies[model] = nil
	Squad.leave(enemy.Mind)
	model:SetAttribute("Attacking", false)
	Shooter.cancel(enemy, os.clock())
	model:SetAttribute("Health", 0)
	enemy.Root.Anchored = true
	-- Jatuh & memudarnya digambar klien (Client/Enemies/EnemyAnimator). Tag dicabut agar bar HP hilang.
	model:SetAttribute("Dead", true)
	model:RemoveTag(EnemyFactory.LandTag)
	local death = EnemiesConfig.LandDeath[enemy.Definition.Species]
	task.delay(death.Delay + death.Fade, function()
		model:Destroy()
	end)
end

local function die(enemy: LandBrain.Enemy, hit: CombatService.Hit)
	if enemy.Dead then
		return
	end
	local model = enemy.Model
	local definition = enemy.Definition
	local point = enemy.Root.Position
	collapse(enemy)

	if model:GetAttribute("NoReward") ~= true then
		EnemyRewardService:Defeated(
			model:GetAttribute("DisplayName") or definition.DisplayName,
			definition.Gold,
			hit.Attacker,
			hit.ByCrewAi
		)
		if random:NextNumber() < definition.LootChance then
			ContainerService:Spawn("EnemyDrop", CFrame.new(Surface.find(enemy.Ground, point)), 1, true)
		end
	end

	local island = enemy.Ground.Parent :: Model
	diedEvent:Fire({
		Model = model,
		EnemyId = enemy.Id,
		SpotId = model:GetAttribute("SpotId"),
		Island = island,
		Position = point,
	})
	if island:GetAttribute("Kind") == "Fortress" or model:GetAttribute("OneTime") == true then
		return -- tidak ada yang menetap di Fortress; musuh quest hanya sekali
	end
	table.insert(pending, {
		At = os.clock() + LandSpawn.RespawnSeconds,
		EnemyId = enemy.Id,
		Point = enemy.Home,
		Island = island,
	})
end

function EnemyService:Spawn(enemyId: string, cframe: CFrame, island: Model, options: SpawnOptions?): Model?
	local definition = EnemiesConfig.Land[enemyId]
	local ground = groundOf(island)
	if not definition or not ground then
		warn(`[Enemy] Spawn gagal: {enemyId} di {island.Name}`)
		return nil
	end
	EnemyFactory.ensureCollisionGroups()

	local modeName = GameSessionService:GetMode() or "Easy"
	local modeScale = EnemiesConfig.ModeScaling[modeName] or EnemiesConfig.ModeScaling.Easy
	local layer = (island:GetAttribute("Layer") or 1) :: number
	local crewMultiplier = CrewScaling.enemyHealth(GameSessionService:GetCrewSize(), Config.CrewScaling)
	local base = definition.Health * modeScale.Health * (options and options.HealthScale or 1)
	local maxHealth = EnemyFactory.scaledHealth(base, layer, crewMultiplier)
	local point = Surface.find(ground, cframe.Position)
	local model = EnemyFactory.land(enemyId, definition, point, random:NextNumber(0, 2 * math.pi), maxHealth, layer)
	if options then
		model:SetAttribute("SpotId", options.SpotId)
		model:SetAttribute("OneTime", options.OneTime)
		model:SetAttribute("NoReward", options.NoReward)
		model:SetAttribute("DisplayName", options.DisplayName or definition.DisplayName)
	end
	local animated = EnemyFactory.prepareAnimation(model, enemyId)
	local root = model.PrimaryPart :: BasePart
	local humanoid = model:FindFirstChildOfClass("Humanoid") :: Humanoid

	local layout = island:FindFirstChild("Layout")
	local damageScale = (if options and options.DamageScale then options.DamageScale else 1) * modeScale.Damage
	local attackSpeed = math.max(modeScale.AttackSpeed, 0.1)
	local chaseSpeed = math.max(modeScale.ChaseSpeed, 0.1)
	local baseShot = Config.EnemyShots.Weapons[enemyId]
	local shot = baseShot
	if baseShot and (damageScale ~= 1 or attackSpeed ~= 1) then
		local scaled = table.clone(baseShot)
		scaled.Damage = math.max(1, math.round(baseShot.Damage * damageScale))
		scaled.Aim = baseShot.Aim / attackSpeed
		scaled.Lock = math.min(baseShot.Lock / attackSpeed, scaled.Aim)
		scaled.Reload = baseShot.Reload / attackSpeed
		scaled.BurstInterval = baseShot.BurstInterval / attackSpeed
		shot = scaled
	end
	local enemy: LandBrain.Enemy = {
		Id = enemyId,
		Definition = definition,
		Model = model,
		Root = root,
		Humanoid = humanoid,
		Ground = ground,
		Top = ground.Position.Y + ground.Size.Y / 2,
		Route = if layout
			then Route.new(math.max(definition.BodySize.X, definition.BodySize.Z) * 0.55, definition.Height)
			else nil,
		SightHeight = (layout and layout:GetAttribute("SightHeight") or math.huge) :: number,
		Siege = island:GetAttribute("Kind") == "Fortress",
		DamageScale = damageScale,
		AttackSpeed = attackSpeed,
		ChaseSpeed = chaseSpeed,
		Hunt = options ~= nil and options.Hunt == true,
		Prey = if options then options.Prey else nil,
		Home = point,
		RootHeight = EnemyFactory.rootHeight(enemyId, definition),
		Health = maxHealth,
		MaxHealth = maxHealth,
		Dead = false,
		Mind = Squad.member(model),
		Options = {},
		Target = nil,
		Returning = false,
		AttackStart = nil,
		Windup = definition.AttackWindup / attackSpeed,
		NextAttack = 0,
		Gun = if shot then Shooter.new(shot) else nil,
		WanderUntil = 0,
		WanderPoint = nil,
		MoveGoal = nil,
		MoveTime = 0,
		StuckPos = root.Position,
		StuckTime = os.clock(),
		Asleep = true,
		AlertUntil = 0,
		StaggerUntil = if animated then os.clock() + EnemyAnimations.RiseSeconds else 0, -- diam selama bangkit
		Knock = nil,
	}
	enemies[model] = enemy

	CombatService:Register(model, {
		Team = "Enemy",
		Kind = "Land",
		DamageStat = "EnemyDamage",
		Push = function(push)
			if enemy.Dead then
				return
			end
			local taken = definition.KnockTaken
			if push.ByLevel then
				local distance = push.ByLevel[definition.Level]
				if not distance then
					return
				end
				push = table.clone(push)
				push.Distance = distance
			elseif taken then
				push = table.clone(push)
				push.Distance = (push.Distance or 0) * taken
				push.Lift = (push.Lift or 0) * taken
			end
			local now = os.clock()
			Knock.push(enemy, push, now)
			if enemy.StaggerUntil - now >= EnemyAnimations.StaggerSeconds then
				model:SetAttribute("StaggerCount", ((model:GetAttribute("StaggerCount") or 0) :: number) + 1)
			end
		end,
		Damage = function(amount, hit)
			if enemy.Dead then
				return false, 0
			end
			local dealt = math.min(amount, enemy.Health)
			enemy.Health -= dealt
			model:SetAttribute("Health", enemy.Health)
			local now = os.clock()
			enemy.AlertUntil = now + LandSpawn.AlertSeconds
			Squad.hit(enemy.Mind, dealt / enemy.MaxHealth, hit.Attacker or hit.Source, now)
			if enemy.Health <= 0 then
				die(enemy, hit)
				return true, dealt
			end
			return false, dealt
		end,
	})

	model.Parent = EnemyFactory.folder()
	pcall(function()
		root:SetNetworkOwner(nil)
	end)
	return model
end

-- Hapus satu musuh tanpa hadiah & tanpa sinyal Died.
function EnemyService:Remove(model: Model)
	if enemies[model] then
		enemies[model] = nil
		CombatService:Unregister(model)
		model:Destroy()
	end
end

-- Musuh misi yang tidak diperlukan lagi: larut di tempat, tanpa hadiah & tanpa sinyal Died.
function EnemyService:Banish(model: Model)
	local enemy = enemies[model]
	if enemy then
		collapse(enemy)
	end
end

function EnemyService:Clear()
	for model in enemies do
		CombatService:Unregister(model)
		model:Destroy()
	end
	table.clear(enemies)
	table.clear(pending)
end

-- Musuh di pulau yang layernya lebih luar dari `layer`, juga yang pulaunya sudah tidak ada.
function EnemyService:ClearAbove(layer: number)
	local function isAbove(island: Instance?): boolean
		return island == nil or island.Parent == nil or ((island:GetAttribute("Layer") or 1) :: number) > layer
	end
	for model, enemy in enemies do
		if isAbove(enemy.Ground.Parent) then
			CombatService:Unregister(model)
			enemies[model] = nil
			model:Destroy()
		end
	end
	for index = #pending, 1, -1 do
		if isAbove(pending[index].Island) then
			table.remove(pending, index)
		end
	end
end

local function nearestDistance(list: { LandBrain.Candidate }, position: Vector3): number
	local best = math.huge
	for _, candidate in list do
		best = math.min(best, (candidate.Root.Position - position).Magnitude)
	end
	return best
end

local function processRespawns(list: { LandBrain.Candidate }, now: number)
	for index = #pending, 1, -1 do
		local entry = pending[index]
		if now >= entry.At then
			if not entry.Island.Parent then
				table.remove(pending, index)
			elseif nearestDistance(list, entry.Point) >= LandSpawn.RespawnClearDistance then
				table.remove(pending, index)
				EnemyService:Spawn(entry.EnemyId, CFrame.new(entry.Point), entry.Island)
			end
		end
	end
end

-- Melihat sekeliling, lalu otak kelompok membagi sasaran & peran.
local function coordinate(active: { LandBrain.Enemy }, list: { LandBrain.Candidate }, now: number)
	local mode = Config.Squad.Modes[GameSessionService:GetMode() or "Easy"] or Config.Squad.Modes.Easy
	squad:SetSide(mode)
	local foes: { [Instance]: Squad.Foe } = {}
	for _, candidate in list do
		if not candidate.Bait then
			local root = candidate.Root
			foes[candidate.Key] = {
				Key = candidate.Key,
				Position = root.Position,
				Look = root.CFrame.LookVector,
				Limit = mode.Attackers,
				Shooters = mode.Shooters,
			}
		end
	end
	local entries: { Squad.Entry } = {}
	for _, enemy in active do
		local options = LandBrain.sense(enemy, list, now)
		if #options == 0 or options[1].Key == enemy.Prey then
			Squad.leave(enemy.Mind)
			continue
		end
		local reachable: { Squad.Foe } = {}
		for _, candidate in options do
			table.insert(reachable, foes[candidate.Key])
		end
		table.insert(entries, {
			Member = enemy.Mind,
			Position = enemy.Root.Position,
			Foes = reachable,
			Allows = function(point)
				return LandBrain.allows(enemy, point)
			end,
			Ground = enemy.Ground,
			Reach = enemy.Definition.AttackRange,
			Range = if enemy.Gun then enemy.Gun.Shot else nil,
		})
	end
	squad:Step(entries, now)
end

local function think()
	local now = os.clock()
	local list = Targets.list()
	local active: { LandBrain.Enemy } = {}
	local frozen = Workspace:GetAttribute("DevEnemiesFrozen") == true
	for model, enemy in enemies do
		if not model.Parent or not enemy.Root.Parent then
			enemies[model] = nil
			CombatService:Unregister(model)
		elseif frozen or nearestDistance(list, enemy.Root.Position) > LandSpawn.ActiveDistance then
			LandBrain.sleep(enemy)
		else
			table.insert(active, enemy)
		end
	end
	Safe.call("Enemy", coordinate, active, list, now)
	for _, enemy in active do
		Safe.call("Enemy", LandBrain.think, enemy, squad, now)
	end
	Safe.call("Enemy", processRespawns, list, now)
end

function EnemyService:Init()
	EnemyFactory.ensureCollisionGroups()
end

function EnemyService:Start()
	RunService.Heartbeat:Connect(function(dt)
		local now = os.clock()
		for _, enemy in enemies do
			NpcSwim.step(enemy.Root, enemy.Humanoid)
			if enemy.Knock then
				Knock.step(enemy, now, function(point)
					return LandBrain.clamp(enemy, point)
				end)
			end
			Shooter.tick(enemy, squad, now)
		end
		accumulator += dt
		if accumulator < LandSpawn.ThinkInterval then
			return
		end
		accumulator = 0
		think()
	end)
end

return EnemyService
