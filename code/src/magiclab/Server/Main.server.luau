--!strict
-- Server item pamer Arcane Staff: memberi tongkat, memvalidasi jurus, menyiarkannya ke semua klien, dan memberi damage ke boneka.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local Arena = require(script.Parent.Arena)
local Staff = require(script.Parent.Staff)

local function remote(name: string): RemoteEvent
	local event = Instance.new("RemoteEvent")
	event.Name = name
	event.Parent = ReplicatedStorage.MagicLab
	return event
end
local cast = remote("Cast") -- klien -> server: (nomor jurus, titik bidik)
local play = remote("Play") -- server -> semua: (pemain, nama jurus, titik asal di tanah, titik sasaran di tanah)
local hit = remote("Hit") -- server -> semua: (posisi, damage)

local limiter = RateLimiter.new(MagicConfig.RemoteBurst, MagicConfig.RemoteRefill)
local readyAt: { [Player]: { [string]: number } } = {}
local busyUntil: { [Player]: number } = {}

local function holdsStaff(character: Model): boolean
	local tool = character:FindFirstChildOfClass("Tool")
	return tool ~= nil and CollectionService:HasTag(tool, MagicConfig.ToolTag)
end

-- Semua di arena datar, jadi "tanah" = tinggi permukaan arena.
local function ground(position: Vector3): Vector3
	return Vector3.new(position.X, MagicConfig.ArenaCenter.Y, position.Z)
end

local function strike(move: any, center: Vector3)
	for _, dummy in CollectionService:GetTagged(MagicConfig.DummyTag) do
		local root = dummy:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoid = dummy:FindFirstChildOfClass("Humanoid")
		if root and humanoid and humanoid.Health > 0 then
			local offset = ground(root.Position) - center
			if offset.Magnitude <= move.Radius then
				local away = if offset.Magnitude > 0.1 then offset.Unit else Vector3.zAxis
				root.AssemblyLinearVelocity = (away + Vector3.yAxis) * MagicConfig.DummyKnockback
				humanoid:TakeDamage(move.Damage)
				hit:FireAllClients(root.Position, move.Damage)
			end
		end
	end
end

cast.OnServerEvent:Connect(function(player: Player, index: unknown, aim: unknown)
	if not limiter:check(player) then
		return
	end
	if not Guard.isIntegerInRange(index, 1, #MagicConfig.Order) or not Guard.isFiniteVector3(aim) then
		return
	end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not root or not humanoid or humanoid.Health <= 0 or not holdsStaff(character) then
		return
	end
	local name = MagicConfig.Order[index :: number]
	local move = (MagicConfig.Moves :: any)[name]
	local now = os.clock()
	local ready = readyAt[player] or {}
	if now < (ready[name] or 0) or now < (busyUntil[player] or 0) then
		return
	end
	ready[name] = now + move.Cooldown
	readyAt[player] = ready
	busyUntil[player] = now + move.Beat.End

	-- Sasaran dihitung server: arah dari klien, jaraknya dijepit ke Range.
	local origin = ground(root.Position)
	local offset = ground(aim :: Vector3) - origin
	local direction = if offset.Magnitude > 0.5
		then offset.Unit
		else ground(root.CFrame.LookVector * 10 + origin) - origin
	direction = if direction.Magnitude > 0 then direction.Unit else -Vector3.zAxis
	local distance = if move.Fixed then move.Range else math.clamp(offset.Magnitude, move.MinRange or 0, move.Range)
	local target = origin + direction * distance
	play:FireAllClients(player, name, origin, target, direction)
	task.delay(move.Beat[move.HitAt], strike, move, target)
end)

local function onCharacter(player: Player, character: Model)
	local root = character:WaitForChild("HumanoidRootPart") :: BasePart
	task.wait()
	character:PivotTo(Arena.spawnPoint())
	root.AssemblyLinearVelocity = Vector3.zero
	local tool = Staff.create()
	tool.Parent = player:WaitForChild("Backpack")
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	humanoid:EquipTool(tool)
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	if player.Character then
		onCharacter(player, player.Character)
	end
end

Arena.build()
Players.PlayerAdded:Connect(onPlayer)
Players.PlayerRemoving:Connect(function(player)
	readyAt[player], busyUntil[player] = nil, nil
end)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end
