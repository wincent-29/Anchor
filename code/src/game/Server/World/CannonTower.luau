--!strict
-- Menara meriam darat yang menembaki kapal kru & sekutu (Enemies/ShipTargets). Dipakai Pinewatch Fort; disiapkan juga untuk Redtide Hold.
--   local tower = CannonTower.new({ Base, Muzzle, Parts, Settings, CanFire })
--     Base = letak meriam, -Z = arah laut; Muzzle = moncong relatif Base; Parts = mesh yang ikut berputar (sudah ctx:Keep)
--     CanFire(hull) = aturan tambahan pemilik (mis. aman di dekat pantai); boleh kosong
--   local line = CannonTower.line({ tower, ... }, jeda)   menembak bergiliran; line.Step() tiap ±0,25 detik, line.Silence() = berhenti
-- Satu tembakan: laras memutar & moncong menyala selama Settings.WarnSeconds sambil lingkaran di air menandai titik jatuh, baru
-- pelurunya keluar. Titik jatuh tidak berubah lagi setelah ditandai, jadi kapal bisa membelok atau mengerem.
-- Tanda & kilat digambar klien (QuestShellController) dari Remote "CombatEvent":
--   { Type = "ShellWarning", Position, Radius, Seconds, Muzzle?, Charge? } dan { Type = "MuzzleFlash", Position }

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Ballistics = require(ReplicatedStorage.GameShared.Ballistics)
local ShipTargets = require(script.Parent.Parent.Enemies.ShipTargets)
local CannonballService = require(script.Parent.Parent.Services.CannonballService)

local BallSpeed = Config.Combat.Cannonball.Speed
local SeaLevel = Config.World.SeaLevel

export type Settings = {
	Range: number, -- studs dari menara
	MinRange: number, -- lebih dekat dari ini laras tidak bisa menunduk
	ArcDegrees: number, -- ke kiri & kanan dari arah laut menara
	Reload: number, -- dtk
	WarnSeconds: number,
	Shots: number,
	ShotInterval: number, -- dtk antar peluru
	Spread: number, -- studs dari titik perkiraan
	Damage: number, -- per peluru
	MarkRadius: number,
}
export type Options = {
	Base: CFrame,
	Muzzle: Vector3,
	Parts: { BasePart },
	Settings: Settings,
	CanFire: ((hull: BasePart) -> boolean)?,
}
export type Tower = { Step: (now: number) -> boolean, Silence: () -> () }
export type Line = { Step: () -> (), Silence: () -> () }

local CannonTower = {}

local random = Random.new()

-- Lingkaran di titik jatuh. `muzzle` & `charge` = moncong yang menyala selama `charge` detik.
function CannonTower.mark(position: Vector3, radius: number, seconds: number, muzzle: Vector3?, charge: number?)
	Net.event("CombatEvent"):FireAllClients({
		Type = "ShellWarning",
		Position = position,
		Radius = radius,
		Seconds = seconds,
		Muzzle = muzzle,
		Charge = charge,
	})
end

function CannonTower.flash(position: Vector3)
	Net.event("CombatEvent"):FireAllClients({ Type = "MuzzleFlash", Position = position })
end

function CannonTower.flightSeconds(from: Vector3, to: Vector3): number
	return Flat.distance(from, to) / BallSpeed
end

function CannonTower.scatter(point: Vector3, spread: number): Vector3
	local angle = random:NextNumber(0, 2 * math.pi)
	return point + Vector3.new(math.cos(angle), 0, math.sin(angle)) * spread * math.sqrt(random:NextNumber())
end

function CannonTower.new(options: Options): Tower
	local settings = options.Settings
	local base = options.Base
	local canFire = options.CanFire
	local center = base.Position
	local forward = Flat.unit(base.LookVector)
	local offsets: { [BasePart]: CFrame } = {}
	for _, part in options.Parts do
		offsets[part] = base:ToObjectSpace(part.CFrame)
	end
	local readyAt = 0
	local silent = false
	local turns: { Tween } = {}

	local function inArc(point: Vector3): boolean
		local offset = Flat.vector(point - center)
		local distance = offset.Magnitude
		return distance >= settings.MinRange
			and distance <= settings.Range
			and math.deg(math.acos(math.clamp(offset.Unit:Dot(forward), -1, 1))) <= settings.ArcDegrees
	end

	local function pick(): BasePart?
		local best: BasePart?, bestDistance = nil, math.huge
		for _, hull in ShipTargets.list() do
			local distance = Flat.distance(hull.Position, center)
			if distance < bestDistance and inArc(hull.Position) and (not canFire or canFire(hull)) then
				best, bestDistance = hull, distance
			end
		end
		return best
	end

	-- Letak meriam saat menghadap titik ini, tetap di dalam sudutnya.
	local function facing(point: Vector3): CFrame
		local cross = forward:Cross(Flat.unit(point - center, forward)).Y
		local dot = forward:Dot(Flat.unit(point - center, forward))
		local limit = math.rad(settings.ArcDegrees)
		return base * CFrame.Angles(0, math.clamp(math.atan2(cross, dot), -limit, limit), 0)
	end

	local tower = {}

	-- true bila mulai menembak.
	function tower.Step(now: number): boolean
		if silent or now < readyAt then
			return false
		end
		local hull = pick()
		if not hull then
			return false
		end
		readyAt = now + settings.WarnSeconds + settings.Reload
		local velocity = Flat.vector(hull.AssemblyLinearVelocity)
		local lead = settings.WarnSeconds + CannonTower.flightSeconds(center, hull.Position)
		local expected = Flat.vector(hull.Position + velocity * lead) + Vector3.yAxis * SeaLevel
		local aimed = facing(expected)
		local muzzle = aimed * options.Muzzle
		local info = TweenInfo.new(settings.WarnSeconds * 0.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		table.clear(turns)
		for part, offset in offsets do
			local turn = TweenService:Create(part, info, { CFrame = aimed * offset })
			table.insert(turns, turn)
			turn:Play()
		end
		for index = 1, settings.Shots do
			local goal = CannonTower.scatter(expected, settings.Spread)
			local delay = settings.WarnSeconds + (index - 1) * settings.ShotInterval
			CannonTower.mark(
				goal,
				settings.MarkRadius,
				delay + CannonTower.flightSeconds(muzzle, goal),
				if index == 1 then muzzle else nil,
				if index == 1 then settings.WarnSeconds else nil
			)
			task.delay(delay, function()
				if silent then
					return
				end
				CannonTower.flash(muzzle)
				CannonballService:Fire({
					Origin = muzzle,
					Velocity = Ballistics.solve(muzzle, goal),
					Damage = settings.Damage,
					Team = "Enemy",
				})
			end)
		end
		return true
	end

	function tower.Silence()
		silent = true
		for _, turn in turns do
			turn:Cancel() -- supaya tidak menimpa letak semula yang dikembalikan ctx
		end
	end

	return tower
end

-- Menara dalam satu benteng bergiliran: paling cepat satu mulai menembak tiap `gap` detik.
function CannonTower.line(towers: { Tower }, gap: number): Line
	local nextAt = 0
	local line = {}

	function line.Step()
		local now = os.clock()
		if now < nextAt then
			return
		end
		for _, tower in towers do
			if tower.Step(now) then
				nextAt = now + gap
				return
			end
		end
	end

	function line.Silence()
		for _, tower in towers do
			tower.Silence()
		end
	end

	return line
end

return CannonTower
