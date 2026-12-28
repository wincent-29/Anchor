--!strict
-- Quest Timberfall Chute (vault World_and_Enemies 2). Kemajuan milik seluruh kru; langkah yang selesai tetap selesai.
--   1 Gerbang : potong pasak -> kayu meluncur menghancurkan barikade. Naik tebing lewat jalan lain juga dihitung.
--   2 Menara  : 2 dari 3 menara diundi; pindahkan rel lalu lepas kayu -> menara runtuh, kabel sangkar putus.
--   3 Kapten  : kalahkan E01 (boleh sebelum babak 2 selesai) -> potong pasak terakhir -> sangkar roboh, Beacon terbuka.
--   4 Beacon  : menyala (juga bila dipaksa dari panel DEV) -> peti terbuka, kabel turun bisa dipakai.
-- Langkah kartu selalu dihitung dari `state` (stepNow), jadi urutan apa pun tidak membuat buntu.
-- Berkas lain: TimberfallGates (babak 1), TimberfallTowers (babak 2), TimberfallRides (kabel turun), TimberfallSides (Bram &
-- Mira), TimberfallMotion (gerak & efek).

local Gates = require(script.Parent.TimberfallGates)
local Motion = require(script.Parent.TimberfallMotion)
local Rides = require(script.Parent.TimberfallRides)
local Sides = require(script.Parent.TimberfallSides)
local Towers = require(script.Parent.TimberfallTowers)

local TimberfallChute = {}

function TimberfallChute.start(ctx: any)
	local config, text = ctx.Config, ctx.Text
	local card = ctx:Card("Main", text.Title, 4)
	local state =
		{ Climbed = false, Act2 = false, Reinforced = false, CaptainDead = false, CageCut = false, Lit = false }
	local captain: any = nil
	local wedgePrompt: ProximityPrompt? = nil
	local gates: any, towers: any

	local function announce(line: string)
		if not state.Lit then
			ctx:Banner(line)
		end
	end

	-- ===== Kartu =====

	local function stepNow(): number
		if state.CageCut then
			return 4
		elseif towers.Down() >= towers.Total then
			return 3
		end
		return if state.Climbed or gates.AnyOpen() then 2 else 1
	end

	-- Penanda = sasaran yang masih tersisa, terdekat dari pemain pertama di pulau ini.
	local function nearest(spots: { Vector3 }): Vector3?
		local visitor = ctx:Visitors()[1]
		local character = visitor and visitor.Character
		local from = if character then character:GetPivot().Position else ctx:Place("Arrival").Position
		local best: Vector3?, bestDistance = nil, math.huge
		for _, spot in spots do
			local distance = (spot - from).Magnitude
			if distance < bestDistance then
				best, bestDistance = spot, distance
			end
		end
		return best
	end

	local function setCard(step: number)
		local objective = text.Objective
		if step == 1 then
			card:Set({ Step = 1, Objective = objective.Gate, Marker = nearest(gates.Spots()) })
		elseif step == 2 then
			card:Set({
				Step = 2,
				Objective = objective.Towers,
				Progress = towers.Down(),
				Goal = towers.Total,
				Marker = nearest(towers.Spots()),
			})
		elseif step == 3 and not state.CaptainDead then
			local spot = ctx:Spot("Enemy", config.Captain.Spot).Position
			card:Set({ Step = 3, Objective = objective.Captain, Marker = spot })
		elseif step == 3 then
			card:Set({ Step = 3, Objective = objective.Wedge, Marker = ctx:Place("LastWedge").Position })
		else
			card:Set({ Step = 4, Objective = objective.Beacon, Marker = ctx:Place("Beacon").Position })
		end
	end

	local function refresh()
		local step = stepNow()
		towers.SetActive(step == 2 and not state.Lit)
		if wedgePrompt then
			wedgePrompt.Enabled = step == 3 and state.CaptainDead and not state.Lit
		end
		if state.Lit then
			return
		end
		if step >= 2 and not state.Act2 then
			state.Act2 = true
			ctx:Release("Captain")
			towers.ReleaseEnemies()
		end
		setCard(step)
	end

	-- Naik tebing tanpa membuka gerbang (lompat jauh, dash) tetap dihitung.
	local function checkClimbed()
		local area = config.Climbed
		for _, player in ctx:Visitors() do
			local offset = ctx.Top:PointToObjectSpace((player.Character :: Model):GetPivot().Position)
			if offset.Y > area.Height and math.abs(offset.X) < area.HalfX and math.abs(offset.Z) < area.HalfZ then
				state.Climbed = true
				refresh()
				return
			end
		end
	end

	-- ===== Babak 3: kapten & sangkar =====

	local function captainDied()
		if state.CaptainDead then
			return
		end
		state.CaptainDead = true
		announce(if towers.Down() >= towers.Total then text.CaptainDown else text.CaptainDownEarly)
		refresh()
	end

	local function watchCaptain()
		if state.CaptainDead then
			return
		end
		captain = ctx:Enemy(config.Captain.Spot) or captain -- yang sudah mati tetap diingat: HP-nya 0
		if not captain then
			return
		end
		local health = (captain:GetAttribute("Health") or 1) :: number
		local maxHealth = (captain:GetAttribute("MaxHealth") or 1) :: number
		if health <= 0 then
			captainDied()
		elseif not state.Reinforced and health <= maxHealth * config.Captain.ReinforceAt then
			state.Reinforced = true
			ctx:Release("Reinforcements", { Hunt = true })
			ctx:Banner(text.Reinforcements)
		end
	end

	local function dropCage()
		if state.CageCut then
			return
		end
		state.CageCut = true
		local wedge = ctx:BlockNear("Wedge", config.LastWedge)
		local out = if wedge then wedge.CFrame.LookVector else ctx.Top.LookVector
		if wedge then
			Motion.pop(ctx, Motion.bodies(ctx, "LastWedge", { wedge }), wedge.CFrame, out)
		end
		towers.SnapCables()
		local blocks = ctx:Blocks("Cage")
		Motion.solid(ctx, blocks, false)
		local base: CFrame = ctx:Place("Beacon")
		Motion.burst(ctx, base, config.CageDust)
		local group = Motion.group(ctx, Motion.bodies(ctx, "Cage", blocks), base)
		Motion.topple(ctx, group, out, config.CageFall, false)
		ctx:Delay(config.CageFall.Seconds + config.CageSettle, function()
			ctx:UnlockBeacon()
			announce(text.CageDown)
		end)
		refresh()
	end

	-- ===== Babak 4: hadiah =====

	local function openChest()
		local look = config.Chest
		local block = ctx:BlockNear("Chest", look.Block)
		if block then
			local group = Motion.group(ctx, Motion.bodies(ctx, look.Mesh, { block }), block.CFrame)
			Motion.run(ctx, look.HopSeconds, function(alpha)
				local lift = 4 * look.Hop * alpha * (1 - alpha)
				Motion.move(group, group.Pivot + Vector3.yAxis * lift)
			end)
		end
		local glow = Instance.new("Part")
		glow.Name = "ChestGlow"
		glow.Anchored = true
		glow.CanCollide, glow.CanQuery, glow.CanTouch = false, false, false
		glow.Transparency = 1
		glow.Size = Vector3.new(6, 1, 4)
		glow.CFrame = ctx:At(look.Block) * CFrame.new(0, 5.5, 0)
		local light = Instance.new("PointLight")
		light.Color = look.Color
		light.Range = look.LightRange
		light.Brightness = look.LightBrightness
		light.Parent = glow
		local sparks = Instance.new("ParticleEmitter")
		sparks.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		sparks.Color = ColorSequence.new(look.Color :: Color3)
		sparks.LightEmission = 0.7
		sparks.Speed = NumberRange.new(4, 9)
		sparks.SpreadAngle = Vector2.new(25, 25)
		sparks.Lifetime = NumberRange.new(0.8, 1.5)
		sparks.Size = NumberSequence.new(0.6, 0)
		sparks.Rate = look.SparkRate
		sparks.Parent = glow
		glow.Parent = ctx:Folder()
		ctx:Delay(look.SparkSeconds, function()
			sparks.Enabled = false
		end)
		ctx:Delay(look.RewardDelay, function()
			ctx:Reward(ctx:Place("LegendaryChest"))
		end)
	end

	local function finish()
		state.Lit = true
		dropCage()
		refresh()
		card:Done()
		ctx:Banner(text.Finished)
		openChest()
		Rides.open(ctx)
	end

	-- ===== Pemasangan =====

	local function addPractice()
		local info = config.Practice
		local wedge = ctx:BlockNear("Wedge", info.Position)
		local cut = false
		local prompt: ProximityPrompt
		prompt = ctx:Prompt(
			ctx:At(info.Position) * CFrame.new(0, 3, 0),
			{ Action = text.CutWedge.Action, Object = text.CutWedge.Object, Hold = config.CutHold },
			function(player)
				if cut then
					return
				end
				cut = true
				prompt.Enabled = false
				if wedge then
					local parts = Motion.bodies(ctx, info.Mesh, { wedge })
					Motion.pop(ctx, parts, wedge.CFrame, wedge.CFrame.LookVector)
				end
				ctx:Tell(player, text.Practice)
			end
		)
	end

	ctx:LockBeacon()
	gates = Gates.new(ctx, function()
		announce(text.GateOpen)
		refresh()
	end)
	towers = Towers.new(ctx, function()
		announce(if towers.Down() >= towers.Total then text.TowersDown else text.TowerDown)
		refresh()
	end, refresh)
	addPractice()
	wedgePrompt = ctx:Prompt(
		ctx:Place("LastWedge") * CFrame.new(0, 3, 0),
		{ Action = text.LastWedge.Action, Object = text.LastWedge.Object, Hold = config.CutHold },
		dropCage
	)
	for _, name in { "GateNorth", "GateSoutheast", "GateSouthwest" } do
		ctx:Release(name)
	end
	refresh()
	Sides.bram(ctx)
	Sides.mira(ctx)
	ctx:OnProgress("Captain", function(dead: number, total: number)
		if dead >= total then
			captainDied()
		else
			watchCaptain()
		end
	end)
	ctx:Every(config.TickInterval, function()
		if state.Lit then
			return
		end
		watchCaptain()
		if stepNow() == 1 then
			checkClimbed()
		end
	end)
	ctx:Every(config.MarkerInterval, function()
		if not state.Lit and stepNow() <= 2 then
			refresh()
		end
	end)
	ctx:OnLit(finish)

	-- Alat DEV: selesaikan langkah utama yang sedang berjalan.
	local function skip(): boolean
		local step = stepNow()
		if state.Lit or step == 4 then
			return false
		elseif step == 1 then
			gates.Cut(1)
			state.Climbed = true
			refresh()
		elseif step == 2 then
			towers.Fell()
		elseif not state.CaptainDead then
			ctx:DefeatGroup("Captain")
			captainDied()
		else
			dropCage()
		end
		return true
	end
	return { Skip = skip }
end

return TimberfallChute
