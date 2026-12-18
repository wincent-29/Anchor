--!strict
-- Alat bantu bersama untuk semua aksi kru AI: menuju tempat, pekerjaan berdurasi, klaim sasaran, ucapan. Tas: modul Bag.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Body = require(script.Parent.Body)
local Deck = require(script.Parent.Deck)
local Places = require(script.Parent.Places)
local Types = require(script.Parent.Types)

local CrewConfig = Config.AICrew
local Transit = CrewConfig.Transit

local SAY_COOLDOWN = 4 -- dtk sebelum ucapan yang sama diulang

local Crew = {}

local claims: { [any]: Types.Crew } = {}

-- ===== Perjalanan =====

-- Naik ke kapal. true bila sudah di dek.
function Crew.board(crew: Types.Crew): boolean
	local body = crew.Body
	if body.Mode == "Ship" then
		return true
	end
	local hull = Deck.hull()
	if body.Mode == "Land" and hull then
		-- Lari mendekat dulu; cukup dekat atau sudah di tepi pulau = menyeberang.
		if Body.walkLand(body, hull.Position, Transit.BoardDistance, CrewConfig.Stats.WalkSpeed) then
			Body.transitToShip(body)
		end
	end
	return false
end

-- Menuju `position` (dek kapal atau daratan), menyeberang bila perlu. true bila sudah sedekat `stopDistance`.
-- Sasaran di laut tidak bisa dicapai (false, AI diam).
function Crew.travel(crew: Types.Crew, position: Vector3, stopDistance: number): boolean
	local body = crew.Body
	local place = Places.at(position)
	if body.Mode == "Transit" or not place then
		return false
	end
	local ground = place.Ground
	if not ground then
		local hull = Deck.hull()
		if not hull or not Crew.board(crew) then
			return false
		end
		if (position - body.Root.Position).Magnitude <= stopDistance then
			Body.stop(body)
			return true
		end
		return Body.walkDeck(body, hull.CFrame:PointToObjectSpace(position), CrewConfig.Stats.WalkSpeed)
	end
	if body.Mode == "Ship" or body.Ground ~= ground then
		local back = body.Root.Position - position
		local side = Vector3.new(back.X, 0, back.Z)
		local offset = if side.Magnitude > 0.1 then side.Unit * Transit.LandingOffset else Vector3.zero
		Body.transitToLand(body, ground, position + offset)
		return false
	end
	return Body.walkLand(body, position, stopDistance, CrewConfig.Stats.WalkSpeed)
end

-- ===== Pekerjaan berdurasi & klaim =====

-- Kerjakan `key` selama `seconds`; true tepat saat selesai. Ganti sasaran = mulai dari awal.
function Crew.work(crew: Types.Crew, key: any, seconds: number): boolean
	local now = os.clock()
	local work = crew.Work
	if not work or work.Key ~= key then
		crew.Work = { Key = key, EndsAt = now + seconds }
		return false
	end
	if now < work.EndsAt then
		return false
	end
	crew.Work = nil
	return true
end

-- Satu sasaran hanya dikerjakan satu AI.
function Crew.isFree(crew: Types.Crew, key: any): boolean
	return claims[key] == nil or claims[key] == crew
end

function Crew.holds(crew: Types.Crew, key: any): boolean
	return claims[key] == crew
end

-- Klaim `key`; klaim lama milik AI ini dilepas. false bila sudah milik AI lain.
function Crew.claim(crew: Types.Crew, key: any): boolean
	if not Crew.isFree(crew, key) then
		return false
	end
	for other, owner in claims do
		if owner == crew and other ~= key then
			claims[other] = nil
		end
	end
	claims[key] = crew
	return true
end

-- Lepas semua klaim & pekerjaan (berganti aksi, tumbang, dihapus).
function Crew.release(crew: Types.Crew)
	crew.Work = nil
	for key, owner in claims do
		if owner == crew then
			claims[key] = nil
		end
	end
end

-- ===== Tampilan =====

-- `key` = kunci Text.CrewAi.Status di klien.
function Crew.show(crew: Types.Crew, key: string)
	crew.Status:SetAttribute("Status", key)
end

-- `key` = kunci Text.CrewAi.Say di klien. `cooldown` = dtk sebelum ucapan yang sama boleh diulang.
function Crew.say(crew: Types.Crew, key: string, cooldown: number?)
	local now = os.clock()
	local previous = crew.SaidAt[key]
	if previous and now - previous < (cooldown or SAY_COOLDOWN) then
		return
	end
	crew.SaidAt[key] = now
	crew.Status:SetAttribute("Say", key)
	crew.Status:SetAttribute("SayCount", ((crew.Status:GetAttribute("SayCount") or 0) :: number) + 1)
end

function Crew.setOrder(crew: Types.Crew, order: Types.Order)
	crew.Order = order
	crew.Delivering = false
	crew.Status:SetAttribute("Order", order)
end

return Crew
