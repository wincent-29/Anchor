--!strict
-- Dua side quest Floodgate Valley, tidak wajib dan boleh kapan saja (juga setelah Beacon menyala):
--   Keeper's Crank (Gatekeeper, G01): engkol cadangannya muncul di deret rumah yang kering lebih dulu; ambil, lalu antar.
--   Mend the Stranded Boat (Boatwright, G02): 3 papan (1 di deret pertama, 2 di alun-alun) -> tarik perahu dari atap ->
--     tambal -> beri tahu dia.
-- Kartunya baru muncul setelah diajak bicara atau ada kemajuan. Bicara dulu tidak wajib.
--   local side = FloodgateSideQuests.install(ctx) ; panggil side.RowDrained("West") dan side.SquareDrained().

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestProps = require(script.Parent.QuestProps)
local QuestContext = require(script.Parent.QuestContext)

type Context = QuestContext.Context

local FloodgateSideQuests = {}

local function installCrank(ctx: Context): (sideName: string) -> ()
	local config, text = ctx.Config.Crank, ctx.Text.Crank
	local card = ctx:Card("Crank", text.Title, 2)
	local keeper = ctx:Guard("Gatekeeper")
	local keeperAt = keeper.Model:GetPivot().Position
	local spot: Vector3? = nil -- letak engkol; nil = belum ada deret yang kering
	local talked, found, done = false, false, false
	local take: ProximityPrompt? = nil

	local function refresh()
		if found then
			card:Set({ Step = 2, Objective = text.Return, Marker = keeperAt })
		elseif talked and spot then
			card:Set({ Step = 1, Objective = text.Find, Marker = ctx:At(spot).Position })
		elseif talked then
			card:Set({ Step = 1, Objective = text.Wait })
		end
	end

	keeper:OnTalk(function()
		if done then
			return
		end
		talked = true
		if found then
			done = true
			card:Done()
			keeper:Say(text.Thanks)
			keeper:Recruit()
			return
		end
		keeper:Say(if spot then text.Remind else text.Ask)
		refresh()
	end)

	ctx:OnSkip(function(player)
		if done then
			return false
		elseif found then
			keeper:Talk(player)
		elseif take then
			ctx:Press(take, player)
		else
			found = true -- deretnya belum kering
			refresh()
		end
		return true
	end)

	return function(sideName)
		if spot or found then
			return
		end
		local at: Vector3 = config.Spots[sideName]
		spot = at
		take = QuestProps.pickup(ctx, "SpareCrank", at, config.Size, config.Color, text.Label, text.Take, function()
			found = true
			refresh()
		end)
		refresh()
	end
end

-- Perahu (kolisi + mesh) meluncur dari atap ke alun-alun. `after` dipanggil setelah diam di lantai.
local function slideBoat(ctx: Context, after: () -> ())
	local config = ctx.Config.Boat
	local block = ctx:BlockNear("Boat", ctx.Plan.Places.StrandedBoat.Position)
	if not block then
		after()
		return
	end
	local start = block.CFrame
	local offsets: { [BasePart]: CFrame } = { [block] = CFrame.identity }
	for _, mesh in ctx:Meshes("StrandedBoat") do
		offsets[mesh] = start:ToObjectSpace(mesh.CFrame)
	end
	ctx:Keep(block)
	block.CanCollide = false -- tidak menimpa pemain di bawahnya
	ctx:Spawn(function()
		local target = start
		for index, key in config.Slide do
			target = start * CFrame.new(key.Offset) * CFrame.Angles(math.rad(key.Pitch), 0, 0)
			local direction = if index == 1 then Enum.EasingDirection.In else Enum.EasingDirection.InOut
			local info = TweenInfo.new(key.Time, Enum.EasingStyle.Sine, direction)
			for part, offset in offsets do
				ctx:Tween(part, info, { CFrame = target * offset })
			end
			task.wait(key.Time)
		end
		after()
		while #ctx:Nearby(target.Position, config.SolidDistance) > 0 do
			task.wait(ctx.Config.StepCheck)
		end
		block.CanCollide = true
	end)
end

local function installBoat(ctx: Context): ((sideName: string) -> (), () -> ())
	local config, text = ctx.Config.Boat, ctx.Text.Boat
	local card = ctx:Card("Boat", text.Title, 4)
	local wright = ctx:Guard("Boatwright")
	local wrightAt = wright.Model:GetPivot().Position
	local goal = #config.SquarePlanks + 1
	local planks: { Vector3 } = {} -- papan yang sudah muncul & belum diambil
	local count = 0
	local rowSpawned, squareSpawned = false, false
	local talked, done = false, false
	local stage: "Planks" | "Pull" | "Sliding" | "Patch" | "Return" = "Planks"
	local plankPrompts: { ProximityPrompt } = {}
	local current: ProximityPrompt? = nil -- tombol langkah Pull / Patch

	local function refresh()
		if done or (not talked and count == 0) then
			return
		end
		if stage == "Planks" then
			local next = planks[1]
			card:Set({
				Step = 1,
				Objective = text.Planks,
				Progress = count,
				Goal = goal,
				Marker = if next then ctx:At(next).Position else nil,
			})
		elseif stage == "Pull" then
			card:Set({ Step = 2, Objective = text.Pull, Marker = ctx:At(config.RopeSpot).Position })
		elseif stage == "Sliding" then
			card:Set({ Step = 2, Objective = text.Sliding })
		elseif stage == "Patch" then
			card:Set({ Step = 3, Objective = text.Patch, Marker = ctx:At(config.PatchSpot).Position })
		else
			card:Set({ Step = 4, Objective = text.Return, Marker = wrightAt })
		end
	end

	local function startPatch()
		stage = "Patch"
		refresh()
		local size: Vector3 = config.PlankSize
		local pile: { Part } = {}
		for index = 1, goal do
			local at = ctx:At(config.PatchSpot + Vector3.yAxis * size.Y * (index - 0.5))
			table.insert(pile, QuestProps.block(ctx, "PlankPile", at, size, config.PlankColor))
		end
		local prompt: ProximityPrompt
		prompt = ctx:Prompt(ctx:At(config.PatchSpot + Vector3.yAxis * 3), {
			Action = text.Hull.Action,
			Object = text.Hull.Object,
			Hold = config.PatchHold,
		}, function()
			prompt.Enabled = false
			local burst = QuestProps.glow(pile[1], Config.IslandQuests.Shared.Pickup)
			burst:Emit(config.PatchBurst)
			burst.Enabled = false
			for _, plank in pile do
				plank.Transparency = 1
			end
			ctx:Delay(burst.Lifetime.Max, function()
				pile[1]:Destroy()
			end)
			stage = "Return"
			refresh()
		end)
		current = prompt
	end

	local function startPull()
		stage = "Pull"
		refresh()
		local length, width = config.RopeLength, config.RopeWidth
		local rope = QuestProps.block(
			ctx,
			"BoatRope",
			ctx:At(config.RopeSpot + Vector3.yAxis * (2 + length / 2)),
			Vector3.new(width, length, width),
			config.RopeColor
		)
		local prompt: ProximityPrompt
		prompt = ctx:Prompt(ctx:At(config.RopeSpot + Vector3.yAxis * 3), {
			Action = text.Rope.Action,
			Object = text.Rope.Object,
			Hold = config.RopeHold,
		}, function()
			prompt.Enabled = false
			rope:Destroy()
			stage = "Sliding"
			refresh()
			slideBoat(ctx, startPatch)
		end)
		current = prompt
	end

	local function addPlank(spot: Vector3)
		table.insert(planks, spot)
		local prompt = QuestProps.pickup(
			ctx,
			"LoosePlank",
			spot,
			config.PlankSize,
			config.PlankColor,
			text.PlankLabel,
			text.Take,
			function()
				local index = table.find(planks, spot)
				if index then
					table.remove(planks, index)
				end
				count += 1
				if stage ~= "Planks" then
					return
				elseif count >= goal then
					startPull()
				else
					refresh()
				end
			end
		)
		table.insert(plankPrompts, prompt)
	end

	wright:OnTalk(function()
		if done then
			return
		end
		if stage == "Return" then
			done = true
			card:Done()
			wright:Say(text.Thanks)
			wright:Recruit()
			return
		end
		wright:Say(if talked then text.Remind else text.Ask)
		talked = true
		refresh()
	end)

	ctx:OnSkip(function(player)
		if done then
			return false
		elseif stage == "Planks" then
			for _, prompt in plankPrompts do
				ctx:Press(prompt, player)
			end
			if stage == "Planks" then -- sisanya masih di bawah air
				count = goal
				startPull()
			end
		elseif stage == "Return" then
			wright:Talk(player)
		elseif current then
			ctx:Press(current, player) -- perahu yang masih meluncur: ditunggu saja
		end
		return true
	end)

	local function onRow(sideName: string)
		if not rowSpawned then
			rowSpawned = true
			addPlank(config.RowPlanks[sideName])
			refresh()
		end
	end
	local function onSquare()
		if not squareSpawned then
			squareSpawned = true
			for _, spot in config.SquarePlanks do
				addPlank(spot)
			end
			refresh()
		end
	end
	return onRow, onSquare
end

export type SideQuests = { RowDrained: (sideName: string) -> (), SquareDrained: () -> () }

function FloodgateSideQuests.install(ctx: Context): SideQuests
	local showCrank = installCrank(ctx)
	local showRowPlank, showSquarePlanks = installBoat(ctx)
	return {
		RowDrained = function(sideName)
			showCrank(sideName)
			showRowPlank(sideName)
		end,
		SquareDrained = showSquarePlanks,
	}
end

return FloodgateSideQuests
