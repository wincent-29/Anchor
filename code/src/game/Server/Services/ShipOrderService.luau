--!strict
-- ShipOrderService: perintah Captain's Wheel (vault Design/Ship_and_Fortress 7).
--   Sail     = autopilot ke tanda kru di peta (Fleet/Navigator). Boleh tanpa kru AI, tetapi lebih pelan.
--   Combat   = armada mencari & melawan musuh di sekitar (FleetService). Butuh kru AI di kapal untuk memegang kemudi.
--   TakeOver = hentikan perintah. Pemain yang duduk di kemudi juga langsung mengambil alih.
-- Kontrak:
--   Remote "ShipOrder" (action, value): "Sail" | "Combat" | "TakeOver" | "ClearMark" | "SetMark" (value = Vector3).
--   ReplicatedStorage > Configuration "ShipOrders": Attribute Order ("None" | "Sail" | "Combat"), Status (kunci
--     Text.ShipOrders.Status), Distance (studs tersisa), Threats (musuh di sekitar), CanFight (ada kru AI di kapal),
--     MarkPosition (Vector3 / nil), MarkName ("" = laut lepas), Ships (jumlah kapal sekutu).
--   GameNotify { Type = "ShipOrder", Event, Name? } (kunci Text.ShipOrders.Events).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local ActionServer = require(script.Parent.Parent.ActionServer)
local HelmDuty = require(script.Parent.Parent.CrewAi.HelmDuty)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)
local Departure = require(script.Parent.Parent.Fleet.Departure)
local Navigator = require(script.Parent.Parent.Fleet.Navigator)
local SeaRoute = require(script.Parent.Parent.Fleet.SeaRoute)
local ShallowMap = require(script.Parent.Parent.Fleet.ShallowMap)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CrewAiService = require(script.Parent.CrewAiService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local FleetService = require(script.Parent.FleetService)
local MapMarkerService = require(script.Parent.MapMarkerService)
local ShipService = require(script.Parent.ShipService)
local WorldService = require(script.Parent.WorldService)

local OrdersConfig = Config.ShipOrders
local SailConfig = OrdersConfig.Sail
local CombatConfig = OrdersConfig.Combat
local DockingConfig = OrdersConfig.Docking
local HexRadius = Config.World.Map.HexRadius
local FORTRESS_NAME = "Fortress"
local UNNAMED_ISLAND = "Uncharted Island" -- pulau yang belum diberi nama di IslandPlans.Names

type OrderName = "None" | "Sail" | "Combat"
type Mark = { Position: Vector3, Name: string, Land: Model? }

local ShipOrderService = {}

local state: Configuration
local order: OrderName = "None"
local mark: Mark? = nil
local navigator: Navigator.Navigator? = nil
local departure: Departure.Departure? = nil
local stuckSince: number? = nil
local pushes = 0
local fleeing = false
local lastYaw, lastSpeed = math.huge, math.huge

local function notify(event: string, name: string?)
	Net.event("GameNotify"):FireAllClients({ Type = "ShipOrder", Event = event, Name = name })
end

local function seaNow(): SeaRoute.Sea
	return { Rects = EnemyShipService:GetRects(), MaxLayer = WorldProgress.unlockedLayer() }
end

local function sessionHull(): BasePart?
	local ship = ShipService:GetSessionShip()
	return if ship then ship.PrimaryPart else nil
end

-- Hanya dikirim bila berubah cukup banyak: tiap perubahan membuat klien menghitung ulang prediksinya.
local function drive(yaw: number, speed: number)
	local turned = math.abs((yaw - lastYaw + math.pi) % (2 * math.pi) - math.pi)
	if turned < 0.03 and math.abs(speed - lastSpeed) < 1 and (speed == 0) == (lastSpeed == 0) then
		return
	end
	lastYaw, lastSpeed = yaw, speed
	ShipService:SetAutopilot(yaw, speed)
end

-- ===== Tanda kru =====

local function clearMark()
	mark = nil
	state:SetAttribute("MarkPosition", nil)
	state:SetAttribute("MarkName", nil)
	MapMarkerService:SetCrewMark(nil)
end

-- Daratan di bawah tanda (termasuk pinggirannya); nil = laut lepas.
local function landAt(position: Vector3): Model?
	local lands: { Model } = WorldService:GetIslands()
	table.insert(lands, WorldService:GetFortress())
	for _, land in lands do
		local rect = ShipBrain.rectOf(land)
		if rect and ShipBrain.onLand({ rect }, position, OrdersConfig.Route.SoftClearance) then
			return land
		end
	end
	return nil
end

-- Tempat berhenti kapal untuk tanda ini.
local function goalOf(target: Mark, from: Vector3, sea: SeaRoute.Sea): Navigator.Goal?
	local land = target.Land
	if not land then
		return { Point = target.Position, Shore = nil }
	elseif land == WorldService:GetFortress() then
		local dock = Flat.vector(WorldService:GetDockCFrame().Position) + Vector3.xAxis * DockingConfig.SideOffset
		return {
			Point = dock - Vector3.zAxis * DockingConfig.ApproachDistance,
			Shore = dock + Vector3.zAxis * DockingConfig.Overrun,
			Reach = DockingConfig.Reach,
		}
	end
	-- Sisi pulau yang ditandai; tanda di tengah pulau = sisi terdekat dari kapal.
	local ground = land.PrimaryPart :: BasePart
	local center = Flat.vector(ground.Position)
	local offset = target.Position - center
	local central = offset.Magnitude < math.min(ground.Size.X, ground.Size.Z) / 4
	local point = SeaRoute.approach(center, if central then from - center else offset, sea)
	return if point then { Point = point, Shore = center } else nil
end

-- ===== Perintah =====

local function stop(event: string?)
	if order == "None" then
		return
	end
	order = "None"
	navigator, departure, stuckSince, pushes, fleeing = nil, nil, nil, 0, false
	lastYaw, lastSpeed = math.huge, math.huge
	ShipService:ClearAutopilot()
	FleetService:SetHunt(nil)
	HelmDuty.set(false)
	state:SetAttribute("Order", "None")
	state:SetAttribute("Status", "")
	state:SetAttribute("Distance", 0)
	if event then
		notify(event)
	end
end

local function begin(newOrder: OrderName, status: string)
	order = newOrder
	navigator, stuckSince, pushes, fleeing = nil, nil, 0, false
	lastYaw, lastSpeed = math.huge, math.huge
	local hull = sessionHull()
	local dock = WorldService:GetDockCFrame().Position
	departure = if hull
		then Departure.new(hull, Flat.vector(dock), ShipService:GetStats().Draft, seaNow(), os.clock())
		else nil
	HelmDuty.set(true)
	state:SetAttribute("Order", newOrder)
	state:SetAttribute("Status", status)
	state:SetAttribute("Distance", 0)
end

-- Rute baru dari letak kapal sekarang. false = tidak ada jalan.
local function plot(): boolean
	local hull = sessionHull()
	local target = mark
	if not hull or not target then
		return false
	end
	local sea = seaNow()
	local goal = goalOf(target, Flat.vector(hull.Position), sea)
	navigator = if goal then Navigator.new(hull.Position, goal, sea) else nil
	return navigator ~= nil
end

-- Pemain harus di dek, dan kemudi yang sedang dipegang orang lain tidak bisa direbut lewat roda.
local function mayOrder(player: Player): string?
	local root = CharacterCheck.aliveRoot(player)
	local ship = ShipService:GetSessionShip()
	local hull = sessionHull()
	if not root or not ship or not hull or not ShipSimulation.isAboard(ship, hull, root.Position) then
		return "NotAboard"
	end
	local helmsman = ShipService:GetHelmsman()
	return if helmsman and helmsman ~= player then "HelmTaken" else nil
end

local function startSail(player: Player): (boolean, string?)
	local problem = mayOrder(player)
	if problem then
		return false, problem
	elseif not mark then
		return false, "NoMark"
	end
	if not plot() then
		return false, "NoRoute"
	end
	local planned = navigator
	FleetService:SetHunt(nil)
	begin("Sail", "Sailing")
	navigator = planned
	ShipService:ReleaseHelm()
	notify("Sail")
	return true, nil
end

local function startCombat(player: Player): (boolean, string?)
	local problem = mayOrder(player)
	if problem then
		return false, problem
	elseif CrewAiService:CountAboard() == 0 then
		return false, "NeedsCrew"
	end
	local hull = sessionHull()
	if not hull then
		return false, "NotAboard"
	end
	begin("Combat", "Searching")
	FleetService:SetHunt(Flat.vector(hull.Position))
	FleetService:SetFlagshipFights(true)
	ShipService:ReleaseHelm()
	notify("Combat")
	return true, nil
end

local HANDLERS: { [string]: ActionServer.Handler } = {
	Sail = startSail,
	Combat = startCombat,
	TakeOver = function(player)
		local problem = mayOrder(player)
		if problem then
			return false, problem
		end
		stop("TakeOver")
		return true, nil
	end,
	SetMark = function(_, position)
		if not Guard.isFiniteVector3(position) then
			return false, "Invalid"
		end
		return ShipOrderService:SetMark(position)
	end,
	ClearMark = function()
		clearMark()
		if order == "Sail" then
			stop("MarkCleared")
		end
		return true, nil
	end,
}

-- ===== Tiap keputusan =====

local function arrive()
	local name = if mark then mark.Name else ""
	clearMark()
	stop()
	notify("Arrived", name)
end

-- Lepas sandar; true = masih berlangsung.
local function depart(hull: BasePart, now: number): boolean
	local current = departure
	if not current then
		return false
	end
	local result = Departure.step(current, hull, now)
	if result == "Done" then
		departure = nil
		if order == "Sail" and not plot() then
			stop("NoRoute")
		end
		return order == "None"
	elseif result == "Push" then
		ShipService:PushOff()
	end
	state:SetAttribute("Status", "Departing")
	drive(current.Yaw, if result == "Forward" then OrdersConfig.Departure.Speed else 0)
	return true
end

-- Kandas: kru mendorong kapal lepas, lalu rute dihitung lagi; true = masih kandas.
local function unstick(hull: BasePart, now: number): boolean
	if hull:GetAttribute("Grounded") ~= true then
		stuckSince = nil
		return false
	end
	local since = stuckSince or now
	stuckSince = since
	if now - since >= SailConfig.StuckSeconds then
		stuckSince = nil
		pushes += 1
		lastYaw, lastSpeed = math.huge, math.huge
		ShipService:PushOff()
		if pushes > SailConfig.MaxPushes or (order == "Sail" and not plot()) then
			stop("Stuck")
		end
	end
	return true
end

local function stepSail(hull: BasePart, now: number)
	local current = navigator
	if not current then
		stop("NoRoute")
		return
	end
	-- Menyentuh pantai tujuan = tiba.
	if hull:GetAttribute("Grounded") == true and current.Landing then
		arrive()
		return
	end
	local stats = ShipService:GetStats()
	local crewed = CrewAiService:CountAboard() > 0
	local cruise = stats.MaxSpeed * (if crewed then SailConfig.CrewSpeedRatio else SailConfig.SoloSpeedRatio)
	local result, yaw, speed = Navigator.step(current, hull, cruise, stats.Draft, seaNow(), now)
	if result == "Arrived" then
		arrive()
		return
	elseif result == "NoRoute" then
		stop("NoRoute")
		return
	end
	if not current.Landing then
		yaw, speed = FleetService:AvoidShips(yaw, speed)
	end
	drive(yaw, speed)
	state:SetAttribute("Status", if current.Landing then "Landing" else "Sailing")
	state:SetAttribute("Distance", math.round(Navigator.remaining(current, hull.Position) / 10) * 10)
end

local function stepCombat(hull: BasePart)
	if CrewAiService:CountAboard() == 0 then
		stop("NoCrew")
		return
	end
	local health, maxHealth = ShipService:GetHealth()
	local ratio = health / math.max(maxHealth, 1)
	local wasFleeing = fleeing
	fleeing = ratio < (if fleeing then CombatConfig.ReturnHealthRatio else CombatConfig.RetreatHealthRatio)
	if fleeing and not wasFleeing then
		notify("Retreat")
	end
	FleetService:SetFlagshipFights(not fleeing)

	if fleeing then
		local _, nearest = FleetService:GetThreats(CombatConfig.RetreatRange)
		state:SetAttribute("Status", "Retreating")
		if nearest then
			drive(FleetService:SteerFlagship(nearest, true))
			return
		end
	else
		local target = FleetService:GetFlagshipTarget()
		state:SetAttribute("Status", if target then "Fighting" else "Searching")
		if target then
			drive(FleetService:SteerFlagship(target, false))
			return
		end
	end
	local _, yaw = hull.CFrame:ToOrientation()
	drive(if lastSpeed == 0 then lastYaw else yaw, 0)
end

local function step(now: number)
	local hull = sessionHull()
	if not hull then
		return
	end
	state:SetAttribute("CanFight", CrewAiService:CountAboard() > 0)
	state:SetAttribute("Threats", (FleetService:GetThreats(CombatConfig.SearchRadius)))
	local landing = navigator ~= nil and navigator.Landing
	if order == "None" then
		return
	end
	-- Bila ada kru AI di kapal, tunggu sampai juru mudi benar-benar berdiri di steering wheel sebelum kapal mulai bergerak.
	if CrewAiService:CountAboard() > 0 and not HelmDuty.isReady() then
		local _, yaw = hull.CFrame:ToOrientation()
		drive(if lastSpeed == 0 then lastYaw else yaw, 0)
		state:SetAttribute("Status", "WaitingCrew")
		return
	end
	if depart(hull, now) or (not landing and unstick(hull, now)) then
		return
	elseif order == "Sail" then
		stepSail(hull, now)
	elseif order == "Combat" then
		stepCombat(hull)
	end
end

-- ===== API Publik (server) =====

-- Tanda bersama satu kru. Sedang berlayar = langsung berbelok ke tanda baru.
function ShipOrderService:SetMark(position: Vector3): (boolean, string?)
	local point = Flat.vector(position)
	if point.Magnitude > OrdersConfig.Mark.MaxDistance then
		return false, "Invalid"
	elseif HexGrid.layerAt(point.X, point.Z, HexRadius) > WorldProgress.unlockedLayer() then
		return false, "MarkLocked"
	end
	local land = landAt(point)
	local name = ""
	if land then
		local prefabId = land:GetAttribute("PrefabId")
		if type(prefabId) == "string" then
			name = if MapMarkerService:IsDiscovered(land)
				then (Config.IslandPlans.Names[prefabId] or UNNAMED_ISLAND)
				else UNNAMED_ISLAND
		else
			name = FORTRESS_NAME
		end
	end
	mark = { Position = point, Name = name, Land = land }
	state:SetAttribute("MarkPosition", point)
	state:SetAttribute("MarkName", name)
	MapMarkerService:SetCrewMark(point)
	if order == "Sail" then
		pushes, stuckSince = 0, nil
		if not plot() then
			stop("NoRoute")
		end
	end
	return true, nil
end

function ShipOrderService:Init()
	state = Instance.new("Configuration")
	state.Name = "ShipOrders"
	state:SetAttribute("Order", "None")
	state:SetAttribute("Status", "")
	state:SetAttribute("Distance", 0)
	state:SetAttribute("Threats", 0)
	state:SetAttribute("CanFight", false)
	state:SetAttribute("Ships", 0)
	state.Parent = ReplicatedStorage
	FleetService.Changed:Connect(function(count: number)
		state:SetAttribute("Ships", count)
	end)
end

function ShipOrderService:Start()
	ActionServer.bind("ShipOrder", HANDLERS)
	ShipService:WaitForShip()
	task.spawn(function()
		while not WorldService:GetMapData() do
			WorldService.MapReady:Wait()
		end
		local function measure()
			local lands: { Model } = WorldService:GetIslands()
			table.insert(lands, WorldService:GetFortress())
			ShallowMap.build(lands, ShipService:GetStats().Draft)
		end
		WorldService.IslandsChanged:Connect(measure)
		ShipService.Replaced:Connect(measure) -- sarat lambungnya bisa beda
		measure()
	end)
	ShipService.HelmTaken:Connect(function()
		stop("TakeOver")
	end)
	ShipService.Sunk:Connect(function()
		stop("Sunk")
	end)
	ShipService.Replaced:Connect(function()
		stop(nil)
	end)
	while true do
		Safe.call("ShipOrder", step, os.clock())
		task.wait(OrdersConfig.ThinkInterval)
	end
end

return ShipOrderService
