--!strict
-- ToolSkillService: Active Skill tool (Cutlass "Slash Dash"). Menyiapkan input & constraint untuk
-- DashSkillSimulation, lalu memukul semua musuh yang dilewati badan pemain selama dash, sekali per musuh.
-- Siaran: Remote "CombatEvent" { Type = "SkillHit", Attacker, SkillId, Order, Target, Position, Killed } ke semua klien;
--   angka damage tetap dari CombatService. `Order` = musuh ke berapa dalam dash itu.

local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local DashSkillSimulation = require(ReplicatedStorage.GameShared.DashSkillSimulation)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local ModelReach = require(ReplicatedStorage.GameShared.ModelReach)
local Net = require(ReplicatedStorage.Shared.Net)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local CrewTraining = require(script.Parent.Parent.Fort.CrewTraining)
local CombatService = require(script.Parent.CombatService)

local KEYS = { Enum.KeyCode.R, Enum.KeyCode.ButtonL2 }
local ToolSkillsConfig = Config.ToolSkills
local MeleeConfig = Config.Combat.Melee

-- `StartAt` = dash yang sedang dihitung; `Last` = posisi badan saat terakhir diperiksa; `Damage` ikut tier tool.
type Sweep = { StartAt: number, Last: Vector3, Damage: number, Struck: { [Model]: boolean }, Count: number }

local ToolSkillService = {}

local sweeps: { [Player]: Sweep } = {}

local function buildInput(player: Player)
	local context = Instance.new("InputContext")
	context.Name = DashSkillSimulation.Name
	local action = Instance.new("InputAction")
	action.Name = DashSkillSimulation.ActionName
	action.Type = Enum.InputActionType.Bool
	for index, keyCode in KEYS do
		local binding = Instance.new("InputBinding")
		binding.Name = `Key{index}`
		binding.KeyCode = keyCode
		binding.Parent = action
	end
	action.Parent = context
	context.Parent = player
end

local function onCharacter(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	local attachment = root and root:WaitForChild("RootAttachment", 10)
	if not root or not attachment or not attachment:IsA("Attachment") then
		return
	end
	for name, value in
		{
			SkillId = "",
			SkillPhase = "",
			SkillStartAt = 0,
			SkillReadyAt = 0,
			SkillDirection = Vector3.zero,
			SkillHeld = false,
			SkillReleased = false,
		} :: { [string]: any }
	do
		root:SetAttribute(name, value)
	end
	local force = Instance.new("LinearVelocity")
	force.Name = DashSkillSimulation.Name
	force.Attachment0 = attachment
	force.RelativeTo = Enum.ActuatorRelativeTo.World
	force.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	force.PrimaryTangentAxis = Vector3.xAxis
	force.SecondaryTangentAxis = Vector3.zAxis
	force.MaxForce = ToolSkillsConfig.SlashDash.MaxForce
	force.Enabled = false
	force.Parent = root
end

local function onPlayer(player: Player)
	buildInput(player)
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

local function strike(player: Player, sweep: Sweep, skillId: string, skill: any, from: Vector3, to: Vector3)
	for _, model in CombatService:GetModels("Enemy") do
		if sweep.Struck[model] or (not MeleeConfig.HitsShips and CombatService:IsKind(model, "Ship")) then
			continue
		end
		local point, gap = ModelReach.closestToSegment(model, from, to)
		if not point or gap > skill.HitRadius then
			continue
		end
		sweep.Struck[model] = true
		sweep.Count += 1
		local _, killed = CombatService:Damage(model, CrewTraining.apply(sweep.Damage), {
			Position = point,
			Attacker = player,
			Styled = ToolSkillsConfig[skillId].Feel ~= nil,
		})
		Net.event("CombatEvent"):FireAllClients({
			Type = "SkillHit",
			Attacker = player,
			SkillId = skillId,
			Order = sweep.Count,
			Target = model,
			Position = point,
			Killed = killed == true,
		})
	end
end

-- Dijalankan di luar simulasi: posisi badan sudah final untuk langkah ini.
local function sweepPlayer(player: Player)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") or root:GetAttribute("SkillPhase") ~= "Dash" then
		sweeps[player] = nil
		return
	end
	local skillId = root:GetAttribute("SkillId") :: string
	local skill = ToolSkillsConfig[skillId]
	local startAt = root:GetAttribute("SkillStartAt") :: number
	local elapsed = time() - startAt
	local sweep = sweeps[player]
	if not sweep or sweep.StartAt ~= startAt then
		local tool = EquippedTool.info(player)
		local damage = if tool then skill.Damage[tool.Tier] else 0
		sweep = { StartAt = startAt, Last = root.Position, Damage = damage, Struck = {}, Count = 0 }
		sweeps[player] = sweep
	end
	local from = sweep.Last
	sweep.Last = root.Position
	if elapsed >= skill.DashDelay and elapsed <= skill.DashDelay + skill.DashTime then
		local direction = root:GetAttribute("SkillDirection") :: Vector3
		strike(player, sweep, skillId, skill, from, root.Position + direction * skill.HitAhead)
	end
end

function ToolSkillService:Init()
	EnemyFactory.ensureCollisionGroups()
	PhysicsService:RegisterCollisionGroup(DashSkillSimulation.DashGroup)
	PhysicsService:CollisionGroupSetCollidable(DashSkillSimulation.DashGroup, EnemyFactory.LandGroup, false)
	Players.PlayerRemoving:Connect(function(player)
		sweeps[player] = nil
	end)
end

function ToolSkillService:Start()
	DashSkillSimulation.initialize()
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerAdded:Connect(onPlayer)
	RunService.PostSimulation:Connect(function()
		for _, player in Players:GetPlayers() do
			sweepPlayer(player)
		end
	end)
end

return ToolSkillService
