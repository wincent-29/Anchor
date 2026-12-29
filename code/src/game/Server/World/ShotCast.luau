--!strict
-- Jalur satu peluru pemain (server): tertahan dinding, bangunan, & lambung; menembus karakter, NPC kita, benda tak
-- terlihat, dan lantai dek. Angka: Config.Combat.Ranged.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ModelReach = require(ReplicatedStorage.GameShared.ModelReach)
local CombatService = require(script.Parent.Parent.Services.CombatService)

local RangedConfig = Config.Combat.Ranged
local SHIP_TAG = "Ship"
local FRIEND_TAGS = { "CrewAi", "FortGuard" } -- NPC kita: tidak menahan peluru pemain

local ShotCast = {}

local function enemyOf(instance: Instance): Model?
	local model = CombatService:FindModel(instance)
	return if model and CombatService:IsTarget(model, "Enemy") then model else nil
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
function ShotCast.cast(origin: Vector3, direction: Vector3, range: number): RaycastResult?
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
		if enemyOf(instance) then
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

-- Garis dari `from` ke `point` tertahan dinding atau tanah pulau.
function ShotCast.covered(from: Vector3, point: Vector3): boolean
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	if not landmasses then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { landmasses }
	params.RespectCanCollide = true
	return Workspace:Raycast(from, point - from, params) ~= nil
end

-- Musuh yang kena & titiknya. Yang tertembus langsung didahulukan; kalau tidak ada, yang paling dekat dengan garis
-- peluru (paling jauh `tolerance` studs) selama tidak terhalang.
function ShotCast.find(origin: Vector3, direction: Vector3, range: number, tolerance: number): (Model?, Vector3?)
	local result = ShotCast.cast(origin, direction, range)
	local direct = if result then enemyOf(result.Instance) else nil
	if result and direct then
		return direct, result.Position
	end
	local limit = if result then result.Distance else range
	local best: Model? = nil
	local bestPoint: Vector3? = nil
	local bestGap = tolerance
	for _, model in CombatService:GetModels("Enemy") do
		if CombatService:IsKind(model, "Ship") then
			continue -- kapal cukup besar untuk ditembak langsung
		end
		local point, gap = ModelReach.closestToSegment(model, origin, origin + direction * limit)
		if point and gap <= bestGap and (point - origin):Dot(direction) > 0 then
			best, bestPoint, bestGap = model, point, gap
		end
	end
	return best, bestPoint
end

return ShotCast
