--!strict
-- Peluru musuh darat (anak panah, harpun, peluru pistol): terbang sungguhan di server, jadi bisa dihindari.
-- Mengenai siapa pun yang terdaftar di Targets (pemain, kru AI, guard); teman sesama musuh ditembus. Berhenti di dinding.
--   Projectiles.fire(shooter, shot, origin, velocities)
-- Siaran: Remote "CombatEvent" { Type = "EnemyShot", Shooter, Visual, Origin, Gravity, Shots = { { Id, Velocity } } } dan
--   { Type = "EnemyShotEnd", Id, Position, Normal?, Body = true bila mengenai badan }. Gambar: Client/Enemies/EnemyShots.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local ShotTypes = require(ReplicatedStorage.Shared.Config.EnemyShotsConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Sight = require(script.Parent.Parent.World.Sight)
local Targets = require(script.Parent.Targets)

local ShotsConfig = Config.EnemyShots

type Projectile = {
	Id: number,
	Shooter: Model,
	Shot: ShotTypes.Shot,
	Origin: Vector3,
	Velocity: Vector3,
	Elapsed: number,
	Last: Vector3,
}

local Projectiles = {}

local flying: { Projectile } = {}
local nextId = 0
local connection: RBXScriptConnection? = nil

local function broadcast(payload: { [string]: any })
	Net.event("CombatEvent"):FireAllClients(payload)
end

-- Bagian jalur from..to (0..1) saat peluru paling dekat dengan badan itu, atau nil bila meleset.
local function touches(from: Vector3, to: Vector3, center: Vector3, radius: number): number?
	local path = to - from
	local flat = Vector3.new(path.X, 0, path.Z)
	local offset = Vector3.new(center.X - from.X, 0, center.Z - from.Z)
	local length = flat:Dot(flat)
	local along = if length > 1e-6 then math.clamp(offset:Dot(flat) / length, 0, 1) else 0
	if (offset - flat * along).Magnitude > ShotsConfig.BodyRadius + radius then
		return nil
	end
	local height = from.Y + path.Y * along - center.Y
	return if math.abs(height) <= ShotsConfig.BodyHalfHeight + radius then along else nil
end

local function finish(index: number, position: Vector3, normal: Vector3?, body: boolean)
	local projectile = flying[index]
	table.remove(flying, index)
	broadcast({ Type = "EnemyShotEnd", Id = projectile.Id, Position = position, Normal = normal, Body = body })
end

local function step(dt: number)
	local candidates = Targets.list()
	for index = #flying, 1, -1 do
		local projectile = flying[index]
		local shot = projectile.Shot
		projectile.Elapsed += dt
		local t = projectile.Elapsed
		local from = projectile.Last
		local to = projectile.Origin + projectile.Velocity * t - Vector3.new(0, shot.Gravity * t * t / 2, 0)
		projectile.Last = to

		local wall = Sight.cast(from, to)
		local reach = if wall then wall.Distance / math.max((to - from).Magnitude, 1e-3) else 1
		local struck: Targets.Candidate? = nil
		local struckAt = reach
		for _, candidate in candidates do
			local along = if candidate.Bait then nil else touches(from, to, candidate.Root.Position, shot.Radius)
			if along and along <= struckAt then
				struck, struckAt = candidate, along
			end
		end
		if struck then
			struck.Damage(shot.Damage, projectile.Shooter)
			finish(index, from:Lerp(to, struckAt), nil, true)
		elseif wall then
			finish(index, wall.Position, wall.Normal, false)
		elseif t >= ShotsConfig.MaxFlight then
			finish(index, to, nil, false)
		end
	end
	if #flying == 0 and connection then
		connection:Disconnect()
		connection = nil
	end
end

function Projectiles.fire(shooter: Model, shot: ShotTypes.Shot, origin: Vector3, velocities: { Vector3 })
	local shots = {}
	for _, velocity in velocities do
		nextId += 1
		table.insert(flying, {
			Id = nextId,
			Shooter = shooter,
			Shot = shot,
			Origin = origin,
			Velocity = velocity,
			Elapsed = 0,
			Last = origin,
		})
		table.insert(shots, { Id = nextId, Velocity = velocity })
	end
	broadcast({
		Type = "EnemyShot",
		Shooter = shooter,
		Visual = shot.Visual,
		Origin = origin,
		Gravity = shot.Gravity,
		Shots = shots,
	})
	if not connection then
		connection = RunService.Heartbeat:Connect(step)
	end
end

return Projectiles
