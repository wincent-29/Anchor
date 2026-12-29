--!strict
-- Otak kelompok: memberi tiap AI sasaran, state dengan skor tertinggi, tempat di garis depan, dan tempat berdiri.
-- Gerak & pukulannya tetap dikerjakan pemilik AI (LandBrain, CrewAi/Duel). Kelompok = semua yang mengincar sasaran sama.
--   local squad = Squad.new(side)   -- Config.Squad.Modes.<mode> atau Config.Squad.Team
--   tiap putaran: squad:Step(entries, now) lalu baca member.State / Target / Goal
--   sebelum mengayun: Squad.strike(member, position, windup); setelah selesai: squad:Finished(member, cooldown, now)
--   Penyerang tidak bergantian: masing-masing memukul begitu cooldown-nya sendiri habis.
--   kena pukul: Squad.hit(member, damage / HP maks, penyerang, now); tidak bertarung lagi: Squad.leave(member)
-- Skor tampil di atas kepala bila Attribute Workspace "DevSquadStates" = true (Client/Controllers/SquadController).
-- Kontrak Model: Attribute SquadState & SquadScores (hanya saat DevSquadStates), SquadSay & SquadSayCount.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local SquadTypes = require(ReplicatedStorage.Shared.Config.SquadConfig)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local Footing = require(script.Footing)
local Formation = require(script.Formation)
local Score = require(script.Score)
local Targeting = require(script.Targeting)
local Types = require(script.Types)

local SquadConfig = Config.Squad
local Turn = SquadConfig.Turn
local Circle = SquadConfig.Circle
local Recover = SquadConfig.Recover
local Cover = SquadConfig.Cover
local Flank = SquadConfig.Flank
local Ambush = SquadConfig.Ambush

export type Member = Types.Member
export type Foe = Types.Foe
export type Entry = Types.Entry
export type Ward = Types.Ward

type Front = { -- keadaan per sasaran
	SaidAt: number,
	AskedAt: number,
	AmbushReadyAt: number,
}
type SquadData = { Side: SquadTypes.Side, Fronts: { [Instance]: Front }, Time: number }

local random = Random.new()

local Squad = {}
Squad.__index = Squad

export type Squad = typeof(setmetatable({} :: SquadData, Squad))

-- ===== Anggota =====

function Squad.member(model: Model, say: ((key: string) -> ())?): Member
	return {
		Key = model,
		State = "Free",
		StateAt = 0,
		Target = nil,
		Goal = nil,
		Pace = Circle.MinPace,
		Radius = random:NextNumber(Circle.MinRadius, Circle.MaxRadius),
		Token = false,
		Spin = if random:NextInteger(0, 1) == 0 then 1 else -1,
		RoamUntil = 0,
		TurnReadyAt = 0,
		HoldUntil = 0,
		InReachAt = 0,
		ReadyAt = 0,
		Shift = 0,
		Depth = Flank.ReachRatio,
		Busy = false,
		WaitSince = 0,
		RestUntil = 0,
		RecoverReadyAt = 0,
		AmbushUntil = 0,
		CoveredUntil = 0,
		Pressure = 0,
		HitAt = 0,
		HitBy = nil,
		Scores = {},
		Say = say,
	}
end

local function speak(member: Member, key: string)
	if member.Say then
		member.Say(key)
		return
	end
	local model = member.Key
	model:SetAttribute("SquadSay", key)
	model:SetAttribute("SquadSayCount", ((model:GetAttribute("SquadSayCount") or 0) :: number) + 1)
end

local function setState(member: Member, state: Types.State, now: number)
	if member.State == state then
		return
	end
	member.State = state
	member.StateAt = now
	member.Goal = nil
	if state == "Recover" then
		member.RecoverReadyAt = now + Recover.CooldownSeconds
	end
end

local function release(member: Member, now: number)
	if member.Token then
		member.Token = false
		member.WaitSince = now
	end
end

local function grant(member: Member, now: number)
	member.Token = true
	member.HoldUntil = now + random:NextNumber(Turn.HoldMin, Turn.HoldMax)
	member.InReachAt = now
	member.Shift, member.Depth = 0, Flank.ReachRatio
end

function Squad.leave(member: Member)
	if member.State == "Free" then
		return
	end
	member.State = "Free"
	member.Target = nil
	member.Goal = nil
	member.Token = false
	member.Busy = false
	member.Pressure = 0
	member.Key:SetAttribute("SquadState", nil)
	member.Key:SetAttribute("SquadScores", nil)
end

function Squad.hit(member: Member, ratio: number, by: Instance?, now: number)
	member.Pressure = Score.hit(SquadConfig, member.Pressure, ratio)
	member.HitAt = now
	member.HitBy = by
end

-- Selesai mengayun. `cooldown` = cooldown senjatanya; hasilnya waktu boleh memukul lagi (acak, milik AI ini sendiri).
function Squad.Finished(self: Squad, member: Member, cooldown: number, now: number): number
	local jitter = SquadConfig.CooldownJitter
	member.Busy = false
	member.ReadyAt = now + cooldown * self.Side.Cooldown * random:NextNumber(1 - jitter, 1 + jitter)
	member.Shift = random:NextNumber(-Flank.Shift, Flank.Shift)
	member.Depth = random:NextNumber(Flank.MinDepth, Flank.MaxDepth)
	return member.ReadyAt
end

-- Kecepatan berjalan ke Goal (fraksi WalkSpeed).
function Squad.pace(member: Member, now: number): number
	if member.State == "Circle" then
		return member.Pace
	elseif member.State == "Recover" then
		return Recover.SpeedRatio
	elseif now < member.AmbushUntil then
		return Ambush.SpeedScale
	elseif member.State == "Attack" and now < member.ReadyAt - Flank.ApproachSeconds then
		return Flank.StrafeRatio
	end
	return 1
end

-- ===== Kelompok =====

function Squad.new(side: SquadTypes.Side): Squad
	return setmetatable({ Side = side, Fronts = {}, Time = 0 } :: SquadData, Squad)
end

function Squad.SetSide(self: Squad, side: SquadTypes.Side)
	self.Side = side
end

local function frontOf(self: Squad, key: Instance): Front
	local front = self.Fronts[key]
	if not front then
		front = {
			SaidAt = 0,
			AskedAt = 0,
			AmbushReadyAt = 0,
		}
		self.Fronts[key] = front
	end
	return front
end

-- Boleh mulai mengayun sekarang? Hanya soal AI ini sendiri; penyerang lain tidak dilihat. Hasilnya lama ancang-ancang
-- (dari belakang sasaran lebih lama), nil = bukan penyerang.
function Squad.strike(member: Member, position: Vector3, windup: number): number?
	local foe = member.Target
	if not foe or not member.Token then
		return nil
	end
	local offset = Flat.vector(position - foe.Position)
	local look = foe.Look
	if look and offset.Magnitude > 0.1 and look:Dot(offset.Unit) < SquadConfig.Behind.Dot then
		windup *= SquadConfig.Behind.WindupScale
	end
	member.AmbushUntil = 0
	member.Busy = true
	return windup
end

type Duty = { [Member]: Vector3 } -- yang ditutup

-- Yang paling dekat dengan `ward` di antara `group`; yang belum memegang giliran didahulukan.
local function pickCover(group: { Entry }, ward: Vector3, exclude: any, duty: Duty, now: number): Entry?
	local best: Entry? = nil
	local bestScore = math.huge
	for _, entry in group do
		local member = entry.Member
		local free = member.State ~= "Recover" and not member.Busy and now >= member.AmbushUntil
		if free and member.Key ~= exclude and not duty[member] then
			local score = Flat.distance(entry.Position, ward)
			if member.State == "Cover" then
				score -= Cover.Keep
			elseif member.Token then
				score += Cover.ChaseRange
			end
			if score < bestScore then
				best, bestScore = entry, score
			end
		end
	end
	return best
end

local function coverDuties(foe: Foe, group: { Entry }, wards: { Ward }, now: number): Duty
	local duty: Duty = {}
	local function guard(key: any, position: Vector3, radius: number)
		if Flat.distance(foe.Position, position) <= radius then
			local entry = pickCover(group, position, key, duty, now)
			if entry then
				duty[entry.Member] = position
			end
		end
	end
	for _, entry in group do
		if entry.Member.State == "Recover" then
			guard(entry.Member.Key, entry.Position, Cover.ChaseRange)
		end
	end
	for _, ward in wards do
		guard(ward.Key, ward.Position, SquadConfig.Ward.Radius)
	end
	return duty
end

local function endTurn(member: Member, now: number)
	if not member.Token or member.Busy then
		return
	end
	if now > member.HoldUntil then
		release(member, now)
		member.RestUntil = now + Turn.RestSeconds
	elseif now - member.InReachAt > Turn.ReachSeconds then
		release(member, now)
	end
end

-- Sasaran sibuk memukuli salah satu dari kami: penyerang di luar pandangannya langsung masuk.
local function planAmbush(self: Squad, foe: Foe, group: { Entry }, now: number)
	local front = frontOf(self, foe.Key)
	local look = foe.Look
	if not look or now < front.AmbushReadyAt then
		return
	end
	local focus: Member? = nil
	for _, entry in group do
		local member = entry.Member
		if member.HitBy == foe.Key and now - member.HitAt <= Ambush.FocusSeconds then
			if not focus or member.HitAt > focus.HitAt then
				focus = member
			end
		end
	end
	if not focus then
		return
	end
	local best: Member? = nil
	local bestScore = -math.huge
	for _, entry in group do
		local member = entry.Member
		local offset = Flat.vector(entry.Position - foe.Position)
		local distance = offset.Magnitude
		if member ~= focus and member.Token and not member.Busy and distance > 0.1 and distance <= Ambush.Range then
			local dot = look:Dot(offset / distance)
			local score = -distance - dot * Ambush.Range / 2
			if dot <= Ambush.Dot and score > bestScore then
				best, bestScore = member, score
			end
		end
	end
	if best then
		front.AmbushReadyAt = now + Ambush.Cooldown
		best.AmbushUntil = now + Ambush.Seconds
		focus.CoveredUntil = now + Ambush.RetreatSeconds
		if now - front.SaidAt >= SquadConfig.SpeechCooldown then
			front.SaidAt = now
			speak(best, "Ambush")
		end
	end
end

local function chooseStates(self: Squad, foe: Foe, group: { Entry }, wards: { Ward }, now: number)
	local front = frontOf(self, foe.Key)
	local recovering = 0
	for _, entry in group do
		local member = entry.Member
		if member.State == "Free" then
			setState(member, "Circle", now)
			member.WaitSince = now
		end
		endTurn(member, now)
		if member.State == "Recover" then
			recovering += 1
		end
	end
	planAmbush(self, foe, group, now)
	local maxRecover = math.floor(#group * Recover.MaxRatio)
	local duty = coverDuties(foe, group, wards, now)

	local function situationOf(entry: Entry, canAttack: boolean, attackers: { number }): Score.Situation
		local member = entry.Member
		local canRecover = if member.State == "Recover"
			then now - member.StateAt < Recover.MaxSeconds and #group > 1
			else recovering < maxRecover and now >= member.RecoverReadyAt and not member.Busy
		return {
			Pressure = member.Pressure,
			Wait = if member.Token then 0 else math.clamp((now - member.WaitSince) / Turn.WaitFullSeconds, 0, 1),
			Flank = Formation.flank(Formation.bearing(foe.Position, entry.Position), attackers),
			CanAttack = canAttack,
			CanRecover = canRecover,
			Covered = now < member.CoveredUntil,
			CoverDuty = duty[member] ~= nil,
			Current = member.State,
		}
	end

	-- 1. State tanpa berebut giliran. Pemegang giliran hanya melepasnya untuk mundur.
	for _, entry in group do
		local member = entry.Member
		member.Scores = Score.all(SquadConfig, situationOf(entry, member.Token, {}))
		local best = Score.best(member.Scores)
		if best == "Circle" and member.Token then
			best = "Attack"
		end
		if best == "Recover" and member.State ~= "Recover" then
			recovering += 1
			if member.Token and now - front.SaidAt >= SquadConfig.SpeechCooldown then
				front.SaidAt, front.AskedAt = now, now
				speak(member, "Switch")
			end
			release(member, now)
		elseif best == "Cover" and member.State ~= "Cover" and now - front.SaidAt >= SquadConfig.SpeechCooldown then
			front.SaidAt = now
			speak(member, "Cover")
		end
		setState(member, best :: Types.State, now)
	end

	-- 2. Bagikan giliran yang kosong: yang menutup teman dulu, lalu skor Attack tertinggi.
	local free = foe.Limit
	local attackers: { number } = {}
	for _, entry in group do
		if entry.Member.Token then
			free -= 1
			table.insert(attackers, Formation.bearing(foe.Position, entry.Position))
		end
	end
	local function give(entry: Entry)
		local member = entry.Member
		free -= 1
		table.insert(attackers, Formation.bearing(foe.Position, entry.Position))
		grant(member, now)
		if member.State == "Circle" then
			setState(member, "Attack", now)
		end
		if now - front.AskedAt <= SquadConfig.ReplySeconds then
			front.AskedAt = 0
			speak(member, "GotIt")
		end
	end
	for _, entry in group do
		if free > 0 and entry.Member.State == "Cover" and not entry.Member.Token then
			give(entry)
		end
	end
	while free > 0 do
		local best: Entry? = nil
		local bestScore = -math.huge
		for _, entry in group do
			local member = entry.Member
			if member.State == "Circle" and now >= member.RestUntil then
				local scores = Score.all(SquadConfig, situationOf(entry, true, attackers))
				member.Scores = scores
				if scores.Attack > bestScore then
					best, bestScore = entry, scores.Attack
				end
			end
		end
		-- Selalu ada yang maju, walau semuanya sedang tertekan.
		if not best or (#attackers > 0 and bestScore <= best.Member.Scores.Circle) then
			break
		end
		give(best)
	end

	return duty
end

-- Tempat yang sudah dipakai atau dituju teman sekelompok (penyerang tidak dihitung: mereka terus bergerak).
local function isTaken(entry: Entry, group: { Entry }, point: Vector3): boolean
	for _, other in group do
		local member = other.Member
		if
			other ~= entry
			and member.State ~= "Attack"
			and Flat.distance(member.Goal or other.Position, point) < Circle.Spacing
		then
			return true
		end
	end
	return false
end

-- Tempat aman & kosong di sekitar sudut itu.
local function findSpot(entry: Entry, group: { Entry }, center: Vector3, angle: number, radii: { number }): Vector3?
	for _, radius in radii do
		for _, turn in SquadConfig.Footing.Turns do
			local point = Formation.point(center, angle + math.rad(turn), radius)
			local spot = if isTaken(entry, group, point) then nil else Footing.check(entry, point)
			if spot then
				return spot
			end
		end
	end
	return nil
end

-- Penyerang dibagi rata di sekeliling sasaran: melingkar ke sisinya dulu, lalu masuk. Penyergap langsung masuk.
local function placeAttackers(foe: Foe, group: { Entry }, now: number)
	local attackers: { Entry } = {}
	local bearings: { number } = {}
	for _, entry in group do
		if entry.Member.State == "Attack" then
			table.insert(attackers, entry)
			table.insert(bearings, Formation.bearing(foe.Position, entry.Position))
		end
	end
	local slots = Formation.slots(bearings)
	for index, entry in attackers do
		local member = entry.Member
		if Flat.distance(entry.Position, foe.Position) > SquadConfig.NearRange then
			member.Goal = nil -- masih mendekat lewat jalur biasa
			continue
		end
		local bearing = bearings[index]
		local left = Formation.turn(bearing, slots[index])
		local ready = now >= member.ReadyAt - Flank.ApproachSeconds
		local angle = slots[index] + member.Shift
		local radius = entry.Reach * (if ready then Flank.ReachRatio else member.Depth)
		if now < member.AmbushUntil then
			angle = bearing
		elseif math.abs(left) > Flank.Settled then
			angle = bearing + math.clamp(left, -Flank.Arc, Flank.Arc)
			radius = math.max(Flank.Radius, radius)
		end
		member.Goal = Footing.check(entry, Formation.point(foe.Position, angle, radius))
	end
end

-- Jarak, kecepatan, dan arah baru; cenderung menuju sisi yang lebih kosong.
local function roam(member: Member, bearing: number, others: { number }, now: number)
	member.RoamUntil = now + random:NextNumber(Circle.RoamMin, Circle.RoamMax)
	member.Radius = random:NextNumber(Circle.MinRadius, Circle.MaxRadius)
	member.Pace = random:NextNumber(Circle.MinPace, Circle.MaxPace)
	local ahead, behind = math.pi, math.pi
	for _, other in others do
		local turn = Formation.turn(bearing, other)
		if turn > 0 then
			ahead = math.min(ahead, turn)
		elseif turn < 0 then
			behind = math.min(behind, -turn)
		end
	end
	local open = if ahead > behind then 1 else -1
	member.Spin = if random:NextNumber() < Circle.FillGap then open else -open
end

local function isCrowded(entry: Entry, group: { Entry }, point: Vector3): boolean
	for _, other in group do
		if other ~= entry then
			local gap = Flat.distance(other.Position, point)
			-- Yang sudah berdempetan boleh melangkah menjauh.
			if gap < Circle.Crowd and gap < Flat.distance(other.Position, entry.Position) then
				return true
			end
		end
	end
	return false
end

-- Langkah berikutnya: ke arahnya sendiri, atau berbalik bila terhalang dinding, tepi, atau teman.
local function roamStep(foe: Foe, entry: Entry, group: { Entry }, bearing: number, now: number): Vector3?
	local member = entry.Member
	local distance = Flat.distance(entry.Position, foe.Position)
	local wanted = if #group == 1 then Circle.SoloRadius else member.Radius
	local radius = distance + math.clamp(wanted - distance, -Circle.Drift, Circle.Drift)
	local spins = if now >= member.TurnReadyAt then { member.Spin, -member.Spin } else { member.Spin }
	for _, spin in spins do
		for _, lead in Circle.Leads do
			for _, ratio in { 1, Circle.TightRatio } do
				local point = Formation.point(foe.Position, bearing + spin * lead, radius * ratio)
				local spot = if isCrowded(entry, group, point) then nil else Footing.check(entry, point)
				if spot then
					if spin ~= member.Spin then
						member.Spin = spin
						member.TurnReadyAt = now + Circle.TurnSeconds
					end
					return spot
				end
			end
		end
	end
	return nil
end

local function placeCircle(foe: Foe, group: { Entry }, now: number)
	for _, entry in group do
		local member = entry.Member
		if member.State ~= "Circle" then
			continue
		elseif Flat.distance(entry.Position, foe.Position) > SquadConfig.NearRange then
			member.Goal = nil -- masih mendekat
			continue
		end
		local bearing = Formation.bearing(foe.Position, entry.Position)
		if now >= member.RoamUntil then
			local others: { number } = {}
			for _, other in group do
				if other ~= entry then
					table.insert(others, Formation.bearing(foe.Position, other.Position))
				end
			end
			roam(member, bearing, others, now)
		end
		member.Goal = roamStep(foe, entry, group, bearing, now)
	end
end

local function placeRecover(foe: Foe, group: { Entry })
	local mates: { number } = {}
	for _, entry in group do
		if entry.Member.State ~= "Recover" then
			table.insert(mates, Formation.bearing(foe.Position, entry.Position))
		end
	end
	for _, entry in group do
		local member = entry.Member
		if member.State ~= "Recover" then
			continue
		end
		local goal = member.Goal
		if goal and Flat.distance(goal, foe.Position) >= Recover.KeepAway then
			continue
		end
		local angle = Formation.retreat(Formation.bearing(foe.Position, entry.Position), mates, Recover.TurnToMate)
		member.Goal = findSpot(entry, group, foe.Position, angle, { Recover.Radius, Recover.KeepAway })
	end
end

local function publish(member: Member)
	local scores = member.Scores
	member.Key:SetAttribute("SquadState", member.State)
	member.Key:SetAttribute(
		"SquadScores",
		("A%.0f C%.0f R%.0f V%.0f P%.0f"):format(
			scores.Attack or 0,
			scores.Circle or 0,
			scores.Recover or 0,
			scores.Cover or 0,
			member.Pressure * 100
		)
	)
end

function Squad.Step(self: Squad, entries: { Entry }, now: number, wards: { Ward }?)
	local dt = math.clamp(now - self.Time, 0, 1)
	self.Time = now
	local config = SquadConfig
	for _, entry in entries do
		local member = entry.Member
		local since = now - member.HitAt
		-- Baru bergabung: tekanan lamanya sudah turun selama ia tidak diatur.
		local elapsed = if member.State == "Free" then since - config.Pressure.CalmDelay else dt
		member.Pressure = Score.calm(config, member.Pressure, since, elapsed)
	end

	local before: { [Member]: Instance? } = {}
	for _, entry in entries do
		local target = entry.Member.Target
		before[entry.Member] = if target then target.Key else nil
	end
	Targeting.assign(config, entries, now)

	local groups: { [Instance]: { Entry } } = {}
	for _, entry in entries do
		local member = entry.Member
		local target = member.Target
		if not target then
			Squad.leave(member)
			continue
		end
		if before[member] ~= target.Key then
			release(member, now) -- giliran berlaku untuk satu sasaran
			member.Goal = nil
			if member.State == "Attack" then
				setState(member, "Circle", now)
			end
		end
		local group = groups[target.Key]
		if not group then
			group = {}
			groups[target.Key] = group
		end
		table.insert(group, entry)
	end

	for key in self.Fronts do
		if not groups[key] then
			self.Fronts[key] = nil
		end
	end
	for _, group in groups do
		local foe = group[1].Member.Target :: Foe
		local duty = chooseStates(self, foe, group, wards or {}, now)
		placeAttackers(foe, group, now)
		placeCircle(foe, group, now)
		placeRecover(foe, group)
		for member, ward in duty do
			if member.State == "Cover" then
				member.Goal = Formation.between(foe.Position, ward, Cover.StandOff)
			end
		end
	end

	if Workspace:GetAttribute("DevSquadStates") == true then
		for _, entry in entries do
			publish(entry.Member)
		end
	end
end

return Squad
