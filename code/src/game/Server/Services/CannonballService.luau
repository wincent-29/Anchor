--!strict
-- CannonballService (server): simulasi peluru meriam (pemain & kapal musuh). Tidak ada Part di server; klien menggambar
-- dari Remote "CombatEvent":
--   { Type = "Cannonball", Id, Origin, Velocity, Team, CannonId? }   saat ditembak
--   { Type = "CannonballHit", Id, Position, Surface }     saat berhenti ("Water" | "Ground" | "Ship" | "Enemy")
-- Peluru hanya mengenai sasaran tim lawan (CombatService) dan daratan (Workspace.World.Landmasses, Part "Shoal" diabaikan).

local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local CombatService = require(script.Parent.CombatService)

local BallConfig = Config.Combat.Cannonball
local SeaLevel = Config.World.SeaLevel
local MAX_SKIPS = 4 -- berapa kali menembus beting dalam satu langkah
local SKIP_STEP = 0.05

export type Shot = {
	Origin: Vector3,
	Velocity: Vector3,
	Damage: number,
	LandDamage: number?, -- pengganti Damage bila mengenai musuh darat
	Team: CombatService.Team,
	Shooter: Player?,
	ByCrewAi: boolean?, -- ditembakkan kru AI (musuh yang tenggelam tetap memberi Gold)
	CannonId: string?, -- id meriam pemain untuk VFX klien (nil = bawaan)
	OnImpact: ((position: Vector3, surface: string) -> ())?, -- dipanggil sekali saat peluru berhenti (quest)
}

type Ball = {
	Id: number,
	Shot: Shot,
	Elapsed: number,
	Last: Vector3,
}

local CannonballService = {}

local balls: { [number]: Ball } = {}
local nextId = 0

local function broadcast(payload: { [string]: any })
	Net.event("CombatEvent"):FireAllClients(payload)
end

local function finish(ball: Ball, position: Vector3, surface: string)
	balls[ball.Id] = nil
	broadcast({ Type = "CannonballHit", Id = ball.Id, Position = position, Surface = surface })
	local onImpact = ball.Shot.OnImpact
	if onImpact then
		Safe.call("CannonballImpact", onImpact, position, surface)
	end
end

local function paramsFor(team: CombatService.Team): RaycastParams
	local opposing: CombatService.Team = if team == "Crew" then "Enemy" else "Crew"
	local include: { Instance } = CombatService:GetModels(opposing)
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	if landmasses then
		table.insert(include, landmasses)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = include
	return params
end

-- Sapuan bola satu langkah (mengenai sedikit lebih mudah dari sinar); beting (Shoal) & lereng di bawah air (Foot) ditembus.
local function castSegment(from: Vector3, to: Vector3, params: RaycastParams): RaycastResult?
	local start = from
	for _ = 1, MAX_SKIPS + 1 do
		local direction = to - start
		if direction.Magnitude < 1e-3 then
			return nil
		end
		local result = Workspace:Spherecast(start, BallConfig.Radius, direction, params)
		if not result then
			return nil
		end
		local name = result.Instance.Name
		local sunken = (name == "Foot" or name == "FootRock") and result.Position.Y <= SeaLevel
		if name ~= "Shoal" and not sunken then
			return result
		end
		start = result.Position + direction.Unit * SKIP_STEP
	end
	return nil
end

local function stepBall(ball: Ball, cache: { [string]: RaycastParams }, dt: number)
	local shot = ball.Shot
	ball.Elapsed += dt
	local newPosition = Ballistics.positionAt(shot.Origin, shot.Velocity, ball.Elapsed)
	local params = cache[shot.Team]
	if not params then
		params = paramsFor(shot.Team)
		cache[shot.Team] = params
	end

	local result = castSegment(ball.Last, newPosition, params)
	if result then
		local model = CombatService:FindModel(result.Instance)
		local surface = "Ground"
		-- Peluru kru yang jatuh di Fortress sendiri tidak merusaknya.
		if model and CombatService:IsTarget(model, if shot.Team == "Crew" then "Enemy" else "Crew") then
			local damage = if shot.LandDamage and CombatService:IsKind(model, "Land")
				then shot.LandDamage
				else shot.Damage
			CombatService:Damage(
				model,
				damage,
				{ Position = result.Position, Attacker = shot.Shooter, ByCrewAi = shot.ByCrewAi }
			)
			surface = if shot.Team == "Crew" then "Enemy" else "Ship"
		end
		finish(ball, result.Position, surface)
	elseif newPosition.Y <= SeaLevel then
		local drop = ball.Last.Y - newPosition.Y
		local fraction = if drop > 1e-4 then math.clamp((ball.Last.Y - SeaLevel) / drop, 0, 1) else 1
		local point = ball.Last:Lerp(newPosition, fraction)
		finish(ball, Vector3.new(point.X, SeaLevel, point.Z), "Water")
	elseif ball.Elapsed >= BallConfig.MaxFlightTime then
		finish(ball, newPosition, "Water")
	else
		ball.Last = newPosition
	end
end

local function step(dt: number)
	if next(balls) == nil then
		return
	end
	local cache: { [string]: RaycastParams } = {}
	for _, ball in balls do
		if not Safe.call("Cannonball", stepBall, ball, cache, dt) then
			balls[ball.Id] = nil -- peluru yang error jangan melukai berulang tiap frame
		end
	end
end

function CannonballService:Start()
	RunService.Heartbeat:Connect(step)
end

function CannonballService:Fire(shot: Shot)
	nextId += 1
	balls[nextId] = { Id = nextId, Shot = shot, Elapsed = 0, Last = shot.Origin }
	broadcast({
		Type = "Cannonball",
		Id = nextId,
		Origin = shot.Origin,
		Velocity = shot.Velocity,
		Team = shot.Team,
		CannonId = shot.CannonId,
	})
end

return CannonballService
