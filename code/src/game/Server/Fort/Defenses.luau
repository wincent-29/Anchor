--!strict
-- Perilaku bangunan Titik Bangun menurut Kind-nya di FortBuildsConfig.
--   Aksi berkala: ACTIONS[Kind](site, stats) -> true bila beraksi (lalu menunggu stats.Reload).
--   Efek tetap (Slow, Armor, Repair, Storage) dijumlahkan di Defenses.total dan dipakai FortBuildService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local CannonballService = require(script.Parent.Parent.Services.CannonballService)
local CombatService = require(script.Parent.Parent.Services.CombatService)
local FortMath = require(script.Parent.FortMath)
local SiteTypes = require(script.Parent.SiteTypes)

local BuildsConfig = Config.FortBuilds
local BallSpeed = Config.Combat.Cannonball.Speed

type Site = SiteTypes.Site
type Stats = { [string]: number }

local Defenses = {}

local random = Random.new()

function Defenses.stats(site: Site): Stats
	return BuildsConfig.Builds[site.Build :: string].Levels[site.Level]
end

-- Sudah jadi dan tidak rusak.
function Defenses.isWorking(site: Site): boolean
	return site.Build ~= nil and site.Level > 0 and site.Health > 0
end

local function nearestEnemy(from: Vector3, min: number, max: number, kind: CombatService.Kind?): Model?
	local best: Model? = nil
	local bestDistance = max
	for _, model in CombatService:GetModels("Enemy") do
		if not kind or CombatService:IsKind(model, kind) then
			local distance = Flat.distance(model:GetPivot().Position, from)
			if distance >= min and distance <= bestDistance then
				best, bestDistance = model, distance
			end
		end
	end
	return best
end

-- Tembok & daratan menghalangi tembakan penjaga; beting tidak.
local function canSee(from: Vector3, to: Vector3): boolean
	local world = Workspace:FindFirstChild("World")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { world and world:FindFirstChild("Landmasses") :: any }
	params.RespectCanCollide = true
	return Workspace:Raycast(from, to - from, params) == nil
end

local ACTIONS: { [string]: (site: Site, stats: Stats) -> boolean } = {
	Cannon = function(site, stats)
		local target = nearestEnemy(site.Base.Position, BuildsConfig.CannonMinRange, stats.Range, "Ship")
		local cannon = site.Model and site.Model:FindFirstChild("Cannon")
		if not target or not cannon or not cannon:IsA("Model") then
			return false
		end
		local hull = target.PrimaryPart :: BasePart
		local pivot = cannon:GetPivot()
		cannon:PivotTo(CFrame.lookAlong(pivot.Position, Flat.vector(hull.Position - pivot.Position)))
		local barrel = cannon:FindFirstChild("Barrel")
		local muzzle = barrel and barrel:FindFirstChild("Muzzle")
		if not muzzle or not muzzle:IsA("Attachment") then
			return false
		end
		local origin = muzzle.WorldPosition
		local flightTime = Flat.distance(hull.Position, origin) / BallSpeed
		local angle = random:NextNumber(0, 2 * math.pi)
		local scatter = stats.Spread * math.sqrt(random:NextNumber())
		local aim = hull.Position
			+ Flat.vector(hull.AssemblyLinearVelocity) * flightTime
			+ Vector3.new(math.cos(angle), 0, math.sin(angle)) * scatter
		CannonballService:Fire({
			Origin = origin,
			Velocity = Ballistics.solve(origin, aim),
			Damage = stats.Damage,
			Team = "Crew",
			ByCrewAi = true,
		})
		return true
	end,

	Shooters = function(site, stats)
		local fired = false
		for index = 1, stats.Guards do
			local muzzle = (site.Model :: Model):FindFirstChild(`Muzzle{index}`, true)
			if not muzzle or not muzzle:IsA("Attachment") then
				continue
			end
			local target = nearestEnemy(site.Base.Position, 0, stats.Range)
			if not target then
				break
			end
			local origin, goal = muzzle.WorldPosition, target:GetPivot().Position
			if canSee(origin, goal) then
				fired = true
				Net.event("CombatEvent"):FireAllClients({ Type = "Shot", Origin = origin, Position = goal })
				CombatService:Damage(target, stats.Damage, { Position = goal, ByCrewAi = true })
			end
		end
		return fired
	end,

	Spikes = function(site, stats)
		local hit = false
		for _, model in CombatService:GetModels("Enemy") do
			local position = model:GetPivot().Position
			if CombatService:IsKind(model, "Land") and Flat.distance(position, site.Base.Position) <= stats.Range then
				CombatService:Damage(model, stats.Damage, { Position = position, ByCrewAi = true })
				hit = true
			end
		end
		return hit
	end,
}

function Defenses.act(site: Site, now: number)
	local action = ACTIONS[BuildsConfig.Builds[site.Build :: string].Kind]
	if not action or now < site.ReadyAt then
		return
	end
	local stats = Defenses.stats(site)
	if action(site, stats) then
		site.ReadyAt = now + stats.Reload
	end
end

-- Jumlah nilai `key` dari semua bangunan ber-Kind itu yang berfungsi.
function Defenses.total(sites: { Site }, kind: string, key: string): number
	local sum = 0
	for _, site in sites do
		if Defenses.isWorking(site) and BuildsConfig.Builds[site.Build :: string].Kind == kind then
			sum += Defenses.stats(site)[key]
		end
	end
	return sum
end

-- Pengali kecepatan kapal musuh di `position`; jaring yang bertumpuk memakai yang paling kuat.
function Defenses.slowAt(sites: { Site }, position: Vector3): number
	local factor = 1
	for _, site in sites do
		if Defenses.isWorking(site) and BuildsConfig.Builds[site.Build :: string].Kind == "Slow" then
			local stats = Defenses.stats(site)
			if Flat.distance(position, site.Base.Position) <= stats.Range then
				factor = math.min(factor, FortMath.slowFactor(stats))
			end
		end
	end
	return factor
end

return Defenses
