--!strict
-- FinalSiegeService: Global Timer & gelombang Final Siege (armada Skeleton & Drowned + pasukan darat ke Fortress).
-- Final Boss belum dibuat; kemenangan diraih dengan menumpas seluruh gelombang, kalah bila HP Fortress menyentuh 0.
-- Kontrak Attribute Workspace:
--   "GlobalTimer" (detik tersisa), "FinalBeaconLit" (boolean),
--   "SiegePhase" ("Idle"|"Warning"|"Active"|"Intermission"|"Victory"|"Defeat"),
--   "SiegeWave", "SiegeTotalWaves", "SiegeWaveName", "SiegeShipsLeft", "SiegeLandLeft", "SiegeWeakened".
-- Kontrak Tag: "SiegeEnemy" pada model kapal & musuh darat milik Final Siege (untuk highlight klien).
-- Pesan: GameNotify { Type = "FinalSiege", Event = ..., Wave?, Total?, Name?, Weakened? }.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local FinalSiegeTypes = require(ReplicatedStorage.Shared.Config.FinalSiegeConfig)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Net = require(ReplicatedStorage.Shared.Net)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local AggressiveWaveService = require(script.Parent.AggressiveWaveService)
local BeaconService = require(script.Parent.BeaconService)
local EnemyService = require(script.Parent.EnemyService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local FortressService = require(script.Parent.FortressService)
local GameSessionService = require(script.Parent.GameSessionService)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local SiegeConfig = Config.FinalSiege
local ShipSpawnConfig = SiegeConfig.ShipSpawn
local LandSpawnConfig = SiegeConfig.LandSpawn

export type Phase = "Idle" | "Warning" | "Active" | "Intermission" | "Victory" | "Defeat"

local SIEGE_TAG = "SiegeEnemy"
local HOLD_KEY = "FinalSiege"

local FinalSiegeService = {}
FinalSiegeService.Tag = SIEGE_TAG

local random = Random.new()
local phase: Phase = "Idle"
local generation = 0 -- naik tiap Reset / gelombang baru agar task pendaratan lama batal
local timerEnd = 0 -- os.clock() saat Global Timer habis
local phaseEnds = 0 -- os.clock() untuk Warning / Intermission
local finalBeaconLit = false
local weakened = false
local waveIndex = 0
local totalWaves = 0
local ships: { ShipBrain.Ship } = {}
local landEnemies: { Model } = {}
local pendingLand = 0 -- musuh darat yang masih antre mendarat di gelombang ini

local flat = Flat.vector

local function getMode(): string
	return GameSessionService:GetMode() or "Easy"
end

local function getWaves(): { FinalSiegeTypes.WaveSpec }
	return SiegeConfig.Modes[getMode()] or SiegeConfig.Modes.Easy
end

local function notify(event: string, extra: { [string]: any }?)
	local payload: { [string]: any } = {
		Type = "FinalSiege",
		Event = event,
		Wave = waveIndex,
		Total = totalWaves,
		Weakened = weakened,
	}
	if extra then
		for key, value in extra do
			payload[key] = value
		end
	end
	Net.event("GameNotify"):FireAllClients(payload)
end

local function setPhase(newPhase: Phase, seconds: number?)
	phase = newPhase
	phaseEnds = if seconds then os.clock() + seconds else 0
	Workspace:SetAttribute("SiegePhase", newPhase)
end

local function publishCounts()
	Workspace:SetAttribute("SiegeShipsLeft", #ships)
	Workspace:SetAttribute("SiegeLandLeft", #landEnemies + pendingLand)
end

local function clearUnits()
	for _, ship in ships do
		if not ship.Dead and ship.Model.Parent then
			EnemyShipService:Remove(ship)
		end
	end
	table.clear(ships)
	for _, model in landEnemies do
		if model.Parent then
			EnemyService:Remove(model)
		end
	end
	table.clear(landEnemies)
	pendingLand = 0
	publishCounts()
end

-- ===== Kemunculan armada kapal =====

local function spacedOut(point: Vector3, taken: { Vector3 }): boolean
	for _, other in taken do
		if (point - other).Magnitude < ShipSpawnConfig.ShipSpacing then
			return false
		end
	end
	return true
end

-- Titik laut bersih mengelilingi Fortress untuk armada Skeleton & Drowned.
local function pickShipPoints(shipIds: { string }): { Vector3 }
	local center = flat((WorldService:GetFortress().PrimaryPart :: BasePart).Position)
	local startAngle = random:NextNumber(0, 2 * math.pi)
	local angleCount = ShipSpawnConfig.AngleCount
	local points: { Vector3 } = {}
	for _, shipId in shipIds do
		local chosen: Vector3? = nil
		for _, distance in ShipSpawnConfig.Distances do
			for stepIndex = 0, angleCount - 1 do
				local angle = startAngle + (2 * math.pi * stepIndex / angleCount) + random:NextNumber(-0.12, 0.12)
				local candidate = center + Vector3.new(math.cos(angle), 0, math.sin(angle)) * distance
				if EnemyShipService:IsSeaClear(candidate, shipId) and spacedOut(candidate, points) then
					chosen = candidate
					break
				end
			end
			if chosen then
				break
			end
		end
		if chosen then
			table.insert(points, chosen)
		end
	end
	return points
end

local function expandGroups(groups: { FinalSiegeTypes.Group }): { string }
	local list: { string } = {}
	for _, group in groups do
		for _ = 1, group.Count do
			table.insert(list, group.Id)
		end
	end
	return list
end

local function shuffle<T>(list: { T })
	for index = #list, 2, -1 do
		local swap = random:NextInteger(1, index)
		list[index], list[swap] = list[swap], list[index]
	end
end

local function spawnFleet(wave: FinalSiegeTypes.WaveSpec, healthScale: number, damageScale: number)
	local shipIds = expandGroups(wave.Ships)
	shuffle(shipIds)
	local center = flat((WorldService:GetFortress().PrimaryPart :: BasePart).Position)
	local crewMultiplier = CrewScaling.enemyHealth(GameSessionService:GetCrewSize(), Config.CrewScaling)
	local points = pickShipPoints(shipIds)
	for index, point in points do
		local shipId = shipIds[index]
		local definition = Config.Enemies.Ships[shipId]
		if not definition then
			continue
		end
		local maxHealth = math.max(1, math.round(definition.Health * healthScale * crewMultiplier))
		local ship = EnemyShipService:SpawnRaider(shipId, point, center, maxHealth, damageScale)
		ship.TargetFortress = true
		CollectionService:AddTag(ship.Model, SIEGE_TAG)
		table.insert(ships, ship)
	end
end

-- ===== Pendaratan pasukan darat di pantai Fortress =====

local function pickSides(count: number): { number }
	local all = { 0, 1, 2, 3 }
	shuffle(all)
	local chosen: { number } = {}
	for index = 1, math.clamp(count, 1, 4) do
		table.insert(chosen, all[index])
	end
	return chosen
end

local function spawnLandAssault(wave: FinalSiegeTypes.WaveSpec, gen: number, healthScale: number, damageScale: number)
	local ids = expandGroups(wave.Land)
	if #ids == 0 then
		return
	end
	shuffle(ids)
	pendingLand = #ids
	publishCounts()

	task.spawn(function()
		if wave.LandDelay > 0 then
			task.wait(wave.LandDelay)
		end
		if gen ~= generation or phase ~= "Active" then
			return
		end
		notify("Landfall", { Name = wave.Name })

		local fortress = WorldService:GetFortress()
		local top = WorldService:GetFortressTop()
		local sides = pickSides(wave.LandSides)
		local perSideCount: { [number]: number } = {}

		for index, enemyId in ids do
			if gen ~= generation or phase ~= "Active" then
				return
			end
			local side = sides[((index - 1) % #sides) + 1]
			local slot = perSideCount[side] or 0
			perSideCount[side] = slot + 1

			local col = slot % LandSpawnConfig.PerRow
			local row = slot // LandSpawnConfig.PerRow
			local offsetX = (col - (LandSpawnConfig.PerRow - 1) / 2) * LandSpawnConfig.Spread
			local distance = LandSpawnConfig.Distance + row * LandSpawnConfig.RowSpacing
			local cframe = top * CFrame.Angles(0, side * math.pi / 2, 0) * CFrame.new(offsetX, 0, -distance)

			local model = EnemyService:Spawn(enemyId, cframe, fortress, {
				OneTime = true,
				Hunt = true,
				HealthScale = healthScale,
				DamageScale = damageScale,
			})
			pendingLand = math.max(0, pendingLand - 1)
			if model then
				CollectionService:AddTag(model, SIEGE_TAG)
				table.insert(landEnemies, model)
			end
			publishCounts()

			if index < #ids and LandSpawnConfig.StaggerSeconds > 0 then
				task.wait(LandSpawnConfig.StaggerSeconds)
			end
		end
	end)
end

-- ===== Alur gelombang =====

local function launchWave(index: number)
	local waves = getWaves()
	local wave = waves[index]
	if not wave then
		return
	end
	generation += 1
	local gen = generation
	waveIndex = index
	totalWaves = #waves
	Workspace:SetAttribute("SiegeWave", waveIndex)
	Workspace:SetAttribute("SiegeTotalWaves", totalWaves)
	Workspace:SetAttribute("SiegeWaveName", wave.Name)

	local healthScale = if weakened then SiegeConfig.FinalBeaconWeakening.HealthScale else 1
	local damageScale = if weakened then SiegeConfig.FinalBeaconWeakening.DamageScale else 1

	setPhase("Active")
	spawnFleet(wave, healthScale, damageScale)
	spawnLandAssault(wave, gen, healthScale, damageScale)
	publishCounts()
	notify("WaveStart", { Name = wave.Name })
	print(
		`[FinalSiege] Wave {waveIndex}/{totalWaves} "{wave.Name}": {#ships} kapal, {pendingLand} darat (weakened={weakened})`
	)
end

local function endSiege(result: "Victory" | "Defeat")
	generation += 1
	FortressService:SetCanDestroy(false)
	AggressiveWaveService:Hold(HOLD_KEY, false)
	if result == "Defeat" then
		clearUnits()
	else
		pendingLand = 0
		publishCounts()
	end
	setPhase(result)
	notify(result)
	print(`[FinalSiege] Selesai: {result}`)
end

local function pruneDead()
	for index = #ships, 1, -1 do
		local ship = ships[index]
		if ship.Dead or not ship.Model.Parent then
			table.remove(ships, index)
		end
	end
	for index = #landEnemies, 1, -1 do
		local model = landEnemies[index]
		if not model.Parent or model:GetAttribute("Dead") == true then
			table.remove(landEnemies, index)
		end
	end
	publishCounts()
end

local function beginSiege(forceWeakened: boolean?)
	if phase ~= "Idle" then
		return
	end
	weakened = if forceWeakened ~= nil then forceWeakened else finalBeaconLit
	totalWaves = #getWaves()
	waveIndex = 0
	Workspace:SetAttribute("GlobalTimer", 0)
	Workspace:SetAttribute("SiegeWeakened", weakened)
	Workspace:SetAttribute("SiegeTotalWaves", totalWaves)
	Workspace:SetAttribute("SiegeWave", 0)
	Workspace:SetAttribute("SiegeWaveName", "")

	-- Tahan & hentikan Aggressive Wave biasa agar tidak bertabrakan dengan armada The Fog.
	AggressiveWaveService:Hold(HOLD_KEY, true)
	AggressiveWaveService:Reset()
	FortressService:SetCanDestroy(true)

	setPhase("Warning", SiegeConfig.WarningSeconds)
	notify("Warning")
	print(`[FinalSiege] Peringatan dimulai ({SiegeConfig.WarningSeconds} dtk), weakened={weakened}`)
end

local function resetTimer()
	local modeData = Config.Modes.Modes[getMode()] or Config.Modes.Modes.Easy
	timerEnd = os.clock() + modeData.GlobalTimerMinutes * 60
	Workspace:SetAttribute("GlobalTimer", math.ceil(timerEnd - os.clock()))
end

local function step()
	local now = os.clock()
	if phase == "Idle" then
		local left = math.max(0, math.ceil(timerEnd - now))
		if Workspace:GetAttribute("GlobalTimer") ~= left then
			Workspace:SetAttribute("GlobalTimer", left)
		end
		if left <= 0 and timerEnd > 0 then
			beginSiege()
		end
	elseif phase == "Warning" then
		if now >= phaseEnds then
			launchWave(1)
		end
	elseif phase == "Active" then
		pruneDead()
		if #ships == 0 and #landEnemies == 0 and pendingLand == 0 then
			if waveIndex >= totalWaves then
				endSiege("Victory")
			else
				notify("WaveCleared")
				setPhase("Intermission", SiegeConfig.WaveDelaySeconds)
			end
		end
	elseif phase == "Intermission" then
		if now >= phaseEnds then
			launchWave(waveIndex + 1)
		end
	end
end

-- ===== API Publik & Alat Uji (DevService) =====

function FinalSiegeService:GetPhase(): Phase
	return phase
end

-- Mulai Final Siege sekarang. false bila sudah berjalan atau sudah selesai (pakai Reset dulu).
function FinalSiegeService:StartSiege(forceWeakened: boolean?): boolean
	if phase ~= "Idle" then
		return false
	end
	beginSiege(forceWeakened)
	return true
end

-- Lompat ke gelombang berikutnya (atau langsung menang bila sudah di gelombang terakhir).
function FinalSiegeService:NextWave(): boolean
	if phase == "Warning" then
		launchWave(1)
		return true
	elseif phase == "Intermission" then
		launchWave(waveIndex + 1)
		return true
	elseif phase == "Active" then
		generation += 1
		clearUnits()
		if waveIndex >= totalWaves then
			endSiege("Victory")
		else
			launchWave(waveIndex + 1)
		end
		return true
	end
	return false
end

-- Set sisa Global Timer (detik) saat fase Idle.
function FinalSiegeService:SetTimer(seconds: number): boolean
	if phase ~= "Idle" then
		return false
	end
	timerEnd = os.clock() + math.max(1, seconds)
	Workspace:SetAttribute("GlobalTimer", math.ceil(timerEnd - os.clock()))
	return true
end

-- Hentikan Final Siege, bersihkan semua musuhnya, dan ulang Global Timer.
function FinalSiegeService:Reset()
	generation += 1
	clearUnits()
	FortressService:SetCanDestroy(false)
	AggressiveWaveService:Hold(HOLD_KEY, false)
	waveIndex = 0
	totalWaves = #getWaves()
	weakened = false
	Workspace:SetAttribute("SiegeWave", 0)
	Workspace:SetAttribute("SiegeTotalWaves", totalWaves)
	Workspace:SetAttribute("SiegeWaveName", "")
	Workspace:SetAttribute("SiegeWeakened", false)
	setPhase("Idle")
	resetTimer()
end

function FinalSiegeService:Init()
	Workspace:SetAttribute("SiegePhase", "Idle")
	Workspace:SetAttribute("SiegeWave", 0)
	Workspace:SetAttribute("SiegeTotalWaves", 0)
	Workspace:SetAttribute("SiegeWaveName", "")
	Workspace:SetAttribute("SiegeShipsLeft", 0)
	Workspace:SetAttribute("SiegeLandLeft", 0)
	Workspace:SetAttribute("SiegeWeakened", false)
	Workspace:SetAttribute("FinalBeaconLit", false)
	Workspace:SetAttribute("GlobalTimer", 0)
end

function FinalSiegeService:Start()
	ShipService:WaitForShip()
	resetTimer()

	BeaconService.Lit:Connect(function(beacon: BasePart)
		if beacon:GetAttribute("IsFinal") == true and not finalBeaconLit then
			finalBeaconLit = true
			Workspace:SetAttribute("FinalBeaconLit", true)
			notify("FinalBeaconLit")
			print("[FinalSiege] Beacon Final Island menyala: armada Final Siege melemah")
		end
	end)

	FortressService.Destroyed:Connect(function()
		if phase == "Warning" or phase == "Active" or phase == "Intermission" then
			endSiege("Defeat")
		end
	end)

	while true do
		Safe.call("FinalSiege", step)
		task.wait(SiegeConfig.UpdateInterval)
	end
end

return FinalSiegeService
