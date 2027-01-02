--!strict
-- Butir peluru yang menyebar dari moncong: bola kecil menyala + jejak singkat, berhenti & memercik di benda pertama yang kena.
-- HANYA tampilan. Damage tetap kerucut di server, jadi ujung tiap butir dihitung dari kerucut yang sama (titik asal, Range,
-- Degrees milik Hit): lebar sebaran yang terlihat = daerah yang benar-benar kena.
--   Pellets.fire(moncong, titik asal kerucut, arah bidik, hit, info, calm, abaikan)
-- `info` = Config.Moves.<Tool>.Effects.Shots.<Gerak>.Pellets. Butir dipakai ulang (kolam), bergerak lewat satu koneksi bersama.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Fx = require(script.Parent.Fx)
local LightPool = require(script.Parent.LightPool)

local VfxConfig = Config.Vfx
local INVISIBLE = Config.Combat.Ranged.InvisibleTransparency
local FRIEND_TAGS = { "CrewAi", "FortGuard" } -- sama dengan ShotCast di server: tidak menahan peluru pemain
local MAX_PASSES = 4 -- benda tak terlihat yang ditembus per butir
local POOL_SIZE = 40 -- butir menganggur yang disimpan

export type Ring = { Count: number, Radius: number } -- Radius 0..1 = bagian dari lebar kerucut
export type Info = {
	Rings: { Ring },
	Jitter: number, -- acak letak butir (bagian dari lebar kerucut)
	Speed: number, -- studs/dtk
	SpeedJitter: number, -- 0..1
	Size: number, -- studs
	Color: Color3,
	Trail: { Life: number, Transparency: number, Color: ColorSequence },
	Light: { Level: number, Strength: number }?, -- satu lampu yang ikut terbang bersama kawanannya
	Impact: { Sparks: number, Spark: { [string]: any }, Dust: number, DustProps: { [string]: any } },
}
type Pellet = { Part: BasePart, Trail: Trail }
type Flight = {
	Pellet: Pellet,
	From: Vector3,
	Path: Vector3, -- dari moncong ke titik berhenti
	Born: number,
	Life: number,
	Landed: boolean,
	Result: RaycastResult?,
	Info: Info,
	Sparks: boolean,
	Calm: boolean,
}
type Swarm = { Lamp: LightPool.Lamp, From: Vector3, Path: Vector3, Born: number, Life: number }

local Pellets = {}

local idle: { Pellet } = {}
local flights: { Flight } = {}
local swarms: { Swarm } = {}
local running: RBXScriptConnection? = nil

local function newPellet(): Pellet
	local part = Instance.new("Part")
	part.Name = "Pellet"
	part.Shape = Enum.PartType.Ball
	part.Material = Enum.Material.Neon
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.CastShadow = false
	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Name, bottom.Name = "Top", "Bottom"
	top.Parent, bottom.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = top, bottom
	trail.FaceCamera = true
	trail.MinLength = 0.05
	trail.WidthScale = NumberSequence.new(1, 0.15)
	trail.LightEmission = 0.6
	trail.LightInfluence = 0
	trail.Enabled = false
	trail.Parent = part
	return { Part = part, Trail = trail }
end

local function take(info: Info, at: Vector3, calm: boolean): Pellet
	local pellet = table.remove(idle) or newPellet()
	local part, trail = pellet.Part, pellet.Trail
	local hidden = if calm then VfxConfig.Others.Transparency else 0
	part.Size = Vector3.one * info.Size
	part.Color = info.Color
	part.Transparency = hidden
	part.Position = at
	for name, side in { Top = 0.5, Bottom = -0.5 } do
		(part:FindFirstChild(name) :: Attachment).Position = Vector3.new(0, info.Size * side, 0)
	end
	trail.Lifetime = info.Trail.Life
	trail.Color = info.Trail.Color
	trail.Transparency = NumberSequence.new(math.min(info.Trail.Transparency + hidden, 1), 1)
	part.Parent = Workspace
	trail:Clear()
	trail.Enabled = true
	return pellet
end

local function give(pellet: Pellet)
	pellet.Trail.Enabled = false
	pellet.Trail:Clear()
	if #idle < POOL_SIZE then
		pellet.Part.Parent = nil
		table.insert(idle, pellet)
	else
		pellet.Part:Destroy()
	end
end

local function isEnemy(instance: Instance): boolean
	local model = instance:FindFirstAncestorWhichIsA("Model")
	while model do
		if model:GetAttribute("EnemyId") ~= nil then
			return true
		end
		model = model:FindFirstAncestorWhichIsA("Model")
	end
	return false
end

-- Musuh hanya mendapat debu: percikan & bunyi besar milik musuh yang benar-benar terluka (siaran MoveHit server).
local function land(flight: Flight)
	local result = flight.Result
	if not result then
		return
	end
	local impact = flight.Info.Impact
	local cframe = CFrame.lookAlong(result.Position + result.Normal * 0.1, result.Normal)
	local dust = table.clone(impact.DustProps)
	dust.Color = ColorSequence.new(result.Instance.Color:Lerp(Color3.fromRGB(206, 190, 160), 0.6))
	Fx.burst(cframe, impact.Dust, dust, flight.Calm)
	if flight.Sparks and not isEnemy(result.Instance) then
		Fx.burst(cframe, impact.Sparks, impact.Spark, flight.Calm)
		Fx.flash(result.Position + result.Normal * 0.5, 1, flight.Info.Color, flight.Calm)
	end
end

local function step()
	local now = os.clock()
	local parts, places = {}, {}
	for index = #flights, 1, -1 do
		local flight = flights[index]
		local ratio = math.min((now - flight.Born) / flight.Life, 1)
		if not flight.Landed then
			table.insert(parts, flight.Pellet.Part)
			table.insert(places, CFrame.lookAlong(flight.From + flight.Path * ratio, flight.Path))
			if ratio >= 1 then
				flight.Landed = true
				land(flight)
			end
		else
			-- Bolanya hilang begitu kena; jejaknya diberi waktu memudar.
			flight.Pellet.Part.Transparency = 1
			if now - flight.Born >= flight.Life + flight.Info.Trail.Life then
				give(flight.Pellet)
				table.remove(flights, index)
			end
		end
	end
	Workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
	for index = #swarms, 1, -1 do
		local swarm = swarms[index]
		local ratio = (now - swarm.Born) / swarm.Life
		if ratio >= 1 then
			swarm.Lamp.stop()
			table.remove(swarms, index)
		else
			swarm.Lamp.move(swarm.From + swarm.Path * ratio)
		end
	end
	if #flights == 0 and #swarms == 0 and running then
		running:Disconnect()
		running = nil
	end
end

local function paramsFor(ignore: { Instance }): RaycastParams
	local list = table.clone(ignore)
	for _, other in Players:GetPlayers() do
		if other.Character then
			table.insert(list, other.Character)
		end
	end
	for _, tag in FRIEND_TAGS do
		for _, friend in CollectionService:GetTagged(tag) do
			table.insert(list, friend)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = list
	params.IgnoreWater = true
	return params
end

local function cast(from: Vector3, path: Vector3, params: RaycastParams): RaycastResult?
	for _ = 1, MAX_PASSES do
		local result = Workspace:Raycast(from, path, params)
		if not result or result.Instance.Transparency < INVISIBLE then
			return result
		end
		params:AddToFilter(result.Instance)
	end
	return nil
end

-- Arah tiap butir di dalam kerucut: cincin merata yang diputar acak, supaya pola tidak pernah menggumpal di satu sisi.
local function spread(aim: Vector3, degrees: number, info: Info): { Vector3 }
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local portion = if touch then VfxConfig.TouchParticleScale else 1
	local axis = CFrame.lookAlong(Vector3.zero, aim)
	local list = {}
	for _, ring in info.Rings do
		local count = math.max(1, math.round(ring.Count * portion))
		local turn = math.random() * 2 * math.pi
		for index = 1, count do
			local radius = math.clamp(ring.Radius + (math.random() * 2 - 1) * info.Jitter, 0, 1)
			local around = turn + index / count * 2 * math.pi
			local way = axis * CFrame.Angles(0, 0, around) * CFrame.Angles(math.rad(degrees) * radius, 0, 0)
			table.insert(list, way.LookVector)
		end
	end
	return list
end

function Pellets.fire(
	muzzle: Vector3,
	origin: Vector3,
	aim: Vector3,
	hit: { Range: number, Degrees: number? },
	info: Info,
	calm: boolean,
	ignore: { Instance }
)
	local params = paramsFor(ignore)
	-- Moncong yang masuk ke dinding: butir berhenti di permukaannya, bukan muncul di baliknya.
	local blocked = cast(origin, muzzle - origin, params)
	local from = if blocked then blocked.Position + blocked.Normal * 0.1 else muzzle
	local now = os.clock()
	for index, direction in spread(aim, hit.Degrees or 0, info) do
		local path = origin + direction * hit.Range - from
		local result = blocked or cast(from, path, params)
		if result then
			path = result.Position - from
		end
		local speed = info.Speed * (1 + (math.random() * 2 - 1) * info.SpeedJitter)
		table.insert(flights, {
			Pellet = take(info, from, calm),
			From = from,
			Path = if path.Magnitude > 0.01 then path else aim * 0.01,
			Born = now,
			Life = math.max(path.Magnitude / speed, 1 / 60),
			Landed = false,
			Result = result,
			Info = info,
			Sparks = index % 2 == 1, -- separuhnya cukup; percikan yang berdempetan hanya menambah beban
			Calm = calm,
		})
	end
	local light = info.Light
	if light and not calm then
		local ahead = cast(from, aim * hit.Range, params)
		local path = if ahead then ahead.Position - from else aim * hit.Range
		local lamp = LightPool.hold(from, light.Level, info.Color)
		lamp.level(light.Strength)
		table.insert(swarms, {
			Lamp = lamp,
			From = from,
			Path = path * 0.95,
			Born = now,
			Life = math.max(path.Magnitude / info.Speed, 1 / 60),
		})
	end
	if not running then
		running = RunService.PreRender:Connect(step)
	end
end

return Pellets
