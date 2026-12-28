--!strict
-- Side quest Timberfall Chute, boleh kapan saja (juga setelah Beacon menyala):
--   Sides.bram(ctx) : 3 Raider di Sawmill Yard -> potong tali katrol -> Bram turun dari atap -> ajak bicara, ikut
--   Sides.mira(ctx) : potong 2 pasak -> kayu menggelinding, tangga terbuka -> ajak bicara (di atas, atau Mira turun sendiri)
-- Kartunya muncul saat NPC-nya memanggil pemain yang mendekat atau saat langkah pertamanya maju.

local Motion = require(script.Parent.TimberfallMotion)

local Sides = {}

-- NPC memanggil pemain pertama yang mendekat (mereka di atap / menara, jadi belum bisa diajak bicara).
local function hail(ctx: any, spot: CFrame, callback: () -> ())
	local called = false
	ctx:Every(1, function()
		if not called and #ctx:Nearby(spot.Position, ctx.Config.HailDistance) > 0 then
			called = true
			callback()
		end
	end)
end

local function stand(ctx: any, guard: any, position: Vector3)
	guard.Model:PivotTo(ctx:At(position) * CFrame.new(0, ctx.Config.GuardHeight, 0))
end

-- Memindahkan guard lewat titik-titik Plan.
local function lower(ctx: any, guard: any, from: Vector3, path: { Vector3 }, seconds: number, done: () -> ())
	local points = { from }
	for _, point in path do
		table.insert(points, point)
	end
	Motion.run(ctx, seconds, function(alpha)
		if not guard.Model.Parent then
			return -- sudah ikut & menghilang
		end
		local place = alpha * (#points - 1) + 1
		local index = math.min(math.floor(place), #points - 1)
		stand(ctx, guard, points[index]:Lerp(points[index + 1], place - index))
	end, done)
end

-- ===== Sawyer Bram =====

local function buildRope(ctx: any): { BasePart }
	local look = ctx.Config.Bram
	local rope = Instance.new("Part")
	rope.Name = "HoistRope"
	rope.Material = Enum.Material.Fabric
	rope.Color = look.RopeColor
	rope.Size = Vector3.new(look.RopeWidth, look.RopeHeight, look.RopeWidth)
	rope.CFrame = ctx:At(look.Rope) * CFrame.new(0, look.RopeHeight / 2, 0)
	local peg = Instance.new("Part")
	peg.Name = "HoistPeg"
	peg.Material = Enum.Material.Wood
	peg.Color = look.PegColor
	peg.Size = look.PegSize
	peg.CFrame = ctx:At(look.Rope) * CFrame.new(0, look.PegSize.Y / 2, 0)
	for _, part in { rope, peg } do
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Parent = ctx:Folder()
	end
	return { rope }
end

function Sides.bram(ctx: any)
	local look, text = ctx.Config.Bram, ctx.Text.Bram
	local guard = ctx:Guard("SawyerBram")
	local card = ctx:Card("Bram", text.Title, 3)
	local yard: Vector3 = ctx:Spot("Enemy", "E33").Position
	local shown, cut, free, joined = false, false, false, false
	local rope = buildRope(ctx)
	guard.Prompt.Enabled = false
	stand(ctx, guard, look.Roof)

	local function refresh()
		if not shown or joined then
			return
		end
		local dead, total = ctx:Count("Sawmill")
		if cut then
			card:Set({ Step = 3, Objective = text.Talk, Marker = guard.Model:GetPivot().Position })
		elseif dead < total then
			card:Set({ Step = 1, Objective = text.Raiders, Progress = dead, Goal = total, Marker = yard })
		else
			card:Set({ Step = 2, Objective = text.Rope, Marker = ctx:At(look.Rope).Position })
		end
	end
	local function reveal()
		shown = true
		refresh()
	end

	local prompt: ProximityPrompt
	prompt = ctx:Prompt(
		ctx:At(look.Rope) * CFrame.new(0, 2.5, 0),
		{ Action = text.Cut.Action, Object = text.Cut.Object, Hold = ctx.Config.CutHold },
		function(player)
			local dead, total = ctx:Count("Sawmill")
			reveal()
			if cut then
				return
			elseif dead < total then
				ctx:Tell(player, text.Busy)
				return
			end
			cut = true
			prompt.Enabled = false
			Motion.hide(ctx, rope)
			lower(ctx, guard, look.Roof, look.Path, look.LowerSeconds, function()
				free = true
				guard.Prompt.Enabled = true
				guard:Say(text.Lowered)
				refresh()
			end)
		end
	)
	ctx:OnProgress("Sawmill", reveal)
	hail(ctx, ctx:At(look.Roof), function()
		if not cut then
			guard:Say(text.Hail)
		end
		reveal()
	end)
	guard:OnTalk(function()
		if free and not joined then
			joined = true
			guard:Say(text.Join)
			guard:Recruit()
			card:Done()
		end
	end)
	ctx:OnSkip(function(player)
		local dead, total = ctx:Count("Sawmill")
		if joined then
			return false
		elseif dead < total and not cut then
			ctx:DefeatGroup("Sawmill")
		elseif not cut then
			ctx:Press(prompt, player)
		else
			guard:Talk(player) -- masih turun dari atap: ditunggu saja
		end
		return true
	end)
	ctx:Release("Sawmill")
end

-- ===== Lookout Mira =====

-- Tangga tak terlihat yang bisa dipanjat, menempel pada mesh tangganya; lantai menara dibersihkan dari penghalang.
local function openLadder(ctx: any)
	local look = ctx.Config.Mira
	local deck = ctx:BlockNear("LookoutDeck", look.Deck)
	if not deck then
		return
	end
	local ladder = Instance.new("TrussPart")
	ladder.Name = "MiraLadder"
	ladder.Anchored = true
	ladder.Transparency = 1
	ladder.CanQuery = false
	ladder.Size = Vector3.new(2, look.Ladder.Height, 2)
	ladder.CFrame = deck.CFrame * CFrame.new(look.Ladder.Offset)
	ladder.Parent = ctx:Folder()
	local posts = {}
	for _, post in ctx:Blocks("Post") do
		local offset = deck.CFrame:PointToObjectSpace(post.Position)
		if math.abs(offset.X) < deck.Size.X / 2 and math.abs(offset.Z) < deck.Size.Z / 2 then
			table.insert(posts, post)
		end
	end
	Motion.clearBarriers(ctx, posts)
end

-- Pasak satu kayu dipotong: pasaknya terpental, kayunya menggelinding menjauhi menara.
local function rollLog(ctx: any, entry: any, player: Player)
	local look = ctx.Config.Mira
	local out = ctx:At(entry.Log).Position - ctx:At(look.Deck).Position
	local deck = ctx:BlockNear("LookoutDeck", look.Deck)
	local direction = if deck then deck.CFrame.RightVector else (out * Vector3.new(1, 0, 1)).Unit
	local wedge = ctx:BlockNear("Wedge", entry.Wedge)
	if wedge then
		Motion.pop(ctx, Motion.bodies(ctx, entry.WedgeMesh, { wedge }), wedge.CFrame, direction)
	end
	local log = ctx:BlockNear("LogPile", entry.Log)
	if not log then
		return
	end
	Motion.solid(ctx, { log }, false)
	local parts = Motion.bodies(ctx, entry.Mesh, { log })
	Motion.burst(ctx, wedge and wedge.CFrame or log.CFrame, log.Size)
	Motion.slide(ctx, Motion.group(ctx, parts, log.CFrame), {
		Points = Motion.trace(ctx, log.Position, direction, look.Roll.Length, look.Roll.TraceStep),
		Speed = look.Roll.Speed,
		Accel = look.Roll.Accel,
		MaxSpeed = look.Roll.MaxSpeed,
		Radius = look.Roll.Radius,
		FadeFrom = look.Roll.FadeFrom,
		Player = player,
		Done = function()
			Motion.hide(ctx, parts)
		end,
	})
end

function Sides.mira(ctx: any)
	local look, text = ctx.Config.Mira, ctx.Text.Mira
	local guard = ctx:Guard("LookoutMira")
	local card = ctx:Card("Mira", text.Title, 2)
	local shown, joined, cuts = false, false, 0
	local wedges: { [number]: Vector3 } = {}
	local prompts: { ProximityPrompt } = {}
	guard.Prompt.Enabled = false

	local function refresh()
		if not shown or joined then
			return
		end
		if cuts < #look.Logs then
			local _, marker = next(wedges)
			card:Set({ Step = 1, Objective = text.Wedges, Progress = cuts, Goal = #look.Logs, Marker = marker })
		else
			card:Set({ Step = 2, Objective = text.Talk, Marker = guard.Model:GetPivot().Position })
		end
	end
	local function comeDown()
		if joined then
			return
		end
		guard:Say(text.Down)
		local from = ctx.Top:PointToObjectSpace(guard.Model:GetPivot().Position)
		lower(ctx, guard, from - Vector3.yAxis * ctx.Config.GuardHeight, look.Path, look.LowerSeconds, refresh)
	end
	local function clear()
		openLadder(ctx)
		guard.Prompt.Enabled = true
		guard:Say(text.Clear)
		ctx:Delay(look.ComeDownAfter, comeDown)
	end

	for index, entry in look.Logs do
		local spot = ctx:At(entry.Wedge) * CFrame.new(0, 2, 0)
		wedges[index] = spot.Position
		local prompt: ProximityPrompt
		prompt = ctx:Prompt(
			spot,
			{ Action = text.Cut.Action, Object = text.Cut.Object, Hold = ctx.Config.CutHold },
			function(player)
				if not wedges[index] then
					return
				end
				wedges[index] = nil
				prompt.Enabled = false
				cuts += 1
				shown = true
				rollLog(ctx, entry, player)
				if cuts >= #look.Logs then
					clear()
				end
				refresh()
			end
		)
		table.insert(prompts, prompt)
	end
	ctx:OnSkip(function(player)
		if joined then
			return false
		end
		for index, prompt in prompts do
			if wedges[index] then
				ctx:Press(prompt, player)
				return true
			end
		end
		guard:Talk(player)
		return true
	end)
	hail(ctx, ctx:At(look.Deck), function()
		if cuts < #look.Logs then
			guard:Say(text.Hail)
		end
		shown = true
		refresh()
	end)
	guard:OnTalk(function()
		if cuts >= #look.Logs and not joined then
			joined = true
			guard:Say(text.Join)
			guard:Recruit()
			card:Done()
		end
	end)
end

return Sides
