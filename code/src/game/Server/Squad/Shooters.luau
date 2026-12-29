--!strict
-- Musuh ranged dalam satu kelompok: siapa yang aktif menembak (jatahnya terpisah dari penyerang jarak dekat), dan di mana
-- ia berdiri. State dipilih dengan skor (Config.Squad.Shooter.Score):
--   Shoot   = aktif: berdiri di jarak senjatanya, membidik begitu selesai mengisi
--   Circle  = menunggu jatah: berpindah-pindah di jarak yang sama
--   Recover = sasaran terlalu dekat: mundur
-- Tempat berdiri = titik dengan nilai tertinggi: sasaran terlihat, teman tidak menghalangi, penembak lain di sisi lain,
-- dan jaraknya pas. Menembaknya sendiri: Server/Enemies/Shooter.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local Sight = require(script.Parent.Parent.World.Sight)
local Duty = require(script.Parent.Duty)
local Footing = require(script.Parent.Footing)
local Formation = require(script.Parent.Formation)
local Types = require(script.Parent.Types)

local SquadConfig = Config.Squad
local Settings = SquadConfig.Shooter
local Spot = Settings.Spot
local MATE_CLEAR = Config.EnemyShots.BodyClear

local random = Random.new()

local Shooters = {}

-- Ada teman di dekat garis tembak from -> to?
local function matesBlock(from: Vector3, to: Vector3, self: Types.Entry, all: { Types.Entry }): boolean
	local path = Flat.vector(to - from)
	local length = path.Magnitude
	if length < 1 then
		return false
	end
	local direction = path / length
	for _, other in all do
		if other ~= self then
			local offset = Flat.vector(other.Position - from)
			local along = offset:Dot(direction)
			if along > 0 and along < length and (offset - direction * along).Magnitude < MATE_CLEAR then
				return true
			end
		end
	end
	return false
end

local function isCrowded(point: Vector3, self: Types.Entry, shooters: { Types.Entry }): boolean
	for _, other in shooters do
		if other ~= self and Flat.distance(other.Member.Goal or other.Position, point) < Settings.Crowd then
			return true
		end
	end
	return false
end

-- Nilai berdiri di `point` (setinggi kaki); `eye` = pusat badannya di sana.
local function rate(
	foe: Types.Foe,
	entry: Types.Entry,
	point: Vector3,
	eye: Vector3,
	shooters: { Types.Entry },
	all: { Types.Entry }
): (number, boolean)
	local range = entry.Range :: Types.Range
	local distance = Flat.distance(point, foe.Position)
	local sees = distance <= range.Range and Sight.clear(eye, foe.Position)
	local bearing = Formation.bearing(foe.Position, point)
	local nearest = Spot.SpreadAngle
	for _, other in shooters do
		if other ~= entry then
			local angle = Formation.bearing(foe.Position, other.Member.Goal or other.Position)
			nearest = math.min(nearest, math.abs(Formation.turn(angle, bearing)))
		end
	end
	local score = (if sees then Spot.Sight else 0)
		+ (if matesBlock(point, foe.Position, entry, all) then Spot.Mates else 0)
		+ Spot.Spread * nearest / Spot.SpreadAngle
		+ Spot.Travel * Flat.distance(point, entry.Position)
		+ Spot.TooNear * math.max(range.Min - distance, 0)
		+ Spot.TooFar * math.max(distance - range.Max, 0)
		+ random:NextNumber(0, Spot.Random)
	return score, sees
end

local function pickSpot(foe: Types.Foe, entry: Types.Entry, shooters: { Types.Entry }, all: { Types.Entry }): Vector3?
	local range = entry.Range :: Types.Range
	local member = entry.Member
	local position = entry.Position
	local distance = Flat.distance(position, foe.Position)
	local bearing = Formation.bearing(foe.Position, position)
	local retreating = member.State == "Recover"

	local best: Vector3? = nil
	local bestScore, bestSees = -math.huge, false
	local here = Footing.check(entry, position)
	local restless = member.Restless or member.State == "Circle"
	if here and not retreating and not restless then
		bestScore, bestSees = rate(foe, entry, here, position, shooters, all)
		best, bestScore = here, bestScore + Spot.Stay
	end
	for _, turn in Settings.Angles do
		for _, depth in Settings.Depths do
			local radius = range.Min + (range.Max - range.Min) * depth
			local point = Formation.point(foe.Position, bearing + math.rad(turn), radius)
			local skip = isCrowded(point, entry, shooters)
				or (restless and Flat.distance(point, position) < Settings.MinStep)
			local floor = if skip then nil else Footing.check(entry, point)
			if floor and here then
				local eye = floor + Vector3.new(0, position.Y - here.Y, 0)
				local score, sees = rate(foe, entry, floor, eye, shooters, all)
				if score > bestScore then
					best, bestScore, bestSees = floor, score, sees
				end
			end
		end
	end
	if retreating then
		if best and Flat.distance(best, foe.Position) > distance then
			return best
		end
		-- Tempatnya sempit: mundur sejauh yang bisa.
		for _, turn in Settings.Angles do
			local point = Formation.point(foe.Position, bearing + math.rad(turn), distance + Settings.Crowd)
			local floor = Footing.check(entry, point)
			if floor then
				return floor
			end
		end
		return nil
	end
	-- Tidak ada tempat yang bisa melihat sasaran: mendekat lewat jalur biasa.
	return if bestSees then best else nil
end

local function scores(foe: Types.Foe, entry: Types.Entry, canShoot: boolean, now: number): { [string]: number }
	local member = entry.Member
	local range = entry.Range :: Types.Range
	local weights = Settings.Score
	-- Sesudah mulai mundur, baru berhenti di jarak yang disukainya.
	local edge = if member.State == "Recover" then range.Min else range.Near
	local closeness = math.clamp((edge - Flat.distance(entry.Position, foe.Position)) / (edge / 2), 0, 1)
	local wait = math.clamp((now - member.WaitSince) / SquadConfig.Turn.WaitFullSeconds, 0, 1)
	local result = {
		Shoot = if canShoot then weights.Shoot + (if member.Token then 0 else weights.ShootWait * wait) else 0,
		Circle = weights.Circle,
		Recover = if closeness > 0 then weights.Recover * closeness + weights.RecoverPressure * member.Pressure else 0,
	}
	local current = member.State
	if (result[current] or 0) > 0 then
		result[current] += weights.Sticky
	end
	return result
end

local function best(list: { [string]: number }): Types.State
	if list.Recover > list.Circle and list.Recover > list.Shoot then
		return "Recover"
	end
	return if list.Shoot > list.Circle then "Shoot" else "Circle"
end

-- `shooters` = yang ranged, `all` = seluruh kelompok (untuk garis tembak).
function Shooters.step(foe: Types.Foe, shooters: { Types.Entry }, all: { Types.Entry }, now: number)
	local free = foe.Shooters or 0
	for _, entry in shooters do
		local member = entry.Member
		if member.State == "Free" then
			Duty.set(member, "Circle", now)
			member.WaitSince = now
		end
		Duty.expire(member, now)
		if member.Token then
			free -= 1
		end
	end
	-- Yang sudah aktif lebih dulu, lalu yang nilainya tertinggi (= paling lama menunggu).
	local order: { Types.Entry } = {}
	for _, entry in shooters do
		local member = entry.Member
		if not member.Busy then -- yang sedang membidik menyelesaikan tembakannya
			member.Scores = scores(foe, entry, member.Token or now >= member.RestUntil, now)
			table.insert(order, entry)
		end
	end
	table.sort(order, function(a, b)
		if a.Member.Token ~= b.Member.Token then
			return a.Member.Token
		end
		local first, second = a.Member.Scores.Shoot, b.Member.Scores.Shoot
		return if first ~= second then first > second else a.Member.WaitSince < b.Member.WaitSince
	end)
	for _, entry in order do
		local member = entry.Member
		if not member.Token and free <= 0 then
			member.Scores.Shoot = 0
		end
		local state = best(member.Scores)
		if state == "Shoot" and not member.Token then
			Duty.grant(member, now)
			free -= 1
		end
		if state ~= member.State then
			member.SpotUntil = 0
		end
		Duty.set(member, state, now)
	end

	for _, entry in shooters do
		local member = entry.Member
		if member.Busy then
			member.Goal = nil
			continue
		end
		local distance = Flat.distance(entry.Position, foe.Position)
		member.Blocked = matesBlock(entry.Position, foe.Position, entry, all)
		if distance > (entry.Range :: Types.Range).Range then
			member.Goal = nil -- masih jauh: mendekat lewat jalur biasa
			member.SpotUntil = 0
			continue
		end
		if now >= member.SpotUntil then
			member.SpotUntil = now
				+ (
					if member.State == "Recover" or member.Blocked
						then Settings.RetreatRethink
						elseif member.State == "Circle" then random:NextNumber(Settings.WaitMin, Settings.WaitMax)
						else random:NextNumber(Settings.RethinkMin, Settings.RethinkMax)
				)
			member.Pace = random:NextNumber(SquadConfig.Circle.MinPace, SquadConfig.Circle.MaxPace)
			member.Goal = pickSpot(foe, entry, shooters, all)
			member.Restless = false
		end
	end
end

return Shooters
