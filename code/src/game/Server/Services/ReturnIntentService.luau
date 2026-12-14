--!strict
-- ReturnIntentService: skor 0..100 seberapa besar kemungkinan kru sedang pulang ke Fortress.
-- Alasan pulang (harta, persediaan menipis) + meter "menuju Fortress" yang terisi & turun pelan.
-- Ambang harta & persediaan mengikuti ukuran kru (CrewScaling).
-- Rumus: Waves/ReturnScore. Bobot & ambang: Config.AggressiveWave.Score. Dipakai AggressiveWaveService.
-- Studio: Attribute Workspace "DevReturnScore" & "DevReturnParts" untuk panel developer (Attribute teks maks. 50 huruf,
-- jadi nama bagiannya disingkat).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local DevAccess = require(script.Parent.Parent.DevAccess)
local CrewSupplies = require(script.Parent.Parent.Waves.CrewSupplies)
local ReturnScore = require(script.Parent.Parent.Waves.ReturnScore)
local GameSessionService = require(script.Parent.GameSessionService)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local WaveConfig = Config.AggressiveWave
local ScoreConfig = WaveConfig.Score
local SHORT_NAMES = {
	Treasure = "Loot",
	Shortage = "Low",
	Homeward = "Home",
}

local ReturnIntentService = {}

local homeward = 0 -- meter "menuju Fortress" 0..1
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

-- Seberapa jelas kapal sedang pulang saat ini (0..1).
local function homewardPull(hull: BasePart): number
	local toFortress = flat((WorldService:GetFortress().PrimaryPart :: BasePart).Position - hull.Position)
	local bow = flat(hull.CFrame.LookVector)
	if toFortress.Magnitude < 1 or bow.Magnitude == 0 then
		return 0
	end
	local direction = toFortress.Unit
	local closingSpeed = flat(hull.AssemblyLinearVelocity):Dot(direction)
	return ReturnScore.homewardPull(
		bow.Unit:Dot(direction),
		closingSpeed,
		ShipService:GetStats().MaxSpeed,
		ScoreConfig :: any
	)
end

local function update(dt: number)
	local ship = ShipService:GetSessionShip()
	local hull = ship and ship.PrimaryPart
	if not hull then
		score = 0
		return
	end
	homeward = ReturnScore.advance(homeward, homewardPull(hull), dt, ScoreConfig :: any)

	local points: { [string]: number }
	score, points = ReturnScore.calculate({
		TreasureGold = CrewSupplies.treasureGold(),
		Supplies = supplies(),
		Homeward = homeward,
	}, CrewScaling.waveScore(ScoreConfig, GameSessionService:GetCrewSize(), Config.CrewScaling))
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

-- Perjalanan pulang batal (kapal tenggelam): meter mulai lagi dari 0.
function ReturnIntentService:Reset()
	homeward, score = 0, 0
end

return ReturnIntentService
