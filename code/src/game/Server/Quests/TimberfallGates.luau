--!strict
-- Babak 1 Timberfall Chute: tiga gerbang tebing. Potong pasak -> dua ikat kayu meluncur -> barikade hancur untuk seterusnya.
--   local gates = Gates.new(ctx, opened) ; opened() dipanggil tiap satu gerbang hancur
--   gates.AnyOpen(), gates.Spots() (pasak yang belum dipotong, posisi dunia), gates.Cut(nomor)
-- Gerbang yang belum dibuka tetap bisa dibuka kapan saja, juga setelah quest selesai.

local Motion = require(script.Parent.TimberfallMotion)

type Gate = { Info: any, Cut: boolean, Open: boolean, Block: BasePart?, Wall: BasePart?, Prompt: ProximityPrompt? }

local Gates = {}

function Gates.new(ctx: any, opened: () -> ())
	local config, text = ctx.Config, ctx.Text
	local gates: { Gate } = {}

	local function smash(gate: Gate)
		if gate.Open then
			return
		end
		gate.Open = true
		if gate.Wall then
			gate.Wall:Destroy()
		end
		local block = gate.Block
		if block then
			Motion.solid(ctx, { block }, false)
			local base = block.CFrame * CFrame.new(0, -block.Size.Y / 2, 0)
			local parts = Motion.bodies(ctx, gate.Info.BarricadeMesh, { block })
			Motion.burst(ctx, block.CFrame, block.Size)
			Motion.topple(ctx, Motion.group(ctx, parts, base), base.LookVector, config.BarricadeFall, false)
		end
		opened()
	end

	-- Satu ikat kayu dari bibir tebing, menuruni tanjakan, menembus barikade.
	local function dropLog(gate: Gate, info: any, player: Player?)
		local frame = gate.Block
		local pile = ctx:BlockNear("LogPile", info.Position)
		if not frame or not pile then
			smash(gate)
			return
		end
		local slide = config.GateSlide
		local base = frame.CFrame * CFrame.new(0, (pile.Size.Y - frame.Size.Y) / 2, 0)
		local side = if base:PointToObjectSpace(pile.Position).X < 0 then -1 else 1
		local points = { pile.Position }
		for _, point in slide.Points do
			table.insert(points, base * Vector3.new(point.X * side, point.Y, point.Z))
		end
		local parts = Motion.bodies(ctx, info.Mesh, { pile })
		Motion.solid(ctx, { pile }, false)
		Motion.slide(ctx, Motion.group(ctx, parts, pile.CFrame), {
			Points = points,
			Speed = slide.Speed,
			Accel = slide.Accel,
			MaxSpeed = slide.MaxSpeed,
			FadeFrom = slide.FadeFrom,
			HitIndex = slide.HitIndex + 1, -- titik pertama = letak awalnya
			OnHit = function()
				smash(gate)
			end,
			Player = player,
			Done = function()
				Motion.hide(ctx, parts)
			end,
		})
	end

	local function cutGate(gate: Gate, player: Player?)
		if gate.Cut then
			return
		end
		gate.Cut = true
		if gate.Prompt then
			gate.Prompt.Enabled = false
		end
		local wedge = ctx:BlockNear("Wedge", gate.Info.Wedge)
		if wedge then
			local parts = Motion.bodies(ctx, gate.Info.WedgeMesh, { wedge })
			Motion.pop(ctx, parts, wedge.CFrame, wedge.CFrame.LookVector)
		end
		for index, info in gate.Info.Logs do
			ctx:Delay((index - 1) * config.GateSlide.Stagger, function()
				dropLog(gate, info, player)
			end)
		end
	end

	-- Barikade menutup tanjakannya sejak awal, ditambah dinding tak terlihat supaya tidak dilompati.
	local function closeGate(info: any): Gate
		local gate: Gate = { Info = info, Cut = false, Open = false, Block = nil, Wall = nil, Prompt = nil }
		local block = ctx:BlockNear("Barricade", info.Barricade)
		if block then
			Motion.solid(ctx, { block }, true)
			local wall = Instance.new("Part")
			wall.Name = "GateWall"
			wall.Anchored = true
			wall.Transparency = 1
			wall.CanQuery, wall.CanTouch = false, false
			wall.Size = Vector3.new(block.Size.X, config.BarricadeWallHeight, block.Size.Z)
			wall.CFrame = block.CFrame * CFrame.new(0, (block.Size.Y + wall.Size.Y) / 2, 0)
			wall.Parent = ctx:Folder()
			gate.Block, gate.Wall = block, wall
		end
		gate.Prompt = ctx:Prompt(
			ctx:At(info.Wedge) * CFrame.new(0, 3, 0),
			{ Action = text.CutWedge.Action, Object = text.CutWedge.Object, Hold = config.CutHold },
			function(player)
				cutGate(gate, player)
			end
		)
		return gate
	end

	for _, info in config.Gates do
		table.insert(gates, closeGate(info))
	end

	return {
		AnyOpen = function(): boolean
			for _, gate in gates do
				if gate.Open then
					return true
				end
			end
			return false
		end,
		Spots = function(): { Vector3 }
			local spots = {}
			for _, gate in gates do
				if not gate.Cut then
					table.insert(spots, ctx:At(gate.Info.Wedge).Position)
				end
			end
			return spots
		end,
		Cut = function(index: number)
			cutGate(gates[index], nil)
		end,
	}
end

return Gates
