--!strict
-- Kerja dek (dipakai aksi Order saat AI di kapal), sama untuk semua Role. Urutan: kemudi (bila ada perintah
-- Captain's Wheel), lubang besar, meriam, lubang kecil,
-- isi bekal, lalu berkeliling ke titik-titik dek. Tugas dek baru = 1 modul + 1 baris di `work`.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Deck = require(script.Parent.Parent.Deck)
local Supply = require(script.Parent.Parent.Supply)
local Types = require(script.Parent.Parent.Types)
local Gunnery = require(script.Parent.Gunnery)
local Repair = require(script.Parent.Repair)
local Steer = require(script.Parent.Steer)

local DeckConfig = Config.AICrew.Deck

local random = Random.new()

local DeckWork = {}

-- true bila ada pekerjaan yang sedang diurus.
local function work(crew: Types.Crew): boolean
	return Steer.step(crew)
		or Repair.step(crew, DeckConfig.BigHoleLevel)
		or Gunnery.step(crew)
		or Repair.step(crew, 1)
		or Supply.refill(crew)
end

-- Berhenti sebentar dan menghadap pemain yang mendekat, supaya mudah diberi perintah, makanan, atau dibuka tasnya.
local function attend(crew: Types.Crew, now: number): boolean
	local position = crew.Body.Root.Position
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") and (root.Position - position).Magnitude <= DeckConfig.AttendRadius then
			local since = crew.AttendSince or now
			crew.AttendSince = since
			if now - since > DeckConfig.AttendSeconds then
				return false
			end
			Body.stop(crew.Body)
			Body.face(crew.Body, root.Position)
			return true
		end
	end
	crew.AttendSince = nil
	return false
end

-- Dipanggil saat AI sudah di dek.
function DeckWork.step(crew: Types.Crew)
	if work(crew) then
		crew.RoamPoint = nil
		return
	end
	Crew.release(crew)
	Crew.show(crew, "OnDeck")
	local now = os.clock()
	if attend(crew, now) then
		return
	end
	local point = crew.RoamPoint
	if not point then
		if now >= crew.RoamAt then
			crew.RoamPoint = Deck.random()
		end
	elseif Body.walkDeck(crew.Body, point, DeckConfig.WalkSpeed) then
		crew.RoamPoint = nil
		crew.RoamAt = now + random:NextNumber(DeckConfig.RoamPause.Min, DeckConfig.RoamPause.Max)
	end
end

return DeckWork
