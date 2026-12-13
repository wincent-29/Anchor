--!strict
-- ReturnIntentService: skor 0..100 seberapa besar kemungkinan kru sedang pulang ke Fortress.
-- Alasan pulang (harta, kapal rusak, persediaan menipis, stok penuh) + gerak kapal (haluan & laju mendekat).
-- Bobot & ambang: Config.AggressiveWave.Score. Dipakai AggressiveWaveService.
-- Studio: Attribute Workspace "DevReturnScore" & "DevReturnParts" untuk panel developer (Attribute teks maks. 50 huruf,
-- jadi nama bagiannya disingkat).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewSupplies = require(script.Parent.Parent.Waves.CrewSupplies)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local WaveConfig = Config.AggressiveWave
local ScoreConfig = WaveConfig.Score
local PARTS = {
	{ Name = "Treasure", Short = "Loot" },
	{ Name = "Damage", Short = "Dmg" },
	{ Name = "Shortage", Short = "Low" },
	{ Name = "Storage", Short = "Full" },
	{ Name = "Heading", Short = "Head" },
	{ Name = "Approach", Short = "Near" },
}

local ReturnIntentService = {}

local heading = 0 -- 0..1, sudah diratakan
local approach = 0
local score = 0

local function flat(vector: Vector3): Vector3
	return Vector3.new(vector.X, 0, vector.Z)
end

local function shortage(): number
	local worst = 0
	for resource, enough in ScoreConfig.EnoughSupplies do
		worst = math.max(worst, 1 - math.clamp(CrewSupplies.total(resource) / enough, 0, 1))
	end
	return worst
end

-- Haluan & laju mendekat saat ini (0..1), sebelum diratakan.
local function movement(hull: BasePart): (number, number)
	local toFortress = flat((WorldService:GetFortress().PrimaryPart :: BasePart).Position - hull.Position)
	local velocity = flat(hull.AssemblyLinearVelocity)
	if toFortress.Magnitude < 1 or velocity.Magnitude < ScoreConfig.HeadingMinSpeed then
		return 0, 0
	end
	local direction = toFortress.Unit
	local dot = velocity.Unit:Dot(direction)
	local span = ScoreConfig.HeadingFullDot - ScoreConfig.HeadingMinDot
	local closing = velocity:Dot(direction) / (ShipService:GetStats().MaxSpeed * ScoreConfig.ApproachFullRatio)
	return math.clamp((dot - ScoreConfig.HeadingMinDot) / span, 0, 1), math.clamp(closing, 0, 1)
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
	local values: { [string]: number } = {
		Treasure = math.clamp(CrewSupplies.treasureGold() / ScoreConfig.TreasureFull, 0, 1),
		Damage = math.clamp(lost / ScoreConfig.DamageFull, 0, 1),
		Shortage = shortage(),
		Storage = CrewSupplies.storageRatio(),
		Heading = heading,
		Approach = approach,
	}
	score = 0
	local details: { string } = {}
	for _, part in PARTS do
		local points = values[part.Name] * (ScoreConfig.Weights :: any)[part.Name]
		score += points
		table.insert(details, `{part.Short}{math.round(points)}`)
	end
	if RunService:IsStudio() then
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
