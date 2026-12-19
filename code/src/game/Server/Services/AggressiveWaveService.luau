--!strict
-- AggressiveWaveService: alur Aggressive Wave. Angka: Config.AggressiveWave.
--   Safe (tanpa wave, sejak awal sesi) -> Rolling (diundi berkala) -> Incoming -> Active -> Safe
-- * Undian yang jatuh tempo ditahan sampai semua pemain dekat kapal & kapal di luar Layer 1. Rumus: Waves/WaveChance.
-- * Kekuatan diputuskan sekali saat terpicu (Waves/WaveStrength).
-- * Kapal pemain masuk Layer 1: sebagian kapal wave menyerang Fortress.
-- * Selesai bila semua kapal wave kalah, kapal pemain tenggelam, atau waktunya habis (wave mundur).
-- Kontrak: Attribute Workspace "WavePhase" (Safe/Rolling/Incoming/Active), "WaveShips" (kapal wave tersisa),
--   "WaveHitsFortress". Pesan: GameNotify { Type = "Wave", Event = "Omen" | "Defeated" | "Retreated" }.
-- Studio: Attribute Workspace "DevWaveTimer" untuk panel developer.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local DevAccess = require(script.Parent.Parent.DevAccess)
local CrewSupplies = require(script.Parent.Parent.Waves.CrewSupplies)
local WaveChance = require(script.Parent.Parent.Waves.WaveChance)
local WaveStrength = require(script.Parent.Parent.Waves.WaveStrength)
local BeaconService = require(script.Parent.BeaconService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local GameSessionService = require(script.Parent.GameSessionService)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local WaveConfig = Config.AggressiveWave
local TriggerConfig = WaveConfig.Trigger
local SpawnConfig = WaveConfig.Spawn
local HexRadius = Config.World.Map.HexRadius

type Phase = "Safe" | "Rolling" | "Incoming" | "Active"

local AggressiveWaveService = {}

local random = Random.new()
local phase: Phase = "Safe"
local phaseEnds = 0 -- os.clock(); arti tergantung fase
local chance = 0 -- peluang undian berikutnya
local omenShown = false
local raiders: { ShipBrain.Ship } = {}

local function flat(vector: Vector3): Vector3
	return Vector3.new(vector.X, 0, vector.Z)
end

local function setPhase(newPhase: Phase, seconds: number)
	phase = newPhase
	phaseEnds = os.clock() + seconds
	Workspace:SetAttribute("WavePhase", newPhase)
end

-- Fase Rolling: phaseEnds = jadwal undian berikutnya.
local function startRolling()
	chance = WaveChance.initial(TriggerConfig)
	omenShown = false
	setPhase("Rolling", TriggerConfig.RollSeconds)
end

local function startSafe()
	setPhase("Safe", TriggerConfig.SafeMinutes[GameSessionService:GetMode() or "Easy"] * 60)
end

local function notify(event: string)
	Net.event("GameNotify"):FireAllClients({ Type = "Wave", Event = event })
end

local function playerHull(): BasePart?
	local ship = ShipService:GetSessionShip()
	return if ship then ship.PrimaryPart else nil
end

local function fortressPosition(): Vector3
	return flat((WorldService:GetFortress().PrimaryPart :: BasePart).Position)
end

local function layerOf(hull: BasePart): number
	return HexGrid.layerAt(hull.Position.X, hull.Position.Z, HexRadius)
end

-- Semua pemain aktif di dekat kapal. Pemain mati dihitung dari letak badannya; yang keluar diabaikan.
local function crewAboard(hull: BasePart): boolean
	local count = 0
	for _, player in Players:GetPlayers() do
		if GameSessionService:IsMember(player) then
			local character = player.Character
			local root = character and character:FindFirstChild("HumanoidRootPart")
			if not root or not root:IsA("BasePart") then
				return false
			end
			if (root.Position - hull.Position).Magnitude > Config.Balancing.AggressiveWaveProximityRadius then
				return false
			end
			count += 1
		end
	end
	return count > 0
end

-- ===== Kemunculan =====

local function spacedOut(point: Vector3, taken: { Vector3 }): boolean
	for _, other in taken do
		if (point - other).Magnitude < SpawnConfig.ShipSpacing then
			return false
		end
	end
	return true
end

-- Titik laut kosong di antara kapal & Fortress; bila tidak cukup, melebar ke samping lalu ke belakang.
local function spawnPoints(hull: BasePart, count: number): { Vector3 }
	local origin = flat(hull.Position)
	local toFortress = fortressPosition() - origin
	local ahead = if toFortress.Magnitude > 1 then toFortress.Unit else Vector3.zAxis
	local points: { Vector3 } = {}
	for _, degrees in SpawnConfig.AnglesDegrees do
		local direction = CFrame.Angles(0, math.rad(degrees), 0):VectorToWorldSpace(ahead)
		for _, distance in SpawnConfig.Distances do
			if #points >= count then
				return points
			end
			local point = origin + direction * distance
			if EnemyShipService:IsOpenSea(point) and spacedOut(point, points) then
				table.insert(points, point)
			end
		end
	end
	return points
end

local function planWave(hull: BasePart): WaveStrength.Plan
	local health = ShipService:GetHealth()
	return WaveStrength.plan(
		GameSessionService:GetMode() or "Easy",
		layerOf(hull),
		{
			Cannonballs = CrewSupplies.total("Cannonball"),
			Wood = CrewSupplies.total("Wood"),
			ShipHealth = health,
			Players = #Players:GetPlayers(),
		},
		EnemyShipService:CountChasing(),
		CrewScaling.waveStrength(WaveConfig.Strength, GameSessionService:GetCrewSize(), Config.CrewScaling)
	)
end

local function launch(hull: BasePart)
	local plan = planWave(hull)
	local maxHealth = math.round(Config.Enemies.Ships[WaveConfig.ShipId].Health * plan.HealthScale)
	for _, point in spawnPoints(hull, plan.Ships) do
		table.insert(raiders, EnemyShipService:SpawnRaider(WaveConfig.ShipId, point, flat(hull.Position), maxHealth))
	end
	print(`[Wave] Kekuatan {math.round(plan.Strength * 100) / 100}: {#raiders}/{plan.Ships} kapal, HP {maxHealth}`)
	if #raiders == 0 then
		setPhase("Rolling", WaveConfig.RetryDelay)
		return
	end
	setPhase("Active", WaveConfig.MaxSeconds)
end

-- ===== Selesai =====

local function retreat()
	for _, ship in raiders do
		ship.TargetFortress = false
		ship.Retreating = true
		task.delay(WaveConfig.RetreatSeconds, function()
			if not ship.Dead then
				EnemyShipService:Remove(ship)
			end
		end)
	end
end

local function finish(event: string)
	if event ~= "Defeated" then
		retreat()
	end
	table.clear(raiders)
	Workspace:SetAttribute("WaveShips", 0)
	Workspace:SetAttribute("WaveHitsFortress", false)
	startSafe()
	notify(event)
end

-- ===== Tiap fase =====

local function canRoll(hull: BasePart): boolean
	return layerOf(hull) >= WaveConfig.MinLayer and crewAboard(hull)
end

local function stepRolling(hull: BasePart)
	if not canRoll(hull) then
		return
	end
	if not omenShown then
		omenShown = true
		notify("Omen")
	end
	if os.clock() < phaseEnds then
		return
	end
	if random:NextNumber() < chance then
		setPhase("Incoming", WaveConfig.WarningSeconds)
	else
		chance = WaveChance.afterMiss(chance, TriggerConfig)
		setPhase("Rolling", TriggerConfig.RollSeconds)
	end
end

local function stepActive(hull: BasePart)
	for index = #raiders, 1, -1 do
		if raiders[index].Dead or not raiders[index].Model.Parent then
			table.remove(raiders, index)
		end
	end
	Workspace:SetAttribute("WaveShips", #raiders)
	if #raiders == 0 then
		finish("Defeated")
		return
	elseif os.clock() >= phaseEnds then
		finish("Retreated")
		return
	end
	local fleeing = layerOf(hull) < WaveConfig.MinLayer
	local attackers = if fleeing then math.ceil(#raiders * WaveConfig.FortressShare) else 0
	for index, ship in raiders do
		ship.TargetFortress = index <= attackers
	end
	Workspace:SetAttribute("WaveHitsFortress", attackers > 0)
end

local function publishTimer(hull: BasePart)
	local left = math.max(math.ceil(phaseEnds - os.clock()), 0)
	local text = "-"
	if phase == "Safe" then
		text = `{left // 60}m {left % 60}s left`
	elseif phase == "Rolling" then
		local percent = math.round(chance * 100)
		text = if left == 0 and not canRoll(hull) then `paused, chance {percent}%` else `{left}s, chance {percent}%`
	end
	Workspace:SetAttribute("DevWaveTimer", text)
end

local function step()
	-- Waktu aman tetap berjalan walau kapal sedang tidak ada.
	if phase == "Safe" and os.clock() >= phaseEnds then
		startRolling()
	end
	local hull = playerHull()
	if not hull then
		return
	end
	if phase == "Rolling" then
		stepRolling(hull)
	elseif phase == "Incoming" then
		if os.clock() >= phaseEnds then
			launch(hull)
		end
	elseif phase == "Active" then
		stepActive(hull)
	end
	if DevAccess.isAnyoneAllowed() then
		publishTimer(hull)
	end
end

function AggressiveWaveService:Init()
	startSafe()
	Workspace:SetAttribute("WaveShips", 0)
	Workspace:SetAttribute("WaveHitsFortress", false)
end

function AggressiveWaveService:Start()
	local ship = ShipService:GetSessionShip()
	while not ship do
		task.wait(WaveConfig.UpdateInterval)
		ship = ShipService:GetSessionShip()
	end
	startSafe() -- mode sudah diketahui; waktu aman pertama dihitung dari sini
	BeaconService.Lit:Connect(function()
		if phase == "Rolling" then
			chance = WaveChance.afterBeacon(chance, TriggerConfig)
		end
	end)
	-- Kapal pemain tenggelam: kru sudah kehilangan hartanya, jadi wave pergi.
	local control = ReplicatedStorage:WaitForChild(ShipSimulation.ControlsFolder):WaitForChild(ship.Name)
	control:GetAttributeChangedSignal("RespawnCount"):Connect(function()
		if phase == "Active" or phase == "Incoming" then
			finish("Retreated")
		end
	end)
	while true do
		step()
		task.wait(WaveConfig.UpdateInterval)
	end
end

-- ===== Alat uji (DevService) =====

-- Panggil wave sekarang tanpa waktu aman & undian. false bila wave masih berjalan.
function AggressiveWaveService:Force(): boolean
	if phase == "Active" or phase == "Incoming" then
		return false
	end
	setPhase("Incoming", WaveConfig.WarningSeconds)
	return true
end

-- Habiskan waktu aman sekarang. false bila sedang tidak aman.
function AggressiveWaveService:SkipSafe(): boolean
	if phase ~= "Safe" then
		return false
	end
	startRolling()
	return true
end

-- Hentikan wave & ulang waktu aman dari awal.
function AggressiveWaveService:Reset()
	for _, ship in raiders do
		EnemyShipService:Remove(ship)
	end
	table.clear(raiders)
	Workspace:SetAttribute("WaveShips", 0)
	Workspace:SetAttribute("WaveHitsFortress", false)
	startSafe()
end

return AggressiveWaveService
