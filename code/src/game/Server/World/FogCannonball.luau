--!strict
-- Peluru meriam kabut spesial faksi The Fog (Skeleton & Drowned).
-- Saat mendarat/meledak: memunculkan awan kabut bercahaya di klien (CombatEvent "FogCannonBurst")
-- dan men-spawn segerombolan pasukan Skeleton / Drowned di daratan (pulau atau Fortress).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local CannonballService = require(script.Parent.Parent.Services.CannonballService)
local EnemyService = require(script.Parent.Parent.Services.EnemyService)
local WorldService = require(script.Parent.Parent.Services.WorldService)

local FogConfig = Config.Balancing.EnemyShips.FogCannonball

export type Faction = "Skeleton" | "Drowned"
export type Options = {
	Origin: Vector3,
	Velocity: Vector3,
	Damage: number,
	Faction: Faction,
	Island: Model?,
	Count: number?,
	EnemyIds: { string }?,
	OnImpact: ((position: Vector3, surface: string) -> ())?,
}

local DEFAULT_ENEMIES: { [Faction]: { string } } = {
	Skeleton = { "Skeleton", "Skeleton", "ArmoredSkeleton", "SkeletonGunner" },
	Drowned = { "Drowned", "Drowned", "BarnacledDrowned", "DrownedHarpooner" },
}

local random = Random.new()

local FogCannonball = {}

function FogCannonball.factionOf(shipId: string?): Faction?
	if type(shipId) ~= "string" then
		return nil
	end
	if string.sub(shipId, 1, 8) == "Skeleton" then
		return "Skeleton"
	elseif string.sub(shipId, 1, 7) == "Drowned" then
		return "Drowned"
	end
	return nil
end

local function findLandAt(position: Vector3): Model?
	local lands: { Model } = WorldService:GetIslands()
	table.insert(lands, WorldService:GetFortress())
	local best: Model? = nil
	local bestDist = math.huge
	for _, land in lands do
		local ground = land.PrimaryPart
		if ground and ground:IsA("BasePart") then
			local offset = ground.CFrame:PointToObjectSpace(position)
			local half = ground.Size / 2
			local margin = 35
			if math.abs(offset.X) <= half.X + margin and math.abs(offset.Z) <= half.Z + margin then
				local dist = Vector2.new(offset.X, offset.Z).Magnitude
				if dist < bestDist then
					best, bestDist = land, dist
				end
			end
		end
	end
	return best
end

local function spawnArmy(position: Vector3, island: Model, count: number, pool: { string })
	local radius = FogConfig.Radius * 0.65
	for index = 1, count do
		local angle = (index / math.max(count, 1)) * 2 * math.pi + random:NextNumber(-0.4, 0.4)
		local dist = random:NextNumber(2.5, math.max(3, radius))
		local offset = Vector3.new(math.cos(angle) * dist, 0, math.sin(angle) * dist)
		local enemyId = pool[random:NextInteger(1, #pool)]
		EnemyService:Spawn(enemyId, CFrame.new(position + offset), island, {
			OneTime = true,
			Hunt = true,
			NoReward = true,
		})
	end
end

function FogCannonball.fire(options: Options)
	local faction = options.Faction
	local cannonId = if faction == "Drowned" then "FogDrowned" else "FogSkeleton"
	local pool = options.EnemyIds or DEFAULT_ENEMIES[faction]
	local count = options.Count or random:NextInteger(FogConfig.Count.Min, FogConfig.Count.Max)

	CannonballService:Fire({
		Origin = options.Origin,
		Velocity = options.Velocity,
		Damage = options.Damage,
		Team = "Enemy",
		CannonId = cannonId,
		OnImpact = function(position, surface)
			Net.event("CombatEvent"):FireAllClients({
				Type = "FogCannonBurst",
				Position = position,
				Faction = faction,
				Radius = FogConfig.Radius,
				Duration = FogConfig.Duration,
			})
			local island = options.Island or findLandAt(position)
			if island and island.Parent and surface ~= "Water" then
				spawnArmy(position, island, count, pool)
			end
			if options.OnImpact then
				options.OnImpact(position, surface)
			end
		end,
	})
end

return FogCannonball
