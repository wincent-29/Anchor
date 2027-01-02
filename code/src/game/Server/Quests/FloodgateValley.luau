--!strict
-- Quest Floodgate Valley. Langkah kartu utama (selalu maju, dipakai bersama satu kru):
--   1 Climb the rim -> 2 kalahkan Cogbearer (miniboss d3) di satu pintu air (barat / timur, bebas), bawa Gate Cog yang
--   dijatuhkannya ke roda pintu air mana saja, turunkan pintunya -> 3 buka pintu kecil di
--   deret yang sudah kering -> 4 Tide Warden di alun-alun -> 5 Beacon.
-- Pintu air kedua tetap bisa dibuka kapan saja (jarahan & jalan masuk kedua). Air tidak pernah naik lagi.
-- Musuh deret & alun-alun baru dilepas setelah petaknya kering: titik munculnya di dasar danau.
-- Air, pintu, roda, & lift: World/Floodgates. Side quest: FloodgateSideQuests. Angka & teks: Config.IslandQuests.

local CarryService = require(script.Parent.Parent.Services.CarryService)
local Floodgates = require(script.Parent.Parent.World.Floodgates)
local Surface = require(script.Parent.Parent.World.Surface)
local QuestCarry = require(script.Parent.QuestCarry)
local QuestProps = require(script.Parent.QuestProps)
local FloodgateSideQuests = require(script.Parent.FloodgateSideQuests)
local QuestContext = require(script.Parent.QuestContext)

local STEP = { Climb = 1, Gate = 2, Sluice = 3, Warden = 4, Beacon = 5 }
local OTHER = { West = "East", East = "West" }
local BEARER = { West = "E14", East = "E19" }

local FloodgateValley = {}

function FloodgateValley.start(ctx: QuestContext.Context)
	local config, text = ctx.Config, ctx.Text
	local card = ctx:Card("Main", ctx.Name, STEP.Beacon)
	local step = STEP.Climb
	local finished = false
	local focus = "West" -- pintu air yang ditunjuk kartu
	local dryRow: string? = nil -- deret yang kering lebih dulu
	local squareDry = false
	local endsAt: number? = nil -- air sedang surut sampai waktu ini
	local water: Floodgates.Water

	local cogs: { [string]: QuestCarry.Carry } = {} -- yang belum terpasang, menurut pintu asal pembawanya
	local opened: { [string]: boolean } = {}
	local lastSeen: { [string]: Vector3 } = {} -- letak terakhir Cogbearer

	local function wheelOf(sideName: string): Vector3
		return ctx:Place(`{sideName}Wheel`).Position
	end

	-- Cog yang ditunjuk kartu: yang sedang dibawa didahulukan.
	local function activeCog(): QuestCarry.Carry?
		local found: QuestCarry.Carry? = nil
		for _, cog in cogs do
			if cog:State() == "Carried" then
				return cog
			end
			found = found or cog
		end
		return found
	end

	-- Roda terdekat dari `position` yang pintunya belum turun.
	local function closedWheel(position: Vector3): Vector3
		local best, bestDistance = wheelOf(focus), math.huge
		for sideName in OTHER do
			local distance = (wheelOf(sideName) - position).Magnitude
			if not opened[sideName] and distance < bestDistance then
				best, bestDistance = wheelOf(sideName), distance
			end
		end
		return best
	end

	local function refresh()
		if finished then
			return
		end
		if step == STEP.Climb then
			card:Set({ Step = step, Objective = text.ClimbRim, Marker = ctx:Place(`{focus}Wheel`).Position })
		elseif step == STEP.Gate then
			local cog = activeCog()
			if not cog then
				card:Set({ Step = step, Objective = text.DefeatBearer[focus], Marker = wheelOf(focus) })
			elseif cog:State() == "Carried" then
				card:Set({ Step = step, Objective = text.LowerGate, Marker = closedWheel(cog:Position()) })
			else
				card:Set({ Step = step, Objective = text.TakeCog, Marker = cog:Position() })
			end
		elseif step == STEP.Sluice then
			if dryRow then
				local sluice = ctx:Place(`{dryRow}Sluice`).Position
				card:Set({ Step = step, Objective = text.OpenSluice, Marker = sluice })
			else
				card:Set({ Step = step, Objective = text.WaitRow, EndsAt = endsAt })
			end
		elseif step == STEP.Warden then
			if squareDry then
				local warden = ctx:Spot("Enemy", "E01").Position
				card:Set({ Step = step, Objective = text.DefeatWarden, Marker = warden })
			else
				card:Set({ Step = step, Objective = text.WaitSquare, EndsAt = endsAt })
			end
		else
			card:Set({ Step = step, Objective = text.LightBeacon, Marker = ctx.Beacon.Position })
		end
	end

	local function advance(target: number)
		if target > step then
			step = target
			refresh()
		end
	end

	local function openVault()
		local vault = config.Vault
		local glow = QuestProps.block(ctx, "VaultGlow", ctx:At(vault.Glow), Vector3.one, vault.Color)
		glow.Transparency = 1
		QuestProps.glow(glow, vault)
		ctx:Reward(ctx:At(vault.Reward))
	end

	-- Cog muncul di tempat pembawanya kalah; bila itu di danau, di titik jaganya.
	local function dropCog(sideName: string)
		if finished or cogs[sideName] or opened[sideName] and opened[OTHER[sideName]] then
			return
		end
		local spot = ctx:Spot("Enemy", BEARER[sideName]).Position
		local seen = lastSeen[sideName]
		local at = if seen and not water.IsDeep(seen) then Surface.find(ctx.Ground, seen) else spot
		if water.IsDeep(at) then
			at = spot
		end
		local model = Instance.new("Model")
		model.Name = "GateCog"
		local root = Instance.new("Part")
		root.Name = "Root"
		root.Size = Vector3.new(1, 0.2, 1)
		root.Transparency = 1
		root.Parent = model
		local wheel = Floodgates.cog() -- berdiri di sisinya, menghadap pembawanya
		wheel.CFrame = CFrame.new(0, wheel.Size.Y / 2, 0) * CFrame.Angles(0, math.pi / 2, 0)
		wheel.Parent = model
		QuestProps.glow(wheel, config.Cog.Glow)
		model.PrimaryPart = root
		local cog = QuestCarry.new(ctx, {
			Model = model,
			Home = ctx.Top.Rotation + at,
			Key = "GateCog",
			Label = text.Cog.Label,
			Prompt = { Action = text.Cog.Take, Object = text.Cog.Label, Hold = config.Cog.TakeHold },
			Settings = config.Cog.Carry,
			CanRest = function(position)
				return not water.IsDeep(position)
			end,
		})
		cogs[sideName] = cog
		for _, gateSide in { "West", "East" } do
			local gatePoint = ctx:Place(`{gateSide}Wheel`)
			if gatePoint then
				cog:AddDropoff(gatePoint.Position, 14, function()
					if opened[gateSide] or not cogs[sideName] then
						return false
					end
					cogs[sideName]:Consume()
					cogs[sideName] = nil
					water.OpenGate(gateSide)
					return true
				end)
			end
		end
		cog:OnChanged(refresh)
		ctx:Banner(text.CogDropped)
		refresh()
	end

	-- Cog yang sedang dibawa pemain ini.
	local function heldBy(player: Player): string?
		for sideName, cog in cogs do
			if cog:Holder() == player and CarryService:IsCarrying(player) then
				return sideName
			end
		end
		return nil
	end

	local side = FloodgateSideQuests.install(ctx)
	water = Floodgates.install(ctx, {
		CanOpenGate = function(_, player)
			local held = heldBy(player)
			if not held then
				ctx:Tell(player, if activeCog() then text.CogNeeded else text.CogMissing)
				return false
			end
			cogs[held]:Consume()
			cogs[held] = nil
			return true
		end,
		GateOpened = function(sideName, seconds)
			opened[sideName] = true
			if step < STEP.Sluice then
				endsAt = ctx:In(seconds)
				advance(STEP.Sluice)
			end
		end,
		RowDrained = function(sideName)
			dryRow = dryRow or sideName
			ctx:Release(`Row{sideName}`)
			ctx:Banner(text.RowDrained[sideName])
			side.RowDrained(sideName)
			refresh()
		end,
		SluiceOpened = function(_, seconds)
			endsAt = ctx:In(seconds)
			advance(STEP.Warden)
		end,
		SquareDrained = function()
			squareDry = true
			ctx:Release("Warden")
			ctx:Release("WardenGuard")
			ctx:Banner(text.WardenAwake)
			side.SquareDrained()
			refresh()
		end,
	})

	ctx:LockBeacon()
	for _, name in { "SlopeNorth", "SlopeSouth", "GateWest", "GateEast", "CogWest", "CogEast" } do
		ctx:Release(name)
	end
	for sideName in OTHER do
		ctx:OnProgress(`Cog{sideName}`, function(dead, total)
			if dead >= total then
				dropCog(sideName)
			end
		end)
	end
	ctx:OnProgress("Warden", function(dead, total)
		if dead >= total and step < STEP.Beacon then
			ctx:UnlockBeacon()
			openVault()
			ctx:Banner(text.VaultOpen)
			advance(STEP.Beacon)
		end
	end)
	ctx:OnLit(function()
		finished = true
		card:Done()
		ctx:Banner(text.Freed)
	end)

	-- Pintu yang ditunjuk kartu selama belum ada cog: yang terdekat dari pemain.
	local function nearestGate(players: { Player }): string
		local distance = { West = math.huge, East = math.huge }
		for _, player in players do
			local root = player.Character and player.Character.PrimaryPart
			for sideName, best in distance do
				if root then
					local wheel = ctx:Place(`{sideName}Wheel`).Position
					distance[sideName] = math.min(best, (root.Position - wheel).Magnitude)
				end
			end
		end
		local other = OTHER[focus]
		return if distance[other] < distance[focus] - config.FocusMargin then other else focus
	end

	local function onRim(players: { Player }): boolean
		for _, player in players do
			local root = player.Character and player.Character.PrimaryPart
			if root and ctx.Top:PointToObjectSpace(root.Position).Y >= config.RimHeight then
				return true
			end
		end
		return false
	end

	-- Penjaga pintu yang terdorong ke danau dikembalikan, supaya selalu bisa dikalahkan.
	local function rescueGuards()
		for sideName in OTHER do
			for _, group in { `Gate{sideName}`, `Cog{sideName}` } do
				for spotId in config.Groups[group] do
					local model = ctx:Enemy(spotId)
					if model and water.IsDeep(model:GetPivot().Position) then
						model:PivotTo(ctx:Spot("Enemy", spotId) + Vector3.yAxis * config.EnemyRescueHeight)
					end
					if model and spotId == BEARER[sideName] then
						lastSeen[sideName] = model:GetPivot().Position
					end
				end
			end
		end
	end

	ctx:Every(config.StepCheck, function()
		rescueGuards()
		if step > STEP.Gate or finished then
			return
		end
		local players = ctx:Visitors()
		if step == STEP.Climb and onRim(players) then
			advance(STEP.Gate)
		end
		if not activeCog() then
			local target = nearestGate(players)
			if target ~= focus then
				focus = target
				refresh()
			end
		end
	end)
	refresh()

	-- Alat DEV. Air yang sedang surut ditunggu saja (tetap true), jadi menekannya berulang selalu sampai ke Beacon.
	local function skip(): boolean
		if step == STEP.Climb then
			advance(STEP.Gate)
		elseif step == STEP.Gate then
			local sideName = focus
			if not activeCog() then
				ctx:DefeatGroup(`Cog{sideName}`) -- sekali tekan = cog jatuh, sekali lagi = pintunya turun
				return true
			end
			for from, cog in cogs do
				cog:Consume()
				cogs[from] = nil
			end
			water.OpenGate(sideName, true)
		elseif step == STEP.Sluice then
			if dryRow then
				water.OpenSluice(dryRow, true)
			end
		elseif step == STEP.Warden then
			if squareDry then
				ctx:DefeatGroup("WardenGuard")
				ctx:DefeatGroup("Warden")
			end
		else
			return false
		end
		return true
	end
	return { Skip = skip }
end

return FloodgateValley
