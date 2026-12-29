--!strict
-- Otak kelompok: memberi tiap AI sasaran, state dengan skor tertinggi, giliran menyerang, dan tempat berdiri.
-- Gerak & pukulannya tetap dikerjakan pemilik AI (LandBrain, CrewAi/Duel). Kelompok = semua yang mengincar sasaran sama.
--   local squad = Squad.new(side)   -- Config.Squad.Modes.<mode> atau Config.Squad.Team
--   tiap putaran: squad:Step(entries, now) lalu baca member.State / Target / Goal
--   sebelum mengayun: squad:Strike(member, position, windup, now); setelah ayunan selesai: Squad.finished(member)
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

export type Member = Types.Member
export type Foe = Types.Foe
export type Entry = Types.Entry
export type Ward = Types.Ward

type Front = { -- keadaan per sasaran
	LandsAt: number, -- pukulan terakhir mendarat
	BehindAt: number,
	SaidAt: number,
	AskedAt: number,
	Spin: number, -- arah bergeser: 1 atau -1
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
		GoalUntil = 0,
		Radius = random:NextNumber(Circle.MinRadius, Circle.MaxRadius),
		Token = false,
		TokenAt = 0,
		InReachAt = 0,
		Swings = 0,
		MaxSwings = 1,
		Busy = false,
		WaitSince = 0,
		RestUntil = 0,
		RecoverReadyAt = 0,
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

local function grant(member: Member, side: SquadTypes.Side, now: number)
	member.Token = true
	member.TokenAt = now
	member.InReachAt = now
	member.Swings = 0
	member.MaxSwings = random:NextInteger(side.MinSwings, side.MaxSwings)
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

function Squad.finished(member: Member)
	member.Busy = false
	member.Swings += 1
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
			LandsAt = 0,
			BehindAt = 0,
			SaidAt = 0,
			AskedAt = 0,
			Spin = if random:NextInteger(0, 1) == 0 then 1 else -1,
		}
		self.Fronts[key] = front
	end
	return front
end

-- Boleh mulai mengayun sekarang? Hasilnya lama ancang-ancang (dari belakang sasaran lebih lama), nil = tunggu.
function Squad.Strike(self: Squad, member: Member, position: Vector3, windup: number, now: number): number?
	local foe = member.Target
	if not foe or not member.Token then
		return nil
	end
	local front = frontOf(self, foe.Key)
	local offset = Flat.vector(position - foe.Position)
	local look = foe.Look
	local behind = look ~= nil and offset.Magnitude > 0.1 and look:Dot(offset.Unit) < SquadConfig.Behind.Dot
	if behind then
		windup *= SquadConfig.Behind.WindupScale
	end
	local lands = now + windup
	if lands - front.LandsAt < self.Side.StrikeGap then
		return nil
	end
	if behind then
		if lands - front.BehindAt < SquadConfig.Behind.Gap then
			return nil
		end
		front.BehindAt = lands
	end
	front.LandsAt = lands
	member.Busy = true
	return windup
end

type Duty = { [Member]: Vector3 } -- yang ditutup

-- Yang paling dekat dengan `ward` di antara `group`; yang belum memegang giliran didahulukan.
local function pickCover(group: { Entry }, ward: Vector3, exclude: any, duty: Duty): Entry?
	local best: Entry? = nil
	local bestScore = math.huge
	for _, entry in group do
		local member = entry.Member
		if member.State ~= "Recover" and not member.Busy and member.Key ~= exclude and not duty[member] then
			local score = Flat.distance(entry.Position, ward) + (if member.Token then Cover.ChaseRange else 0)
			if score < bestScore then
				best, bestScore = entry, score
			end
		end
	end
	return best
end

local function coverDuties(foe: Foe, group: { Entry }, wards: { Ward }): Duty
	local duty: Duty = {}
	local function guard(key: any, position: Vector3, radius: number)
		if Flat.distance(foe.Position, position) <= radius then
			local entry = pickCover(group, position, key, duty)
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
	if member.Swings >= member.MaxSwings or now - member.TokenAt > Turn.HoldSeconds then
		release(member, now)
		member.RestUntil = now + Turn.RestSeconds
	elseif now - member.InReachAt > Turn.ReachSeconds then
		release(member, now)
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
	local maxRecover = math.floor(#group * Recover.MaxRatio)
	local duty = coverDuties(foe, group, wards)

	local function situationOf(entry: Entry, canAttack: boolean, attackers: { number }): Score.Situation
		local member = entry.Member
		local canRecover = if member.State == "Recover"
			then now - member.StateAt < Recover.MaxSeconds and #group > 1
			else recovering < maxRecover and now >= member.RecoverReadyAt and not member.Busy
		return {
			Pressure = member.Pressure,
			Wait = math.clamp((now - member.WaitSince) / Turn.WaitFullSeconds, 0, 1),
			Flank = Formation.flank(Formation.bearing(foe.Position, entry.Position), attackers),
			CanAttack = canAttack,
			CanRecover = canRecover,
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
		grant(member, self.Side, now)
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

local function placeCircle(foe: Foe, group: { Entry }, front: Front, now: number)
	local waiting: { Entry } = {}
	local bearings: { number } = {}
	for _, entry in group do
		if entry.Member.State == "Circle" then
			table.insert(waiting, entry)
			table.insert(bearings, Formation.bearing(foe.Position, entry.Position))
		end
	end
	if #waiting == 0 then
		return
	end
	local slots = Formation.slots(bearings)
	for index, entry in waiting do
		local member = entry.Member
		local radius = if #group == 1 then Circle.SoloRadius else member.Radius
		local goal = member.Goal
		local settled = goal ~= nil and math.abs(Flat.distance(goal, foe.Position) - radius) <= Circle.Slack
		if (settled or goal == nil) and now < member.GoalUntil then
			continue -- diam di tempat; yang tidak menemukan tempat juga menunggu sebelum mencari lagi
		end
		member.GoalUntil = now + random:NextNumber(Circle.StayMin, Circle.StayMax)
		if Flat.distance(entry.Position, foe.Position) > SquadConfig.NearRange then
			member.Goal = nil
			member.GoalUntil = 0 -- masih mendekat
			continue
		end
		local angle = slots[index] + front.Spin * Circle.Sidestep
		member.Goal = findSpot(entry, group, foe.Position, angle, { radius, radius * Circle.TightRatio })
		if not member.Goal then
			front.Spin = -front.Spin
		end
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
			member.Goal, member.GoalUntil = nil, 0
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
	for key, group in groups do
		local foe = group[1].Member.Target :: Foe
		local duty = chooseStates(self, foe, group, wards or {}, now)
		placeCircle(foe, group, frontOf(self, key), now)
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
