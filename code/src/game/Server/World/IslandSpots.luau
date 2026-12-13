--!strict
-- Titik acak di permukaan pulau greybox agar benda (container, batu, peta, tanda X) tidak bertumpuk.
-- Semua sistem memakai daftar titik terpakai yang SAMA per pulau.
-- Saat prefab pulau final ada, titik tetap di prefab bisa menggantikan pemilihan acak di modul ini saja.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local ContainerConfig = Config.Resources.Container

local MAX_TRIES = 60
local FLAT = Vector3.new(1, 0, 1)

local IslandSpots = {}

local random = Random.new()
local used: { [Model]: { Vector3 } } = {}

local function usedSpots(island: Model): { Vector3 }
	local existing = used[island]
	if existing then
		return existing
	end
	local list: { Vector3 } = {}
	used[island] = list
	local beacon = island:FindFirstChild("Beacon")
	if beacon and beacon:IsA("BasePart") then
		table.insert(list, beacon.Position * FLAT)
	end
	return list
end

-- CFrame di permukaan tanah (Y = puncak "Ground") dengan rotasi acak.
-- `awayFrom` + `minDistance`: jarak minimum tambahan dari satu titik (mis. X jauh dari item peta).
function IslandSpots.take(island: Model, awayFrom: Vector3?, minDistance: number?): CFrame
	local ground = island.PrimaryPart :: BasePart
	local halfX = ground.Size.X / 2 - ContainerConfig.EdgeMargin
	local halfZ = ground.Size.Z / 2 - ContainerConfig.EdgeMargin
	local list = usedSpots(island)

	local best = ground.Position
	local bestScore = -math.huge
	for _ = 1, MAX_TRIES do
		local x, z = random:NextNumber(-halfX, halfX), random:NextNumber(-halfZ, halfZ)
		local position = ground.CFrame:PointToWorldSpace(Vector3.new(x, ground.Size.Y / 2, z))
		local flat = position * FLAT
		-- Skor = ruang tersisa dari syarat paling ketat; >= 0 berarti semua syarat terpenuhi.
		local score = math.huge
		for _, other in list do
			score = math.min(score, (other - flat).Magnitude - ContainerConfig.Spacing)
		end
		if awayFrom and minDistance then
			score = math.min(score, (awayFrom * FLAT - flat).Magnitude - minDistance)
		end
		if score > bestScore then
			best, bestScore = position, score
		end
		if score >= 0 then
			break
		end
	end

	table.insert(list, best * FLAT)
	return CFrame.new(best) * CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
end

return IslandSpots
