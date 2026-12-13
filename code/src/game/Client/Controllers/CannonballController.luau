--!strict
-- Menggambar peluru meriam dari Remote "CombatEvent" (Cannonball / CannonballHit): bola gelap + jejak, asap di moncong,
-- percikan saat kena. Posisi dihitung dengan Ballistics yang sama dengan server. Semua instance lokal di klien.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)

local BallConfig = Config.Combat.Cannonball
local GRACE = 0.75 -- dtk setelah MaxFlightTime sebelum bola dibuang bila event hit hilang

type Ball = { Part: Part, Origin: Vector3, Velocity: Vector3, Start: number }

local CannonballController = {}

local folder: Folder
local balls: { [number]: Ball } = {}

local SURFACE_COLORS: { [string]: ColorSequence } = {
	Water = ColorSequence.new(Color3.fromRGB(235, 248, 255), Color3.fromRGB(150, 205, 235)),
	Ground = ColorSequence.new(Color3.fromRGB(190, 160, 120), Color3.fromRGB(120, 100, 75)),
	Ship = ColorSequence.new(Color3.fromRGB(255, 190, 90), Color3.fromRGB(140, 95, 55)),
	Enemy = ColorSequence.new(Color3.fromRGB(255, 190, 90), Color3.fromRGB(140, 95, 55)),
}

local function anchorPart(position: Vector3): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Transparency = 1
	part.Size = Vector3.one
	part.Position = position
	part.Parent = folder
	return part
end

local function burst(position: Vector3, colors: ColorSequence, count: number, speed: number, size: number)
	local part = anchorPart(position)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Color = colors
	emitter.Lifetime = NumberRange.new(0.5, 0.9)
	emitter.Speed = NumberRange.new(speed * 0.6, speed)
	emitter.SpreadAngle = Vector2.new(60, 60)
	emitter.Acceleration = Vector3.new(0, -50, 0)
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size),
		NumberSequenceKeypoint.new(1, size * 0.3),
	})
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.LightEmission = 0.2
	emitter.Parent = part
	emitter:Emit(count)
	Debris:AddItem(part, 1.5)
end

local function smoke(position: Vector3)
	local part = anchorPart(position)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Enabled = false
	emitter.Color = ColorSequence.new(Color3.fromRGB(210, 210, 210), Color3.fromRGB(110, 110, 110))
	emitter.Lifetime = NumberRange.new(0.8, 1.4)
	emitter.Speed = NumberRange.new(4, 9)
	emitter.SpreadAngle = Vector2.new(35, 35)
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 2),
		NumberSequenceKeypoint.new(1, 6),
	})
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.3),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Parent = part
	emitter:Emit(10)
	Debris:AddItem(part, 2)
end

local function remove(id: number)
	local ball = balls[id]
	if ball then
		balls[id] = nil
		ball.Part:Destroy()
	end
end

local function spawnBall(data: { [string]: any })
	local id = data.Id :: number
	remove(id)
	local origin = data.Origin :: Vector3
	local part = Instance.new("Part")
	part.Name = "Cannonball"
	part.Shape = Enum.PartType.Ball
	part.Size = Vector3.one * BallConfig.Radius * 2
	part.Color = Color3.fromRGB(30, 30, 34)
	part.Material = Enum.Material.Metal
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Position = origin

	local top = Instance.new("Attachment")
	top.Position = Vector3.new(0, BallConfig.Radius * 0.6, 0)
	top.Parent = part
	local bottom = Instance.new("Attachment")
	bottom.Position = Vector3.new(0, -BallConfig.Radius * 0.6, 0)
	bottom.Parent = part
	local trail = Instance.new("Trail")
	trail.Attachment0 = top
	trail.Attachment1 = bottom
	trail.Lifetime = 0.35
	trail.Color = ColorSequence.new(Color3.fromRGB(230, 230, 230))
	trail.Transparency = NumberSequence.new(0.5, 1)
	trail.Parent = part
	part.Parent = folder

	balls[id] = { Part = part, Origin = origin, Velocity = data.Velocity :: Vector3, Start = time() }
	smoke(origin)
end

local function onHit(data: { [string]: any })
	remove(data.Id :: number)
	local surface = data.Surface :: string
	local colors = SURFACE_COLORS[surface] or SURFACE_COLORS.Water
	if surface == "Water" then
		burst(data.Position :: Vector3, colors, 18, 38, 3)
	else
		burst(data.Position :: Vector3, colors, 24, 45, 1.6)
	end
end

function CannonballController:Start()
	folder = Instance.new("Folder")
	folder.Name = "Cannonballs"
	folder.Parent = Workspace

	Net.event("CombatEvent").OnClientEvent:Connect(function(data: any)
		if type(data) ~= "table" then
			return
		end
		if data.Type == "Cannonball" then
			spawnBall(data)
		elseif data.Type == "CannonballHit" then
			onHit(data)
		end
	end)

	RunService.RenderStepped:Connect(function()
		local now = time()
		for id, ball in balls do
			local elapsed = now - ball.Start
			if elapsed > BallConfig.MaxFlightTime + GRACE then
				remove(id)
			else
				ball.Part.Position = Ballistics.positionAt(ball.Origin, ball.Velocity, elapsed)
			end
		end
	end)
end

return CannonballController
