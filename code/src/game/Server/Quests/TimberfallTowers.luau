--!strict
-- Babak 2 Timberfall Chute: menara derek yang mengikat sangkar Beacon. `TowersNeeded` dari tiga diundi tiap kunjungan; kabel
-- menara sisanya tidak terpasang dan stasiunnya tidak bisa dipakai. Pindahkan rel -> lepas kayu -> menara runtuh, kabel putus.
-- Kayu yang dilepas sebelum rel dipindah jatuh ke arah laut lalu diganti.
--   local towers = Towers.new(ctx, fallen, changed) ; fallen() tiap menara runtuh, changed() tiap penanda perlu dihitung ulang
--   towers.Total, towers.Down(), towers.Spots(), towers.ReleaseEnemies(), towers.SetActive(on), towers.SnapCables(), towers.Fell()

local Motion = require(script.Parent.TimberfallMotion)

local FLAT = Vector3.new(1, 0, 1)

type Tower = {
	Info: any,
	Switched: boolean,
	Rolling: boolean,
	Down: boolean,
	SwitchPrompt: ProximityPrompt?,
	LogPrompt: ProximityPrompt?,
	LogBlock: BasePart?,
	Log: Motion.Group?,
}

local Towers = {}

local function flatUnit(vector: Vector3): Vector3
	local flat = vector * FLAT
	return if flat.Magnitude > 0.01 then flat.Unit else Vector3.zAxis
end

function Towers.new(ctx: any, fallen: () -> (), changed: () -> ())
	local config, text = ctx.Config, ctx.Text
	local towers: { Tower } = {} -- hanya yang terundi
	local active = false

	local function refreshPrompts()
		for _, tower in towers do
			local usable = active and not tower.Down
			if tower.SwitchPrompt then
				tower.SwitchPrompt.Enabled = usable and not tower.Switched
			end
			if tower.LogPrompt then
				tower.LogPrompt.Enabled = usable and not tower.Rolling
			end
		end
	end

	local function dropCable(info: any, animated: boolean)
		local block: BasePart? = ctx:BlockNear("Cable", info.Cable)
		if not block then
			return
		end
		local parts = Motion.bodies(ctx, info.CableMesh, { block })
		if not animated then
			Motion.hide(ctx, parts)
			return
		end
		local half = Vector3.new(0, 0, block.Size.Z / 2)
		local a, b = block.CFrame * half, block.CFrame * -half
		local cage = ctx:Place("Beacon").Position * FLAT
		local pin = if (a * FLAT - cage).Magnitude < (b * FLAT - cage).Magnitude then a else b
		local group = Motion.group(ctx, parts, CFrame.new(pin))
		Motion.topple(ctx, group, flatUnit(block.Position - pin), config.CableFall, true)
	end

	-- Semua balok & mesh satu menara.
	local function towerParts(info: any): ({ BasePart }, { BasePart })
		local axis = ctx:At(info.Position).Position * FLAT
		local blocks: { BasePart } = {}
		for _, name in { "Post", "TowerDeck", "Cable" } do
			for _, part in ctx:Blocks(name) do
				if (part.Position * FLAT - axis).Magnitude <= config.TowerRadius then
					table.insert(blocks, part)
				end
			end
		end
		return blocks, Motion.bodies(ctx, info.Mesh, blocks)
	end

	local function collapse(tower: Tower, player: Player?)
		if tower.Down then
			return
		end
		tower.Down = true
		local info = tower.Info
		local base: CFrame = ctx:At(info.Position)
		local direction = flatUnit(base.Position - ctx:At(info.Log).Position)
		local blocks, parts = towerParts(info)
		Motion.solid(ctx, blocks, false)
		local moving = table.clone(parts)
		if tower.Log then
			table.move(tower.Log.Parts, 1, #tower.Log.Parts, #moving + 1, moving)
		end
		local width = config.TowerRadius * 2
		Motion.burst(ctx, base, Vector3.new(width, 2, width))
		Motion.strike(base.Position, config.TowerHit, player, {})
		Motion.topple(ctx, Motion.group(ctx, moving, base), direction, config.TowerFall, false)
		dropCable(info, true)
		fallen()
	end

	-- Rel belum dipindah: kayu jatuh ke arah laut, lalu diganti.
	local function missTower(tower: Tower, block: BasePart, group: Motion.Group, player: Player)
		local slide = config.MissSlide
		local station = ctx:BlockNear("ChuteRail", tower.Info.SeaRail)
		local outward: Vector3 = block.Position - ctx.Top.Position
		local rail: Vector3 = if station then station.CFrame.LookVector else outward
		-- Rel laut menunjuk keluar dari tengah pulau.
		local direction = flatUnit(if rail:Dot(outward) < 0 then -rail else rail)
		local points = { block.Position }
		for _, point in slide.Points do
			table.insert(points, block.Position + direction * point.X + Vector3.yAxis * point.Y)
		end
		ctx:Tell(player, text.Missed)
		Motion.slide(ctx, group, {
			Points = points,
			Speed = slide.Speed,
			Accel = slide.Accel,
			MaxSpeed = slide.MaxSpeed,
			FadeFrom = slide.FadeFrom,
			Player = player,
		})
		ctx:Delay(config.MissReplaceSeconds, function()
			tower.Rolling = false
			if tower.Down then
				return
			end
			Motion.move(group, group.Pivot)
			Motion.fade(group, 0)
			if #ctx:Nearby(block.Position, config.ReplaceClearance) == 0 then
				Motion.solid(ctx, { block }, true)
			end
			refreshPrompts()
		end)
	end

	local function releaseLog(tower: Tower, player: Player)
		if tower.Rolling or tower.Down then
			return
		end
		tower.Rolling = true
		refreshPrompts()
		local block, group = tower.LogBlock, tower.Log
		if not block or not group then
			if tower.Switched then
				collapse(tower, player)
			else
				tower.Rolling = false
				refreshPrompts()
			end
			return
		end
		Motion.solid(ctx, { block }, false)
		if not tower.Switched then
			missTower(tower, block, group, player)
			return
		end
		local slide = config.ChuteSlide
		local target = ctx:At(tower.Info.Position).Position
		local away = (target - block.Position) * FLAT
		local length = away.Magnitude - slide.StopShort
		Motion.slide(ctx, group, {
			Points = Motion.trace(ctx, block.Position, away.Unit, length, slide.TraceStep),
			Speed = slide.Speed,
			Accel = slide.Accel,
			MaxSpeed = slide.MaxSpeed,
			Radius = slide.Radius,
			Player = player,
			Done = function()
				collapse(tower, player)
			end,
		})
	end

	-- Tuas & papan panahnya berputar setengah lingkaran.
	local function switchTrack(tower: Tower, player: Player?)
		if tower.Switched then
			return
		end
		tower.Switched = true
		local block = ctx:BlockNear("Switch", tower.Info.Switch)
		if block then
			local group = Motion.group(ctx, Motion.bodies(ctx, tower.Info.SwitchMesh, { block }), block.CFrame)
			Motion.run(ctx, config.SwitchSeconds, function(alpha)
				Motion.move(group, group.Pivot * CFrame.Angles(0, math.pi * alpha, 0))
			end)
		end
		if player then
			ctx:Tell(player, text.TrackSet)
		end
		refreshPrompts()
		changed()
	end

	local function addTower(info: any): Tower
		local tower: Tower = {
			Info = info,
			Switched = false,
			Rolling = false,
			Down = false,
			SwitchPrompt = nil,
			LogPrompt = nil,
			LogBlock = ctx:BlockNear("LogPile", info.Log),
			Log = nil,
		}
		local block = tower.LogBlock
		if block then
			tower.Log = Motion.group(ctx, Motion.bodies(ctx, info.LogMesh, { block }), block.CFrame)
		end
		tower.SwitchPrompt = ctx:Prompt(
			ctx:At(info.Switch) * CFrame.new(0, 3, 0),
			{ Action = text.Switch.Action, Object = text.Switch.Object, Hold = config.SwitchHold },
			function(player)
				switchTrack(tower, player)
			end
		)
		tower.LogPrompt = ctx:Prompt(ctx:At(info.Log) * CFrame.new(0, 3, 0), {
			Action = text.Release.Action,
			Object = text.Release.Object,
			Hold = config.CutHold,
			Distance = config.LogPromptDistance,
		}, function(player)
			releaseLog(tower, player)
		end)
		return tower
	end

	-- Undi menara yang mengikat sangkar; kabel sisanya tidak terpasang.
	local function drawTowers()
		local pool = table.clone(config.Towers)
		ctx.Random:Shuffle(pool)
		for index, info in pool do
			if index <= config.TowersNeeded then
				table.insert(towers, addTower(info))
			else
				dropCable(info, false)
			end
		end
	end

	drawTowers()
	refreshPrompts()

	return {
		Total = #towers,
		Down = function(): number
			local count = 0
			for _, tower in towers do
				if tower.Down then
					count += 1
				end
			end
			return count
		end,
		Spots = function(): { Vector3 }
			local spots = {}
			for _, tower in towers do
				if not tower.Down then
					local spot = if tower.Switched then tower.Info.Log else tower.Info.Switch
					table.insert(spots, ctx:At(spot).Position)
				end
			end
			return spots
		end,
		ReleaseEnemies = function()
			for _, tower in towers do
				ctx:Release(tower.Info.Group)
			end
		end,
		SetActive = function(on: boolean)
			active = on
			refreshPrompts()
		end,
		-- Beacon dipaksa menyala: kabel yang masih tegang ikut jatuh.
		SnapCables = function()
			for _, tower in towers do
				if not tower.Down then
					dropCable(tower.Info, true)
				end
			end
		end,
		-- Alat DEV: runtuhkan semuanya sekarang.
		Fell = function()
			for _, tower in towers do
				switchTrack(tower, nil)
				collapse(tower, nil)
			end
		end,
	}
end

return Towers
