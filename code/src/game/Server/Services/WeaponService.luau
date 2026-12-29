--!strict
-- WeaponService: pukulan jarak dekat tanpa `Moves` (sekarang tidak ada) dan senjata api genggam (Flintlock). Dipanggil CombatActionService.
-- Server menentukan segalanya: tool yang dipegang, cooldown, amunisi (Backpack), asal tembakan (tangan karakter),
-- dan sasaran. Klien hanya memberi arah bidik + musuh yang dibidik (menutup latensi, divalidasi di sini).
-- Tool yang punya `Moves` (Config.Moves) tidak lewat sini: serangannya dijalankan MoveSimulation + MoveHitService.
-- Siaran: Remote "CombatEvent" { Type = "Shot", Shooter, Origin, Position }. Damage lewat CombatService.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local ModelReach = require(ReplicatedStorage.GameShared.ModelReach)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local CrewTraining = require(script.Parent.Parent.Fort.CrewTraining)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CombatService = require(script.Parent.CombatService)
local HotbarService = require(script.Parent.HotbarService)
local InventoryService = require(script.Parent.InventoryService)

local MeleeConfig = Config.Combat.Melee
local RangedConfig = Config.Combat.Ranged
local SHIP_TAG = "Ship"
local FRIEND_TAGS = { "CrewAi", "FortGuard" } -- NPC kita: tidak menahan peluru pemain
local MIN_AIM_DISTANCE = 1 -- bidikan lebih dekat dari ini dianggap tidak valid

type Request = { Target: Vector3, Enemy: Model? }

local WeaponService = {}

local lastUse: { [Player]: number } = {}

-- Pemain yang boleh menyerang: hidup, tidak duduk (kemudi/meriam), tangan tidak membawa Treasure, tidak sedang dash.
local function readyRoot(player: Player): BasePart?
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or humanoid.SeatPart ~= nil or player:GetAttribute("Carrying") ~= nil then
		return nil
	end
	return if MoveSimulation.busy(root) then nil else root
end

-- Cooldown per pemain; true bila boleh dan langsung dicatat.
local function consumeCooldown(player: Player, cooldown: number, slack: number): boolean
	local now = os.clock()
	local previous = lastUse[player]
	if previous and now - previous < cooldown * slack then
		return false
	end
	lastUse[player] = now
	return true
end

local flat = Flat.vector

local function isEnemy(model: Model?): boolean
	return model ~= nil and CombatService:IsTarget(model, "Enemy")
end

local function ownsShipTag(instance: Instance): boolean
	local current: Instance? = instance
	while current do
		if CollectionService:HasTag(current, SHIP_TAG) then
			return true
		end
		current = current.Parent
	end
	return false
end

-- Sinar tembak dari `origin`. Melewati karakter, kru AI, guard, benda tak terlihat, dan lantai dek kapal (bukan musuh).
local function castShot(origin: Vector3, direction: Vector3, range: number): RaycastResult?
	local ignore: { Instance } = {}
	for _, other in Players:GetPlayers() do
		if other.Character then
			table.insert(ignore, other.Character)
		end
	end
	for _, tag in FRIEND_TAGS do
		for _, friend in CollectionService:GetTagged(tag) do
			table.insert(ignore, friend)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.IgnoreWater = true
	params.RespectCanCollide = false
	for _ = 1, RangedConfig.MaxCastPasses do
		params.FilterDescendantsInstances = ignore
		local result = Workspace:Raycast(origin, direction * range, params)
		if not result then
			return nil
		end
		local instance = result.Instance
		if isEnemy(CombatService:FindModel(instance)) then
			return result
		end
		local invisible = instance:IsA("BasePart") and instance.Transparency >= RangedConfig.InvisibleTransparency
		local ownDeck = result.Normal.Y >= RangedConfig.DeckNormalY and ownsShipTag(instance)
		if not invisible and not ownDeck then
			return result
		end
		table.insert(ignore, instance)
	end
	return nil
end

-- ===== API Publik (server) =====

-- Pukul musuh terdekat di depan pemain (paling banyak Config.Combat.Melee.MaxTargets); kapal musuh kebal kecuali Config.Combat.Melee.HitsShips.
-- Selalu (true) bila tool & keadaan valid, meski tidak ada yang kena.
function WeaponService:Swing(player: Player): (boolean, string?)
	local tool = HotbarService:GetEquipped(player)
	local melee = if tool then tool.Melee else nil
	local root = readyRoot(player)
	if not tool or tool.Moves or not melee or not root then
		return false, "Invalid"
	end
	if not consumeCooldown(player, tool.UseCooldown, MeleeConfig.CooldownSlack) then
		return false, "Cooldown"
	end

	local origin = root.Position
	local facing = flat(root.CFrame.LookVector)
	if facing.Magnitude < 1e-3 then
		return true, nil
	end
	facing = facing.Unit
	local minDot = math.cos(math.rad(MeleeConfig.ConeDegrees))
	local reach = melee.Range + MeleeConfig.RangeSlack

	local found: { { Model: Model, Point: Vector3, Distance: number } } = {}
	for _, model in CombatService:GetModels("Enemy") do
		if not MeleeConfig.HitsShips and CombatService:IsKind(model, "Ship") then
			continue
		end
		local point, distance = ModelReach.closest(model, origin)
		if point and distance <= reach then
			local offset = flat(point - origin)
			if offset.Magnitude <= MeleeConfig.PointBlank or offset.Unit:Dot(facing) >= minDot then
				table.insert(found, { Model = model, Point = point, Distance = distance })
			end
		end
	end
	table.sort(found, function(a, b)
		return a.Distance < b.Distance
	end)
	for index = 1, math.min(#found, MeleeConfig.MaxTargets) do
		local entry = found[index]
		local info = { Position = entry.Point, Attacker = player }
		CombatService:Damage(entry.Model, CrewTraining.apply(melee.Damage), info)
	end
	return true, nil
end

function WeaponService:Fire(player: Player, request: Request): (boolean, string?)
	local tool = HotbarService:GetEquipped(player)
	local ranged = if tool then tool.Ranged else nil
	local root = readyRoot(player)
	if not tool or tool.Moves or not ranged or not root then
		return false, "Invalid"
	end
	local character = player.Character :: Model
	local hand: any = character:FindFirstChild("RightHand") or character:FindFirstChild("Head") or root
	local origin: Vector3 = hand.Position
	local aim = request.Target - origin
	if aim.Magnitude < MIN_AIM_DISTANCE then
		return false, "Invalid"
	end
	local direction = aim.Unit

	if not consumeCooldown(player, tool.UseCooldown, RangedConfig.CooldownSlack) then
		return false, "Cooldown"
	end
	-- Amunisi dikurangi paling akhir setelah semua syarat lain lolos.
	if InventoryService:GetAmount(player, ranged.Ammo) < ranged.AmmoPerShot then
		lastUse[player] = nil
		return false, "NoAmmo"
	end
	InventoryService:Remove(player, ranged.Ammo, ranged.AmmoPerShot)

	local result = castShot(origin, direction, ranged.Range)
	local endPoint = origin + direction * ranged.Range
	local victim: Model? = nil
	local hitPoint: Vector3? = nil

	if result then
		endPoint = result.Position
		local model = CombatService:FindModel(result.Instance)
		if model and isEnemy(model) then
			victim, hitPoint = model, result.Position
		end
	end

	-- Bidikan klien: musuh yang nyaris kena (selisih latensi) dihitung kena bila tidak terhalang.
	local claimed = request.Enemy
	if not victim and claimed and isEnemy(claimed) then
		local closest, gap = ModelReach.closestToSegment(claimed, origin, origin + direction * ranged.Range)
		if closest and gap <= RangedConfig.AimTolerance then
			local along = (closest - origin):Dot(direction)
			local blocked = result ~= nil and result.Distance < along - RangedConfig.AimTolerance
			if not blocked then
				victim, hitPoint = claimed, closest
				endPoint = closest
			end
		end
	end

	if victim and hitPoint then
		CombatService:Damage(victim, CrewTraining.apply(ranged.Damage), { Position = hitPoint, Attacker = player })
	end
	Net.event("CombatEvent"):FireAllClients({
		Type = "Shot",
		Shooter = player,
		Origin = origin,
		Position = endPoint,
	})
	return true, nil
end

function WeaponService:Init()
	Players.PlayerRemoving:Connect(function(player)
		lastUse[player] = nil
	end)
end

return WeaponService
