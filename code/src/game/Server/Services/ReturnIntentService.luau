--!strict
-- ReturnIntentService: skor 0..100 seberapa besar kemungkinan kru sedang pulang ke Fortress.
-- Alasan pulang (harta, kapal rusak, persediaan menipis, stok penuh) + gerak kapal (haluan & laju mendekat).
-- Rumus: Waves/ReturnScore. Bobot & ambang: Config.AggressiveWave.Score. Dipakai AggressiveWaveService.
-- Studio: Attribute Workspace "DevReturnScore" & "DevReturnParts" untuk panel developer (Attribute teks maks. 50 huruf,
-- jadi nama bagiannya disingkat).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local DevAccess = require(script.Parent.Parent.DevAccess)
local CrewSupplies = require(script.Parent.Parent.Waves.CrewSupplies)
local ReturnScore = require(script.Parent.Parent.Waves.ReturnScore)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local WaveConfig = Config.AggressiveWave
local ScoreConfig = WaveConfig.Score
local SHORT_NAMES = {
	Treasure = "Loot",
	Damage = "Dmg",
	Shortage = "Low",
	Storage = "Full",
	Heading = "Head",
	Approach = "Near",
}

local ReturnIntentService = {}

local heading = 0 -- 0..1, sudah diratakan
local approach = 0
local score = 0

local function flat(vector: Vector3): Vector3
	return Vector3.new(vector.X, 0, vector.Z)
end

local function supplies(): { [string]: number }
	local amounts: { [string]: number } = {}
	for resource in ScoreConfig.EnoughSupplies do
		amounts[resource] = CrewSupplies.total(resource)
	end
	return amounts
end

-- Haluan & laju mendekat saat ini (0..1), sebelum diratakan.
local function movement(hull: BasePart): (number, number)
	local toFortress = flat((WorldService:GetFortress().PrimaryPart :: BasePart).Position - hull.Position)
	local velocity = flat(hull.AssemblyLinearVelocity)
	if toFortress.Magnitude < 1 or velocity.Magnitude == 0 then
		return 0, 0
	end
	local dot = velocity.Unit:Dot(toFortress.Unit)
	return ReturnScore.movement(velocity.Magnitude, dot, ShipService:GetStats().MaxSpeed, ScoreConfig :: any)
end

local function update(dt: number)
	local ship = ShipService:GetSessionShip()
	local hull = ship and ship.PrimaryPart
	if not hull then
		score = 0
		return
	end
	local rawHeading, rawApproach = movement(hull)
	local blend = 1 - math.exp(-dt / ScoreConfig.SmoothSeconds)
	heading += (rawHeading - heading) * blend
	approach += (rawApproach - approach) * blend

	local health, maxHealth = ShipService:GetHealth()
	local lost = if maxHealth > 0 then 1 - health / maxHealth else 0
	local points: { [string]: number }
	score, points = ReturnScore.calculate({
		TreasureGold = CrewSupplies.treasureGold(),
		HealthLost = lost,
		Supplies = supplies(),
		StorageRatio = CrewSupplies.storageRatio(),
		Heading = heading,
		Approach = approach,
	}, ScoreConfig :: any)
	if DevAccess.isAnyoneAllowed() then
		local details: { string } = {}
		for _, name in ReturnScore.Order do
			table.insert(details, `{SHORT_NAMES[name]}{math.round(points[name])}`)
		end
		Workspace:SetAttribute("DevReturnScore", `{math.round(score)} / {ScoreConfig.Trigger}`)
		Workspace:SetAttribute("DevReturnParts", table.concat(details, " "))
	end
end

function ReturnIntentService:Start()
	while true do
		update(task.wait(WaveConfig.UpdateInterval))
	end
end

function ReturnIntentService:GetScore(): number
	return score
end

return ReturnIntentService
