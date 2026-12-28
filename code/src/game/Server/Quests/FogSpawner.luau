--!strict
-- Musuh misi yang terus keluar dari kabut (misi Broken Monolith & Flame Carrier). Kabut mengepul dulu di titik FogSpawn,
-- baru musuhnya keluar dan langsung berburu. Tanpa Gold & jatuhan, supaya misi tidak dipakai mencari Gold tanpa batas.
--   local fog = FogSpawner.new(ctx, { Settings, Kinds = { Skeleton = 60, Drowned = 40 }, Focus = fungsi -> Vector3?, Prey? })
--     Settings = Config Missions.<nama>.Fog ; Focus = pusat perhatian; titik yang dekat dengannya didahulukan
--     Prey = Candidate.Key (Enemies/Targets) yang diincar sebagian musuh (Settings.PreyChance)
--   fog:SetActive(boolean)  (yang sudah keluar tetap bertarung; jedanya tidak diulang dari nol)  ;  fog:Clear() (semua larut)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local EnemyService = require(script.Parent.Parent.Services.EnemyService)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local IslandPlanner = require(script.Parent.Parent.World.IslandPlanner)
local QuestContext = require(script.Parent.QuestContext)

local FogConfig = Config.World.Fog

export type Options = {
	Settings: any,
	Kinds: { [string]: number },
	Focus: () -> Vector3?,
	Prey: Instance?,
}

local FogSpawner = {}
FogSpawner.__index = FogSpawner

function FogSpawner.new(ctx: QuestContext.Context, options: Options)
	local spots: { CFrame } = {}
	for name in ctx.Plan.FogSpawn do
		table.insert(spots, ctx:Spot("FogSpawn", name))
	end
	local self = setmetatable({
		_ctx = ctx,
		_options = options,
		_spots = spots,
		_active = false,
		_alive = {} :: { [Model]: boolean },
		_rising = 0, -- kabut yang sedang mengepul
		_nextAt = 0,
	}, FogSpawner)
	ctx:Add(function()
		for model in self._alive do
			EnemyService:Remove(model)
		end
	end)
	ctx:Every(options.Settings.Tick, function()
		self:_step()
	end)
	return self
end

export type Spawner = typeof(FogSpawner.new(nil :: any, nil :: any))

function FogSpawner.SetActive(self: Spawner, active: boolean)
	self._active = active
end

function FogSpawner.Clear(self: Spawner)
	self._active = false
	for model in self._alive do
		EnemyService:Banish(model)
	end
	table.clear(self._alive)
end

function FogSpawner.Alive(self: Spawner): number
	local count = 0
	for model in self._alive do
		if model.Parent and model:GetAttribute("Dead") ~= true then
			count += 1
		else
			self._alive[model] = nil
		end
	end
	return count
end

-- Titik acak yang cukup jauh dari pemain & dekat pusat perhatian; bila tidak ada, yang terdekat dari pusat itu.
function FogSpawner._pick(self: Spawner, focus: Vector3): CFrame?
	local settings = self._options.Settings
	local near: { CFrame } = {}
	local fallback: CFrame?, fallbackDistance = nil, math.huge
	for _, spot in self._spots do
		if #self._ctx:Nearby(spot.Position, settings.PlayerDistance) > 0 then
			continue
		end
		local distance = (spot.Position - focus).Magnitude
		if distance <= settings.MaxDistance then
			table.insert(near, spot)
		end
		if distance < fallbackDistance then
			fallback, fallbackDistance = spot, distance
		end
	end
	return if #near > 0 then near[self._ctx.Random:NextInteger(1, #near)] else fallback
end

local function puff(ctx: QuestContext.Context, spot: CFrame, settings: any)
	local part = Instance.new("Part")
	part.Name = "FogPuff"
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Transparency = 1
	part.Size = settings.PuffSize
	part.CFrame = spot * CFrame.new(0, part.Size.Y / 2, 0)
	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = FogConfig.Puff.Texture
	emitter.Color = ColorSequence.new(FogConfig.PuffColor)
	emitter.Size = NumberSequence.new(settings.PuffSize.X * 0.4, settings.PuffSize.X)
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.25, 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Lifetime = NumberRange.new(0.9, 1.4)
	emitter.Speed = NumberRange.new(1, 3)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.Rotation = NumberRange.new(0, 360)
	emitter.RotSpeed = NumberRange.new(-30, 30)
	emitter.Rate = settings.PuffRate
	emitter.LightInfluence = 0.6
	emitter.Parent = part
	part.Parent = ctx:Folder()
	ctx:Delay(settings.RiseSeconds, function()
		emitter.Enabled = false
	end)
	ctx:Delay(settings.RiseSeconds + emitter.Lifetime.Max, function()
		part:Destroy()
	end)
end

function FogSpawner._step(self: Spawner)
	local options = self._options
	local settings = options.Settings
	local now = os.clock()
	local focus = if self._active then options.Focus() else nil
	if not focus or now < self._nextAt then
		return
	end
	local extra = math.max(GameSessionService:GetCrewSize() - 1, 0)
	if self:Alive() + self._rising >= settings.MaxAlive + extra * settings.AlivePerPlayer then
		return
	end
	local spot = self:_pick(focus)
	if not spot then
		return
	end
	self._nextAt = now + math.max(settings.Interval * settings.IntervalPerPlayer ^ extra, settings.MinInterval)
	self._rising += 1
	local ctx = self._ctx
	puff(ctx, spot, settings)
	ctx:Delay(settings.RiseSeconds, function()
		self._rising -= 1
		if not self._active then
			return
		end
		local model = EnemyService:Spawn(IslandPlanner.pick(ctx.Random, options.Kinds), spot, ctx.Island, {
			OneTime = true,
			Hunt = true,
			NoReward = true,
			Prey = if options.Prey and ctx.Random:NextNumber() < settings.PreyChance then options.Prey else nil,
		})
		if model then
			self._alive[model] = true
		end
	end)
end

return FogSpawner
