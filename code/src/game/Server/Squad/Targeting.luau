--!strict
-- Hitungan murni: membagi sasaran, supaya setiap sasaran mendapat lawan dulu sebelum ada yang dikeroyok.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Types = require(script.Parent.Types)

local Targeting = {}

-- Sasaran yang tidak punya teman di dekatnya.
local function findAlone(foes: { [Instance]: Types.Foe }, radius: number): { [Instance]: boolean }
	local alone: { [Instance]: boolean } = {}
	for key, foe in foes do
		alone[key] = true
		for otherKey, other in foes do
			if otherKey ~= key and Flat.distance(foe.Position, other.Position) <= radius then
				alone[key] = false
				break
			end
		end
	end
	return alone
end

function Targeting.score(
	config: any,
	distance: number,
	mates: number,
	hitMe: boolean,
	alone: boolean,
	keep: boolean
): number
	local weights = config.Target
	return -distance
		+ (if mates == 0 then weights.Unattended else weights.Mate * mates)
		+ (if hitMe then weights.HitMe else 0)
		+ (if alone then weights.Alone else 0)
		+ (if keep then weights.Keep else 0)
end

-- Mengisi Member.Target semua `entries`. Yang sedang mengayun tetap pada sasarannya.
function Targeting.assign(config: any, entries: { Types.Entry }, now: number)
	local foes: { [Instance]: Types.Foe } = {}
	local counts: { [Instance]: number } = {}
	for _, entry in entries do
		local member = entry.Member
		local current: Types.Foe? = nil
		for _, foe in entry.Foes do
			foes[foe.Key] = foe
			if member.Target and member.Target.Key == foe.Key then
				current = foe
			end
		end
		member.Target = current -- posisi terbaru; hilang bila tidak boleh dikejar lagi
		if current then
			counts[current.Key] = (counts[current.Key] or 0) + 1
		end
	end
	local alone = findAlone(foes, config.Target.AloneRadius)

	for _, entry in entries do
		local member = entry.Member
		local current = member.Target
		if member.Busy and current then
			continue
		end
		local best: Types.Foe? = nil
		local bestScore = -math.huge
		for _, foe in entry.Foes do
			local keep = current ~= nil and current.Key == foe.Key
			local score = Targeting.score(
				config,
				Flat.distance(entry.Position, foe.Position),
				(counts[foe.Key] or 0) - (if keep then 1 else 0),
				member.HitBy == foe.Key and now - member.HitAt <= config.Target.HitMeSeconds,
				alone[foe.Key],
				keep
			)
			if score > bestScore then
				best, bestScore = foe, score
			end
		end
		if best ~= current then
			if current then
				counts[current.Key] -= 1
			end
			if best then
				counts[best.Key] = (counts[best.Key] or 0) + 1
			end
			member.Target = best
		end
	end
end

return Targeting
