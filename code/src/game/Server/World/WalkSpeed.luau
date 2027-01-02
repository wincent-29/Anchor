--!strict
-- Kecepatan pemain sebelum lari: ditulis ke Attribute BaseSpeed, lalu SprintSimulation mengubahnya menjadi
-- Humanoid.WalkSpeed di dalam simulasi (jangan menulis WalkSpeed langsung). Tiap sistem hanya mengatur bagiannya, jadi urutan mulai & selesainya
-- bebas (membawa peti, lalu tumbang, lalu kecepatannya diganti dari panel DEV).
--   WalkSpeed.start(humanoid)                     karakter baru: mulai dari kecepatan bawaan
--   WalkSpeed.setBase(humanoid, 16)               kecepatan dasar
--   WalkSpeed.setFactor(humanoid, "Carry", 0.7)   pengali; nil = hapus
--   WalkSpeed.setFixed(humanoid, 4)               kecepatan paksa (tumbang), mengabaikan pengali; nil = hapus

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

type Record = { Base: number, Factors: { [string]: number }, Fixed: number? }

local WalkSpeed = {}

local records: { [Humanoid]: Record } = {}

local function recordOf(humanoid: Humanoid): Record
	local record = records[humanoid]
	if not record then
		record = { Base = Config.Movement.WalkSpeed, Factors = {}, Fixed = nil }
		records[humanoid] = record
		humanoid.Destroying:Once(function()
			records[humanoid] = nil
		end)
	end
	return record
end

local function apply(humanoid: Humanoid, record: Record)
	local speed = record.Base
	for _, factor in record.Factors do
		speed *= factor
	end
	humanoid:SetAttribute("BaseSpeed", record.Fixed or speed)
end

function WalkSpeed.start(humanoid: Humanoid)
	apply(humanoid, recordOf(humanoid))
end

function WalkSpeed.setBase(humanoid: Humanoid, speed: number)
	local record = recordOf(humanoid)
	record.Base = speed
	apply(humanoid, record)
end

function WalkSpeed.setFactor(humanoid: Humanoid, source: string, factor: number?)
	local record = recordOf(humanoid)
	record.Factors[source] = factor
	apply(humanoid, record)
end

function WalkSpeed.setFixed(humanoid: Humanoid, speed: number?)
	local record = recordOf(humanoid)
	record.Fixed = speed
	apply(humanoid, record)
end

return WalkSpeed
