--!strict
-- Quest Pinewatch Fort (vault World_and_Enemies 2 "Pinewatch Fort"). Angka, letak, dan teks: Config IslandQuests/PinewatchFort.
--   Reach    menara menembaki kapal kru sampai ada yang mendarat (Quests/PinewatchFort + World/CannonTower)
--   Capture  alarm & hitung mundur; penjaga baterai kalah = meriamnya milik kru (PinewatchBatteries)
--   Sink     dua Man o' War datang bergantian (PinewatchFleet); dilewati di contoh pulau karena tidak ada laut
--   Warden   kapal ketiga kandas (PinewatchWreck), Bone Warden turun
--   Beacon   gerbang halaman terbuka (PinewatchProps), Beacon bisa dinyalakan
-- Side quest: PinewatchGuards. Tidak ada kondisi gagal; baterai tetap bisa direbut kapan saja.

local Workspace = game:GetService("Workspace")

local AggressiveWaveService = require(script.Parent.Parent.Services.AggressiveWaveService)
local EnemyService = require(script.Parent.Parent.Services.EnemyService)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local HullService = require(script.Parent.Parent.Services.HullService)
local CannonTower = require(script.Parent.Parent.World.CannonTower)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PinewatchBatteries = require(script.Parent.PinewatchBatteries)
local PinewatchFleet = require(script.Parent.PinewatchFleet)
local PinewatchGuards = require(script.Parent.PinewatchGuards)
local PinewatchProps = require(script.Parent.PinewatchProps)
local PinewatchWreck = require(script.Parent.PinewatchWreck)
local QuestContext = require(script.Parent.QuestContext)

type Context = QuestContext.Context
type Stage = "Reach" | "Capture" | "Sink" | "Warden" | "Beacon" | "Done"

local STEP: { [string]: number } = { Reach = 1, Capture = 2, Sink = 3, Warden = 4, Beacon = 5 }

local PinewatchFort = {}

local function buildTowers(ctx: Context, canFire: (hull: BasePart) -> boolean): CannonTower.Line
	local config = ctx.Config
	local towers: { CannonTower.Tower } = {}
	for _, entry in config.TowerGuns do
		local block = ctx:BlockNear("Cannon", entry.Block)
		if block then
			local parts = ctx:Meshes(entry.Mesh)
			for _, part in parts do
				ctx:Keep(part)
			end
			table.insert(
				towers,
				CannonTower.new({
					Base = block.CFrame * CFrame.new(0, -block.Size.Y / 2, 0),
					Muzzle = config.TowerMuzzle,
					Parts = parts,
					Settings = config.TowerShot,
					CanFire = canFire,
				})
			)
		end
	end
	return CannonTower.line(towers, config.TowerGap)
end

-- Pemain pertama yang berdiri di balok pulau ini (di geladak kapal atau berenang tidak dihitung).
local function findLanded(ctx: Context): Player?
	local layout = ctx.Island:FindFirstChild("Layout")
	if not layout then
		return nil
	end
	local landing = ctx.Config.Landing
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { layout }
	for _, player in GameSessionService:GetMembers() do
		local root = CharacterCheck.aliveRoot(player)
		if root and not CharacterCheck.isSeated(player) then
			local hit = Workspace:Raycast(root.Position, -Vector3.yAxis * landing.CastDown, params)
			if hit and ctx.Top:PointToObjectSpace(hit.Position).Y >= landing.MinHeight then
				return player
			end
		end
	end
	return nil
end

function PinewatchFort.start(ctx: Context)
	local config, text = ctx.Config, ctx.Text
	local card = ctx:Card("Main", text.Title, STEP.Beacon)
	local stage: Stage = "Reach"
	local countdownAt = math.huge -- os.clock()
	local captureMarker: Vector3? = nil
	local batteries: PinewatchBatteries.Batteries
	local fleet: PinewatchFleet.Fleet
	local wardenReleased = false

	ctx:LockBeacon()
	local openGates = PinewatchProps.closeGates(ctx)

	-- Kapal di air dangkal aman: laras menara tidak bisa menunduk sejauh itu.
	local towers = buildTowers(ctx, function(hull)
		local offset = ctx.Top:PointToObjectSpace(hull.Position)
		local half = ctx.Ground.Size / 2 + Vector3.one * config.SafeShore
		return math.abs(offset.X) > half.X or math.abs(offset.Z) > half.Z
	end)
	ctx:Add(towers.Silence)

	local function nearestOpenBattery(from: Vector3): Vector3?
		local best: Vector3?, bestDistance = nil, math.huge
		for _, battery in batteries.List do
			local distance = (battery.Center - from).Magnitude
			if not battery.Captured and distance < bestDistance then
				best, bestDistance = battery.Center, distance
			end
		end
		return best
	end

	local function refresh()
		if stage == "Done" then
			return
		end
		local state: QuestContext.CardState = { Step = STEP[stage], Objective = text.Objective[stage] }
		if stage == "Reach" then
			state.Marker = ctx:Place("Arrival").Position
		elseif stage == "Capture" then
			state.Progress, state.Goal = batteries.Count(), #batteries.List
			state.Marker = captureMarker
			state.EndsAt = ctx:In(math.max(countdownAt - os.clock(), 0))
		elseif stage == "Sink" then
			state.Progress, state.Goal = fleet.Sunk(), config.Fleet.Ships
			state.Marker = fleet.Marker()
		elseif stage == "Warden" then
			state.Marker = ctx:Place("WreckBeach").Position
		elseif stage == "Beacon" then
			state.Marker = ctx.Beacon.Position
		end
		card:Set(state)
	end

	-- ===== Babak 4 =====

	local function toBeacon()
		if stage ~= "Warden" then
			return
		end
		stage = "Beacon"
		openGates()
		ctx:UnlockBeacon()
		ctx:Reward(ctx:At(config.RewardSpot))
		ctx:Banner(text.WardenDown)
		refresh()
	end

	-- ===== Babak 3 =====

	local function releaseWarden()
		if stage == "Warden" and not wardenReleased then
			wardenReleased = true
			ctx:Release("Warden")
		end
	end

	local function toWarden()
		if stage ~= "Sink" and stage ~= "Capture" then
			return
		end
		stage = "Warden"
		AggressiveWaveService:Hold(ctx, false)
		refresh()
		ctx:Spawn(function()
			local wreck = config.Wreck
			task.wait(wreck.StartDelay)
			local beach = ctx:Place("WreckBeach").Position
			local waited = 0
			while waited < wreck.MaxWait and #ctx:Nearby(beach, wreck.SeeDistance) == 0 do
				waited += task.wait(config.TickInterval)
			end
			if stage == "Warden" and not wardenReleased then
				ctx:Banner(text.Wreck)
				PinewatchWreck.run(ctx, releaseWarden)
			end
		end)
	end

	-- ===== Babak 2 =====

	local function toFleet()
		if stage ~= "Capture" then
			return
		end
		if ctx.IsShowcase then
			ctx:Banner(text.ShowcaseSkip)
			toWarden()
			return
		end
		stage = "Sink"
		AggressiveWaveService:Hold(ctx, true)
		fleet.Start()
		if batteries.Count() == 0 then
			ctx:Banner(text.NoBattery)
		end
		refresh()
	end

	-- ===== Babak 1 =====

	local function onCaptured(battery: PinewatchBatteries.Battery)
		local count = batteries.Count()
		if stage ~= "Done" then
			ctx:Banner(if count == #batteries.List then text.AllCaptured else text.Captured:format(battery.Info.Name))
		end
		if stage ~= "Capture" then
			return
		end
		if ctx.IsShowcase then
			countdownAt = math.min(countdownAt, os.clock() + config.ShowcaseSkipDelay)
		elseif count == #batteries.List then
			countdownAt = math.min(countdownAt, os.clock() + config.ShortCountdown)
		end
		captureMarker = nearestOpenBattery(battery.Center)
		refresh()
	end

	local function toCapture(from: Vector3)
		if stage ~= "Reach" then
			return
		end
		stage = "Capture"
		HullService:HoldLeaks(ctx, not ctx.IsShowcase) -- bocor karena menara tidak menenggelamkan kapal yang ditinggal
		towers.Silence()
		PinewatchProps.ringBell(ctx)
		countdownAt = os.clock() + config.Countdown
		captureMarker = nearestOpenBattery(from)
		ctx:Banner(text.Alarm)
		refresh()
	end

	-- ===== Pemasangan =====

	batteries = PinewatchBatteries.new(ctx, onCaptured)
	fleet = PinewatchFleet.new(ctx, batteries, function(battery)
		if stage == "Sink" then
			ctx:Banner(text.ShipComing:format(battery.Info.Name))
		end
	end, function(count)
		if stage ~= "Sink" then
			return
		end
		if count >= config.Fleet.Ships then
			ctx:Banner(text.FleetSunk)
			toWarden()
		else
			ctx:Banner(text.ShipSunk)
			refresh()
		end
	end)
	ctx:Add(function()
		AggressiveWaveService:Hold(ctx, false)
		HullService:HoldLeaks(ctx, false)
	end)
	ctx:Release("YardNorth")
	ctx:Release("YardSouth")
	PinewatchGuards.start(ctx)

	-- Hanya Bone Warden yang wajib kalah; pengawalnya boleh ditinggal.
	ctx:Add(EnemyService.Died:Connect(function(info: EnemyService.DeathInfo)
		if info.Island == ctx.Island and info.SpotId == config.WardenSpot then
			toBeacon()
		end
	end))
	ctx:OnProgress("Warden", function(dead, total)
		if dead >= total then
			toBeacon()
		end
	end)

	ctx:OnLit(function()
		stage = "Done"
		towers.Silence()
		fleet.Stop()
		AggressiveWaveService:Hold(ctx, false)
		HullService:HoldLeaks(ctx, false)
		openGates()
		card:Done()
		ctx:Banner(text.Finished)
	end)

	refresh()
	ctx:Every(config.TickInterval, function()
		if stage == "Reach" then
			local player = findLanded(ctx)
			local root = player and CharacterCheck.aliveRoot(player)
			if root then
				toCapture(root.Position)
			elseif not ctx.IsShowcase then
				towers.Step()
			end
		elseif stage == "Capture" and os.clock() >= countdownAt then
			toFleet()
		elseif stage == "Sink" then
			refresh() -- penanda mengikuti kapalnya
		end
	end)

	-- Alat DEV: selesaikan langkah utama yang sedang berjalan.
	local function skip(): boolean
		if stage == "Reach" then
			toCapture(ctx:Place("Arrival").Position)
		elseif stage == "Capture" then
			if batteries.Count() == 0 then
				ctx:DefeatGroup(batteries.List[1].Info.Group)
			end
			toFleet()
		elseif stage == "Sink" then
			fleet.SinkAll()
		elseif stage == "Warden" then
			wardenReleased = true
			ctx:DefeatGroup("Warden")
		else
			return false
		end
		return true
	end

	return { Skip = skip }
end

return PinewatchFort
