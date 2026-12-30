--!strict
-- Damage & akibat gerak tool berbasis data (Config.Moves). Menyiapkan input & constraint untuk MoveSimulation, lalu
-- memeriksa tiap `Hit` setelah simulasi: posisi badan di server yang menentukan, klien tidak mengirim apa pun.
-- Perilaku khusus satu tool (Mastery, dst.): modul Server/Moves/<Tool> yang boleh berisi OnStart, OnStep, OnHit, OnEnd.
-- Siaran: Remote "CombatEvent" { Type = "MoveHit", Attacker, Set, MoveId, HitIndex, Order, Target, Position, Killed }.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local MoveTypes = require(ReplicatedStorage.Shared.Config.Moves)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local ModelReach = require(ReplicatedStorage.GameShared.ModelReach)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local Net = require(ReplicatedStorage.Shared.Net)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local ShotCast = require(script.Parent.Parent.World.ShotCast)
local CrewTraining = require(script.Parent.Parent.Fort.CrewTraining)
local CombatService = require(script.Parent.CombatService)
local InventoryService = require(script.Parent.InventoryService)

local FORCE_LIMIT = 1e6
local POINT_BLANK = Config.Combat.Melee.PointBlank
local RANGE_SLACK = Config.Combat.Melee.RangeSlack
local MIN_AWAY = 0.5 -- musuh sedekat ini dari pusat Splash terdorong searah serangan (studs)

export type Context = {
	Player: Player,
	Root: BasePart,
	State: MoveSimulation.State,
	Set: MoveTypes.MoveSet,
	Tool: any,
	Damage: number, -- damage dasar gerak ini (sudah termasuk bonus kru)
	Count: number, -- musuh yang sudah kena dalam gerak ini
	Data: { [string]: any }, -- catatan bebas milik modul tool
}
export type Behavior = {
	OnStart: ((context: Context) -> ())?,
	OnStep: ((context: Context) -> ())?,
	OnHit: ((context: Context, model: Model, hit: MoveTypes.Hit, point: Vector3, killed: boolean) -> ())?,
	OnEnd: ((context: Context) -> ())?,
}
type Track = {
	Serial: number,
	Context: Context,
	Last: Vector3,
	LastTime: number,
	Struck: { { [Model]: boolean } },
}

local MoveHitService = {}

local tracks: { [Player]: Track } = {}
local behaviors: { [string]: Behavior } = {}

-- ===== Persiapan =====

local function buildInput(player: Player)
	local context = Instance.new("InputContext")
	context.Name = MoveSimulation.Name
	local attack = Instance.new("InputAction")
	attack.Name = MoveSimulation.AttackName
	attack.Type = Enum.InputActionType.Bool
	local aim = Instance.new("InputAction")
	aim.Name = MoveSimulation.AimName
	aim.Type = Enum.InputActionType.Direction3D
	for _, action in { attack, aim } do
		local binding = Instance.new("InputBinding")
		binding.Name = "Client"
		binding.Type = Enum.InputBindingType.Scriptable
		binding.Parent = action
		action.Parent = context
	end
	context.Parent = player
end

local function onCharacter(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	local attachment = root and root:WaitForChild("RootAttachment", 10)
	if not root or not attachment or not attachment:IsA("Attachment") then
		return
	end
	for name, value in MoveSimulation.defaults() do
		MoveSimulation.host(root):SetAttribute(name, value)
	end
	local force = Instance.new("LinearVelocity")
	force.Name = MoveSimulation.Name
	force.Attachment0 = attachment
	force.RelativeTo = Enum.ActuatorRelativeTo.World
	force.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	force.PrimaryTangentAxis = Vector3.xAxis
	force.SecondaryTangentAxis = Vector3.zAxis
	force.MaxForce = FORCE_LIMIT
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

-- ===== Kena =====

local function falloff(hit: MoveTypes.Hit, distance: number): number
	local previous: { At: number, Scale: number }? = nil
	for _, point in hit.Falloff or {} do
		if distance <= point.At then
			if not previous then
				return point.Scale
			end
			local ratio = (distance - previous.At) / (point.At - previous.At)
			return previous.Scale + (point.Scale - previous.Scale) * ratio
		end
		previous = point
	end
	return if previous then previous.Scale else 1
end

-- Titik pusat Circle & Path.
local function centerOf(context: Context, hit: MoveTypes.Hit): Vector3
	return context.Root.Position + context.State.Direction * (hit.Ahead or 0)
end

-- Titik kena & pengali damage bila musuh berada di dalam bentuk serangan.
local function reachOf(track: Track, hit: MoveTypes.Hit, model: Model, from: Vector3): (Vector3?, number)
	local context = track.Context
	local origin = context.Root.Position
	local direction = context.State.Direction
	if hit.Shape == "Cone" then
		local point, distance = ModelReach.closest(model, origin)
		if not point or distance > hit.Range + RANGE_SLACK then
			return nil, 0
		end
		local axis = if hit.Pitched then context.State.Aim else direction
		local offset = if hit.Pitched then point - origin else Flat.vector(point - origin)
		local limit = math.cos(math.rad(hit.Degrees or 60))
		if offset.Magnitude > POINT_BLANK and offset.Unit:Dot(axis) < limit then
			return nil, 0
		end
		if hit.Pitched and ShotCast.covered(origin, point) then
			return nil, 0
		end
		return point, falloff(hit, distance)
	elseif hit.Shape == "Line" then
		local point, gap = ModelReach.closestToSegment(model, origin, origin + direction * hit.Range)
		return if point and gap <= (hit.Width or RANGE_SLACK) then point else nil, 1
	end
	local center = centerOf(context, hit)
	local start = if hit.Shape == "Path" then from else center
	local point, gap = ModelReach.closestToSegment(model, start, center)
	local range = if hit.RangeByTier then hit.RangeByTier[context.State.Tier] else hit.Range
	return if point and gap <= range then point else nil, 1
end

local function struckBefore(track: Track, model: Model): boolean
	for _, struck in track.Struck do
		if struck[model] then
			return true
		end
	end
	return false
end

-- Arah dorongan: searah serangan; Splash = keluar dari titik pusatnya.
local function pushDirection(context: Context, hit: MoveTypes.Hit, model: Model): Vector3
	local body = model.PrimaryPart
	if hit.Splash and body then
		local away = Flat.vector(body.Position - centerOf(context, hit))
		if away.Magnitude > MIN_AWAY then
			return away.Unit
		end
	end
	return context.State.Direction
end

local function fromBehind(model: Model, attacker: Vector3): boolean
	local body = model.PrimaryPart
	return body ~= nil and Flat.unit(body.Position - attacker):Dot(Flat.unit(body.CFrame.LookVector)) > 0.5
end

local function strike(track: Track, index: number, hit: MoveTypes.Hit, from: Vector3)
	local context = track.Context
	local struck = track.Struck[index]
	local found: { { Model: Model, Point: Vector3, Scale: number, Distance: number } } = {}
	local shot = hit.Shape == "Shot"
	if shot and next(struck) == nil then
		local origin = context.Root.Position + Vector3.yAxis * (context.Set.ShotHeight or 0)
		local model, point = ShotCast.find(origin, context.State.Aim, hit.Range, hit.Width or 0)
		if model and point then
			table.insert(found, { Model = model, Point = point, Scale = 1, Distance = 0 })
		end
	end
	for _, model in if shot then {} else CombatService:GetModels("Enemy") do
		if struck[model] or CombatService:IsKind(model, "Ship") then
			continue
		end
		if hit.Splash and struckBefore(track, model) then
			continue
		end
		local point, scale = reachOf(track, hit, model, from)
		if point then
			local distance = (point - context.Root.Position).Magnitude
			table.insert(found, { Model = model, Point = point, Scale = scale, Distance = distance })
		end
	end
	table.sort(found, function(a, b)
		return a.Distance < b.Distance
	end)
	local single = hit.SingleBelowTier ~= nil and context.State.Tier < hit.SingleBelowTier
	local limit = if single then 1 else hit.MaxTargets
	local used = 0
	for _ in struck do
		used += 1
	end
	for _, entry in found do
		if limit and used >= limit then
			break
		end
		if single then
			MoveSimulation.halt(context.Root)
		end
		used += 1
		struck[entry.Model] = true
		context.Count += 1
		local damage = context.Damage * (hit.Damage or 1) * entry.Scale
		if hit.BehindBonus and fromBehind(entry.Model, context.Root.Position) then
			damage *= hit.BehindBonus
		end
		local _, killed = CombatService:Damage(entry.Model, damage, {
			Position = entry.Point,
			Attacker = context.Player,
			Styled = context.Set.Effects ~= nil and context.Set.Effects.Feel ~= nil,
		})
		if not killed then
			CombatService:Push(entry.Model, {
				Direction = pushDirection(context, hit, entry.Model),
				Distance = hit.Push,
				ByLevel = hit.PushByLevel,
				Time = hit.PushTime,
				Lift = hit.Lift,
				Stagger = hit.Stagger,
			})
		end
		local behavior = behaviors[context.State.Set]
		if behavior and behavior.OnHit then
			Safe.call("Move", behavior.OnHit, context, entry.Model, hit, entry.Point, killed == true)
		end
		Net.event("CombatEvent"):FireAllClients({
			Type = "MoveHit",
			Attacker = context.Player,
			Set = context.State.Set,
			MoveId = context.State.Id,
			HitIndex = index,
			Order = context.Count,
			Target = entry.Model,
			Position = entry.Point,
			Killed = killed == true,
		})
	end
end

-- ===== Loop =====

local function start(player: Player, root: BasePart, state: MoveSimulation.State): Track?
	local set = (Config.Moves :: any)[state.Set] :: MoveTypes.MoveSet
	local tool = EquippedTool.info(player)
	if not tool or tool.Moves ~= state.Set then
		return nil
	end
	local weapon = tool.Melee or tool.Ranged
	local skill = set.Skill
	local base = if state.IsSkill and skill then skill.Damage[tool.Tier] else (if weapon then weapon.Damage else 0)
	if tool.Ranged and not (state.IsSkill and skill and skill.FreeAmmo) then
		InventoryService:Remove(player, tool.Ranged.Ammo, tool.Ranged.AmmoPerShot)
	end
	local struck = {}
	for index in state.Move.Hits do
		struck[index] = {}
	end
	return {
		Serial = state.Serial,
		Context = {
			Player = player,
			Root = root,
			State = state,
			Set = set,
			Tool = tool,
			Damage = CrewTraining.apply(base),
			Count = 0,
			Data = {},
		},
		Last = root.Position,
		LastTime = -1,
		Struck = struck,
	}
end

local function close(player: Player)
	local track = tracks[player]
	if track then
		tracks[player] = nil
		local behavior = behaviors[track.Context.State.Set]
		if behavior and behavior.OnEnd then
			Safe.call("Move", behavior.OnEnd, track.Context)
		end
	end
end

local function update(player: Player)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local state = if root and root:IsA("BasePart") then MoveSimulation.read(root) else nil
	local track = tracks[player]
	if track and (not state or track.Serial ~= state.Serial) then
		close(player)
		track = nil :: any
	end
	if not state or not root or not root:IsA("BasePart") then
		return
	end
	local behavior = behaviors[state.Set]
	if not track then
		local created = start(player, root, state)
		if not created then
			return
		end
		track = created
		tracks[player] = created
		if behavior and behavior.OnStart then
			Safe.call("Move", behavior.OnStart, created.Context)
		end
	end
	track.Context.State = state
	local from = track.Last
	if not state.Holding then
		for index, hit in state.Move.Hits do
			if state.Time >= hit.From and track.LastTime <= hit.To then
				strike(track, index, hit, from)
			end
		end
	end
	track.Last = root.Position
	track.LastTime = state.Time
	if behavior and behavior.OnStep then
		Safe.call("Move", behavior.OnStep, track.Context)
	end
end

function MoveHitService:Init()
	for _, module in script.Parent.Parent.Moves:GetChildren() do
		if module:IsA("ModuleScript") then
			behaviors[module.Name] = require(module) :: any
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		tracks[player] = nil
	end)
end

function MoveHitService:Start()
	MoveSimulation.initialize()
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerAdded:Connect(onPlayer)
	RunService.PostSimulation:Connect(function()
		for _, player in Players:GetPlayers() do
			Safe.call("Move", update, player)
		end
	end)
end

return MoveHitService
