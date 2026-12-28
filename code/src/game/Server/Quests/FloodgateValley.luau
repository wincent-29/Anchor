--!strict
-- Quest Floodgate Valley. Langkah kartu utama (selalu maju, dipakai bersama satu kru):
--   1 Climb the rim -> 2 kalahkan penjaga satu pintu air (barat / timur, bebas) & buka pintunya -> 3 buka pintu kecil di
--   deret yang sudah kering -> 4 Tide Warden di alun-alun -> 5 Beacon.
-- Pintu air kedua tetap bisa dibuka kapan saja (jarahan & jalan masuk kedua). Air tidak pernah naik lagi.
-- Musuh deret & alun-alun baru dilepas setelah petaknya kering: titik munculnya di dasar danau.
-- Air, pintu, roda, & lift: World/Floodgates. Side quest: FloodgateSideQuests. Angka & teks: Config.IslandQuests.

local Floodgates = require(script.Parent.Parent.World.Floodgates)
local FloodgateProps = require(script.Parent.FloodgateProps)
local FloodgateSideQuests = require(script.Parent.FloodgateSideQuests)
local QuestContext = require(script.Parent.QuestContext)

local STEP = { Climb = 1, Gate = 2, Sluice = 3, Warden = 4, Beacon = 5 }
local OTHER = { West = "East", East = "West" }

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

	local function guardsDown(sideName: string): boolean
		local dead, total = ctx:Count(`Gate{sideName}`)
		return dead >= total
	end

	local function refresh()
		if finished then
			return
		end
		if step == STEP.Climb then
			card:Set({ Step = step, Objective = text.ClimbRim, Marker = ctx:Place(`{focus}Wheel`).Position })
		elseif step == STEP.Gate then
			local dead, total = ctx:Count(`Gate{focus}`)
			local wheel = ctx:Place(`{focus}Wheel`).Position
			if dead < total then
				card:Set({
					Step = step,
					Objective = text.ClearGate[focus],
					Progress = dead,
					Goal = total,
					Marker = wheel,
				})
			else
				card:Set({ Step = step, Objective = text.OpenGate[focus], Marker = wheel })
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
		local glow = FloodgateProps.block(ctx, "VaultGlow", ctx:At(vault.Glow), Vector3.one, vault.Color)
		glow.Transparency = 1
		FloodgateProps.glow(glow, vault)
		ctx:Reward(ctx:At(vault.Reward))
	end

	local side = FloodgateSideQuests.install(ctx)
	water = Floodgates.install(ctx, {
		CanOpenGate = function(sideName, player)
			if guardsDown(sideName) then
				return true
			end
			ctx:Tell(player, text.GateBlocked)
			return false
		end,
		GateOpened = function(_, seconds)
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
	for _, name in { "SlopeNorth", "SlopeSouth", "GateWest", "GateEast" } do
		ctx:Release(name)
	end
	for sideName in OTHER do
		ctx:OnProgress(`Gate{sideName}`, refresh)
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

	-- Pintu yang ditunjuk kartu: yang penjaganya sudah kalah, selain itu yang terdekat dari pemain.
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
			for spotId in config.Groups[`Gate{sideName}`] do
				local model = ctx:Enemy(spotId)
				if model and water.IsDeep(model:GetPivot().Position) then
					model:PivotTo(ctx:Spot("Enemy", spotId) + Vector3.yAxis * config.EnemyRescueHeight)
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
		if not guardsDown(focus) then
			local target = if guardsDown(OTHER[focus]) then OTHER[focus] else nearestGate(players)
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
			ctx:DefeatGroup(`Gate{sideName}`)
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
