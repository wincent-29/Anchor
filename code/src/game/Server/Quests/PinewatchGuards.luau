--!strict
-- Pinewatch Fort: dua side quest. Old Gunner minta sumbu & peluru; Fort Prisoner dikurung sampai kunci dari halaman selatan didapat.
-- Bisa dikerjakan kapan saja, juga setelah Beacon menyala. Tidak pernah wajib bicara dulu.

local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local QuestContext = require(script.Parent.QuestContext)

type Context = QuestContext.Context

local LABEL: WorldLabel.Options = { Height = 2.4, MaxDistance = 60 }
local STEPS = 2

local PinewatchGuards = {}

local function greybox(ctx: Context, name: string, size: Vector3, cframe: CFrame, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.Parent = ctx:Folder()
	return part
end

-- ===== Old Gunner =====

local function startGunner(ctx: Context)
	local text = ctx.Text.Gunner
	local guard = ctx:Guard("OldGunner")
	local card = ctx:Card("OldGunner", text.Title, STEPS)
	local missing: { [string]: Vector3 } = {}
	local prompts: { ProximityPrompt } = {}
	local shown, joined = false, false

	local function refresh()
		shown = true
		local left, marker = 0, nil
		for _, position in missing do
			left += 1
			marker = position
		end
		if left > 0 then
			card:Set({ Step = 1, Objective = text.Collect, Progress = 2 - left, Goal = 2, Marker = marker })
		else
			card:Set({ Step = 2, Objective = text.Return, Marker = guard.Model:GetPivot().Position })
		end
	end

	local function pickup(id: string, info: any, found: string)
		local cframe = ctx:At(info.Position) * CFrame.new(0, info.Size.Y / 2, 0)
		local box = greybox(ctx, id, info.Size, cframe, info.Color)
		WorldLabel.create(box, text[id].Object, LABEL)
		missing[id] = cframe.Position
		local prompt: ProximityPrompt
		prompt = ctx:Prompt(cframe, text[id], function(player)
			if not missing[id] then
				return
			end
			missing[id] = nil
			prompt.Enabled = false
			box:Destroy()
			ctx:Tell(player, found)
			refresh()
		end)
		table.insert(prompts, prompt)
	end
	pickup("Fuse", ctx.Config.Fuse, text.FuseFound)
	pickup("Shot", ctx.Config.Shot, text.ShotFound)

	guard:OnTalk(function()
		if joined then
			return
		end
		if next(missing) == nil then
			joined = true
			guard:Say(text.Join)
			guard:Recruit()
			card:Done()
			return
		end
		guard:Say(if shown then text.Missing else text.Ask)
		refresh()
	end)
	ctx:OnSkip(function(player)
		if joined then
			return false
		elseif next(missing) then
			for _, prompt in prompts do
				ctx:Press(prompt, player)
			end
		else
			guard:Talk(player)
		end
		return true
	end)
end

-- ===== Fort Prisoner =====

type Cell = { Front: { BasePart }, Prompt: CFrame }

-- Kurungan jeruji greybox mengelilingi tawanan; sisi depannya (-Z, ke halaman) yang terbuka.
local function buildCell(ctx: Context, center: CFrame): Cell
	local cell = ctx.Config.Cell
	local front: { BasePart } = {}
	local count = math.floor(cell.Half * 2 / cell.BarGap)
	for side = 0, 3 do
		local frame = center * CFrame.Angles(0, math.rad(side * 90), 0) * CFrame.new(0, 0, -cell.Half)
		local parts: { BasePart } = {}
		for index = 0, count - 1 do -- jeruji sudut dibuat sisi berikutnya
			local x = -cell.Half + index * cell.Half * 2 / count
			local size = Vector3.new(cell.BarWidth, cell.Height, cell.BarWidth)
			table.insert(parts, greybox(ctx, "CellBar", size, frame * CFrame.new(x, cell.Height / 2, 0), cell.Color))
		end
		local wall = greybox(
			ctx,
			"CellWall",
			Vector3.new(cell.Half * 2, cell.Height, cell.BarWidth / 2),
			frame * CFrame.new(0, cell.Height / 2, 0),
			cell.Color
		)
		wall.Transparency = 1
		table.insert(parts, wall)
		if side == 0 then
			front = parts
		end
	end
	local roof = Vector3.new(cell.Half * 2 + 1, cell.BarWidth, cell.Half * 2 + 1)
	greybox(ctx, "CellRoof", roof, center * CFrame.new(0, cell.Height + cell.BarWidth / 2, 0), cell.Color)
	return { Front = front, Prompt = center * CFrame.new(0, cell.Height / 2, -cell.Half) }
end

local function startPrisoner(ctx: Context)
	local config, text = ctx.Config, ctx.Text.Prisoner
	local guard = ctx:Guard("FortPrisoner")
	local card = ctx:Card("FortPrisoner", text.Title, STEPS)
	local place = ctx:Spot("Guard", config.Guards.FortPrisoner.Spot)
	local cell = buildCell(ctx, place)
	local yard = ctx:Spot("Enemy", config.Cell.KeySpot).Position
	local hasKey, freed = false, false
	local prompt: ProximityPrompt

	local function refresh()
		if hasKey then
			card:Set({ Step = 2, Objective = text.Open, Marker = place.Position })
		else
			local dead, total = ctx:Count("YardSouth")
			card:Set({ Step = 1, Objective = text.Key, Progress = dead, Goal = total, Marker = yard })
		end
	end

	local function free()
		if not hasKey or freed then
			return
		end
		freed = true
		prompt.Enabled = false
		local info = TweenInfo.new(config.Cell.OpenSeconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		for _, part in cell.Front do
			part.CanCollide = false
			ctx:Tween(part, info, { CFrame = part.CFrame - Vector3.yAxis * config.Cell.Drop })
		end
		guard:Say(text.Join)
		guard:Recruit()
		card:Done()
	end

	prompt =
		ctx:Prompt(cell.Prompt, { Action = text.Cell.Action, Object = text.Cell.Object, Hold = config.Cell.Hold }, free)
	prompt.Enabled = false

	guard:OnTalk(function()
		if hasKey then
			free()
		elseif not freed then
			guard:Say(text.Ask)
			refresh()
		end
	end)
	ctx:OnProgress("YardSouth", function(dead, total)
		if hasKey or freed then
			return
		end
		if dead >= total then
			hasKey = true
			prompt.Enabled = true
			for _, player in ctx:Visitors() do
				ctx:Tell(player, text.KeyFound)
			end
		end
		refresh()
	end)
	ctx:OnSkip(function()
		if freed then
			return false
		elseif hasKey then
			free()
		else
			ctx:DefeatGroup("YardSouth")
		end
		return true
	end)
end

function PinewatchGuards.start(ctx: Context)
	startGunner(ctx)
	startPrisoner(ctx)
end

return PinewatchGuards
