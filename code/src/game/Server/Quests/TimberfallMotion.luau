--!strict
-- Gerak benda Timberfall Chute: kelompok mesh yang bergerak kaku bersama, kayu meluncur, benda roboh, pasak terpental, debu.
--   Motion.bodies(ctx, "Wedge1", blocks) -> mesh-nya, atau baloknya sendiri bila model pulau tidak terpasang
--   Motion.group(ctx, parts, pivot) -> Group ; Motion.move(group, cframe), Motion.fade(group, 0..1)
--   Motion.solid(ctx, blocks, on) -> kolisi balok + penghalang tak terlihat (IslandLayout "Barrier") di atasnya
--   Motion.slide(ctx, group, spec), Motion.topple(ctx, group, arah, spec, selesai), Motion.pop(ctx, parts, pivot, arah)
--   Motion.trace(ctx, asal, arah, jarak, langkah) -> titik-titik yang mengikuti tinggi lantai
-- Semua angka dari Config.IslandQuests; semua benda lewat ctx, jadi kembali seperti semula saat quest diulang.

local RunService = game:GetService("RunService")

local CombatService = require(script.Parent.Parent.Services.CombatService)
local Surface = require(script.Parent.Parent.World.Surface)

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local LOOK = 3 -- arah kayu dirata-ratakan sejauh ini ke depan & belakang, supaya tidak menyentak di tekukan (studs)
local SAME_SPOT = 0.1
local UP = Vector3.yAxis

export type Group = { Parts: { BasePart }, Offsets: { CFrame }, Looks: { number }, Pivot: CFrame }
export type Slide = {
	Points: { Vector3 }, -- lintasan pusat kayu di dunia
	Speed: number,
	Accel: number,
	MaxSpeed: number,
	Radius: number?, -- diisi = berguling; kosong = meluncur mengikuti kemiringan
	FadeFrom: number?,
	HitIndex: number?, -- OnHit dipanggil saat melewati titik ini
	OnHit: (() -> ())?,
	Player: Player?, -- yang memicunya (mendapat hasil musuh yang tersapu)
	Done: (() -> ())?,
}
export type Topple = { Tilt: number, Sink: number, Seconds: number }

local Motion = {}

-- Memanggil step(dt) sampai mengembalikan true.
function Motion.loop(ctx: any, interval: number, step: (dt: number) -> boolean)
	local last = os.clock()
	local connection: RBXScriptConnection
	connection = ctx:Add(RunService.Heartbeat:Connect(function()
		local now = os.clock()
		if now - last < interval then
			return
		end
		local dt = now - last
		last = now
		if step(dt) then
			connection:Disconnect()
		end
	end))
end

function Motion.run(ctx: any, seconds: number, step: (alpha: number) -> (), done: (() -> ())?)
	local elapsed = 0
	Motion.loop(ctx, ctx.Config.FrameTime, function(dt)
		elapsed += dt
		local alpha = math.min(elapsed / seconds, 1)
		step(alpha)
		if alpha >= 1 and done then
			done()
		end
		return alpha >= 1
	end)
end

function Motion.bodies(ctx: any, prefix: string, blocks: { BasePart }): { BasePart }
	local meshes = ctx:Meshes(prefix)
	return if #meshes > 0 then meshes else blocks
end

function Motion.group(ctx: any, parts: { BasePart }, pivot: CFrame): Group
	local group: Group = { Parts = parts, Offsets = {}, Looks = {}, Pivot = pivot }
	for index, part in parts do
		ctx:Keep(part)
		group.Offsets[index] = pivot:ToObjectSpace(part.CFrame)
		group.Looks[index] = part.Transparency
	end
	return group
end

function Motion.move(group: Group, pivot: CFrame)
	for index, part in group.Parts do
		part.CFrame = pivot * group.Offsets[index]
	end
end

function Motion.fade(group: Group, alpha: number)
	for index, part in group.Parts do
		local look = group.Looks[index]
		part.Transparency = look + (1 - look) * alpha
	end
end

function Motion.hide(ctx: any, parts: { BasePart })
	for _, part in parts do
		ctx:Hide(part)
	end
end

-- Penghalang di atas balok sesumbu dengan baloknya.
local function barriersOver(ctx: any, blocks: { BasePart }): { BasePart }
	local list = {}
	for _, barrier in ctx:Blocks("Barrier") do
		for _, block in blocks do
			local offset = barrier.Position - block.Position
			if Vector2.new(offset.X, offset.Z).Magnitude < SAME_SPOT and offset.Y > 0 then
				table.insert(list, barrier)
				break
			end
		end
	end
	return list
end

function Motion.clearBarriers(ctx: any, blocks: { BasePart })
	for _, barrier in barriersOver(ctx, blocks) do
		ctx:Keep(barrier)
		barrier.CanCollide = false
	end
end

function Motion.solid(ctx: any, blocks: { BasePart }, on: boolean)
	for _, block in blocks do
		ctx:Keep(block)
		block.CanCollide = on
		block.CanQuery = on
	end
	for _, barrier in barriersOver(ctx, blocks) do
		ctx:Keep(barrier)
		barrier.CanCollide = on
	end
end

-- Titik di atas lantai sepanjang garis lurus; `from` = pusat benda, jaraknya ke lantai dipertahankan.
function Motion.trace(ctx: any, from: Vector3, direction: Vector3, length: number, step: number): { Vector3 }
	local floor = Surface.find(ctx.Ground, from).Y
	local rest = from.Y - floor
	local points = { from }
	local travelled = 0
	while travelled < length do
		travelled = math.min(travelled + step, length)
		local spot = from + direction * travelled
		floor = Surface.find(ctx.Ground, Vector3.new(spot.X, floor, spot.Z)).Y
		table.insert(points, Vector3.new(spot.X, floor + rest, spot.Z))
	end
	return points
end

-- ===== Efek =====

local function dust(ctx: any, cframe: CFrame, size: Vector3)
	local look = ctx.Config.Burst
	local holder = Instance.new("Part")
	holder.Name = "Dust"
	holder.Anchored = true
	holder.CanCollide, holder.CanQuery, holder.CanTouch = false, false, false
	holder.Transparency = 1
	holder.Size = size
	holder.CFrame = cframe
	local puff = Instance.new("ParticleEmitter")
	puff.Texture = SMOKE
	puff.Color = ColorSequence.new(look.DustColor :: Color3)
	puff.EmissionDirection = Enum.NormalId.Top
	puff.SpreadAngle = Vector2.new(55, 55)
	puff.Speed = NumberRange.new(5, 14)
	puff.Drag = 2
	puff.Lifetime = NumberRange.new(look.Life * 0.6, look.Life)
	puff.Size = NumberSequence.new(look.DustSize * 0.35, look.DustSize)
	puff.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	puff.Rotation = NumberRange.new(0, 360)
	puff.Rate = look.Rate
	puff.Parent = holder
	holder.Parent = ctx:Folder()
	ctx:Delay(look.Seconds, function()
		puff.Enabled = false
	end)
	ctx:Delay(look.Seconds + look.Life, function()
		holder:Destroy()
	end)
end

-- Serpihan kayu kecil yang terlempar lalu jatuh.
local function splinters(ctx: any, cframe: CFrame, size: Vector3)
	local look = ctx.Config.Burst
	local random: Random = ctx.Random
	local pieces: { { Part: Part, Start: Vector3, Velocity: Vector3, Spin: Vector3 } } = {}
	for _ = 1, look.Splinters do
		local piece = Instance.new("Part")
		piece.Name = "Splinter"
		piece.Anchored = true
		piece.CanCollide, piece.CanQuery, piece.CanTouch = false, false, false
		piece.CastShadow = false
		piece.Material = Enum.Material.Wood
		piece.Color = look.SplinterColor
		piece.Size = look.SplinterSize * random:NextNumber(0.6, 1.3)
		local start = cframe
			* Vector3.new(random:NextNumber(-0.4, 0.4) * size.X, 0, random:NextNumber(-0.4, 0.4) * size.Z)
		local out = Vector3.new(random:NextNumber(-1, 1), random:NextNumber(0.7, 1.4), random:NextNumber(-1, 1))
		piece.CFrame = CFrame.new(start)
		piece.Parent = ctx:Folder()
		table.insert(pieces, {
			Part = piece,
			Start = start,
			Velocity = out * look.SplinterSpeed * random:NextNumber(0.6, 1),
			Spin = random:NextUnitVector() * random:NextNumber(6, 14),
		})
	end
	Motion.run(ctx, look.SplinterSeconds, function(alpha)
		local t = alpha * look.SplinterSeconds
		for _, piece in pieces do
			local position = piece.Start + piece.Velocity * t - Vector3.yAxis * (look.Gravity * t * t / 2)
			local turn = piece.Spin * t
			piece.Part.CFrame = CFrame.new(position) * CFrame.fromEulerAnglesXYZ(turn.X, turn.Y, turn.Z)
		end
	end, function()
		for _, piece in pieces do
			piece.Part:Destroy()
		end
	end)
end

function Motion.burst(ctx: any, cframe: CFrame, size: Vector3)
	dust(ctx, cframe, size)
	splinters(ctx, cframe, size)
end

-- ===== Musuh yang tersapu =====

-- `struck` = musuh yang sudah kena sapuan yang sama. Pemain tidak pernah terluka.
function Motion.strike(
	position: Vector3,
	hit: { Radius: number, Damage: number },
	player: Player?,
	struck: { [Model]: boolean }
)
	local attacker = if player and player.Parent then player else nil
	for _, model in CombatService:GetModels("Enemy") do
		local root = model.PrimaryPart
		if
			root
			and not struck[model]
			and CombatService:IsKind(model, "Land")
			and (root.Position - position).Magnitude <= hit.Radius
		then
			struck[model] = true
			CombatService:Damage(model, hit.Damage, { Position = root.Position, Attacker = attacker })
		end
	end
end

-- ===== Gerak =====

local function sampler(points: { Vector3 }): ((distance: number) -> Vector3, number, { number })
	local marks = { 0 }
	for index = 2, #points do
		marks[index] = marks[index - 1] + (points[index] - points[index - 1]).Magnitude
	end
	local total = marks[#marks]
	return function(distance: number): Vector3
		distance = math.clamp(distance, 0, total)
		for index = 2, #points do
			if distance <= marks[index] then
				local span = marks[index] - marks[index - 1]
				local alpha = if span > 0 then (distance - marks[index - 1]) / span else 1
				return points[index - 1]:Lerp(points[index], alpha)
			end
		end
		return points[#points]
	end,
		total,
		marks
end

function Motion.slide(ctx: any, group: Group, spec: Slide)
	local at, total, marks = sampler(spec.Points)
	local hitAt = if spec.HitIndex then marks[spec.HitIndex] else math.huge
	local travelled, speed = 0, spec.Speed
	local base = group.Pivot.Rotation
	local flat = Vector3.zAxis
	local struck: { [Model]: boolean } = {}
	Motion.loop(ctx, ctx.Config.FrameTime, function(dt)
		travelled = math.min(travelled + speed * dt, total)
		speed = math.min(speed + spec.Accel * dt, spec.MaxSpeed)
		local position = at(travelled)
		local along = at(travelled + LOOK) - at(travelled - LOOK)
		local level = along * Vector3.new(1, 0, 1)
		if level.Magnitude > 0.01 then
			flat = level.Unit
		end
		-- Sumbu mendatar tegak lurus arah gerak: putaran positif = menunduk / berguling ke depan.
		local axis = UP:Cross(flat)
		local angle = if spec.Radius
			then travelled / spec.Radius
			else math.atan2(-along.Y, level.Magnitude) * math.min(travelled / LOOK, 1)
		Motion.move(group, CFrame.new(position) * CFrame.fromAxisAngle(axis, angle) * base)
		if spec.FadeFrom then
			Motion.fade(group, math.clamp((travelled / total - spec.FadeFrom) / (1 - spec.FadeFrom), 0, 1))
		end
		Motion.strike(position, ctx.Config.LogHit, spec.Player, struck)
		if travelled >= hitAt then
			hitAt = math.huge
			if spec.OnHit then
				spec.OnHit()
			end
		end
		if travelled >= total and spec.Done then
			spec.Done()
		end
		return travelled >= total
	end)
end

-- Roboh ke `direction` (mendatar) sambil turun, makin lama makin cepat, lalu hilang.
function Motion.topple(ctx: any, group: Group, direction: Vector3, spec: Topple, fade: boolean, done: (() -> ())?)
	local axis = UP:Cross(direction.Unit)
	local base = group.Pivot
	Motion.run(ctx, spec.Seconds, function(alpha)
		local fall = alpha * alpha
		local turned = CFrame.fromAxisAngle(axis, math.rad(spec.Tilt) * fall) * base.Rotation
		Motion.move(group, CFrame.new(base.Position - Vector3.yAxis * (spec.Sink * fall)) * turned)
		if fade then
			Motion.fade(group, fall)
		end
	end, function()
		Motion.hide(ctx, group.Parts)
		if done then
			done()
		end
	end)
end

-- Pasak terpental ke `direction` lalu hilang.
function Motion.pop(ctx: any, parts: { BasePart }, pivot: CFrame, direction: Vector3)
	local look = ctx.Config.WedgePop
	local group = Motion.group(ctx, parts, pivot)
	local axis = UP:Cross(direction.Unit)
	Motion.run(ctx, look.Seconds, function(alpha)
		local lift = 4 * look.Up * alpha * (1 - alpha)
		local position = pivot.Position + direction.Unit * (look.Out * alpha) + Vector3.yAxis * lift
		Motion.move(
			group,
			CFrame.new(position) * CFrame.fromAxisAngle(axis, math.rad(look.Spin) * alpha) * pivot.Rotation
		)
	end, function()
		Motion.hide(ctx, parts)
	end)
end

return Motion
