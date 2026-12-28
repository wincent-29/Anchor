--!strict
-- Lift katrol Floodgate Valley: papan angkut naik turun di sisi dinding, batu pemberatnya bergerak berlawanan arah.
--   local start = CargoLifts.install(ctx, "West", -1) ; ctx = Quests/QuestContext. start() setelah petaknya kering.
--   Quest diulang = papan & pemberat kembali ke letak awal, tombolnya mati lagi.
-- Balok kontrak di Plan: LiftCar, LiftWeight, LiftFrame berlabel "Cargo Lift"; titik Places: <Sisi>LiftTop, <Sisi>LiftBottom.
-- Bila modelnya terpasang, mesh LiftCar<Sisi> & LiftWeight<Sisi> ikut bergerak. Talinya dibuat di sini karena panjangnya berubah.
-- Dua tombol (atas & bawah), keduanya terjangkau dari papan: papan ada di sini -> berangkat, papan di seberang -> dipanggil.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestContext = require(script.Parent.Parent.Quests.QuestContext)

local LiftConfig = Config.Floodgates.Lift
local TEXT = Config.Floodgates.Text.Lift
local PROMPT_HEIGHT = Vector3.new(0, 3, 0)

local CargoLifts = {}

local function find(ctx: QuestContext.Context, name: string, side: number): BasePart?
	for _, part in ctx:Blocks(name) do
		if math.sign(ctx.Top:PointToObjectSpace(part.Position).X) == side then
			return part
		end
	end
	return nil
end

-- Tali tegak dari `high` ke `low` (tinggi terhadap permukaan tanah pulau).
local function ropeShape(top: CFrame, x: number, z: number, high: number, low: number): (Vector3, CFrame)
	local width = LiftConfig.RopeWidth
	return Vector3.new(width, high - low, width), top * CFrame.new(x, (high + low) / 2, z)
end

function CargoLifts.install(ctx: QuestContext.Context, sideName: string, side: number): () -> ()
	local top = ctx.Top
	local places = ctx.Plan.Places
	local car, weight = find(ctx, "LiftCar", side), find(ctx, "LiftWeight", side)
	local upper, lower = places[`{sideName}LiftTop`], places[`{sideName}LiftBottom`]
	if not car or not weight or not upper or not lower then
		return function() end
	end

	local carAt = top:PointToObjectSpace(car.Position)
	local weightAt = top:PointToObjectSpace(weight.Position)
	local travel = carAt.Y - car.Size.Y / 2 - (lower.Position.Y + LiftConfig.FloorGap)
	-- Ujung atas tali: lengan derek di atas papan.
	local beamHeight = carAt.Y
	for _, part in ctx:Blocks("LiftFrame") do
		local at = top:PointToObjectSpace(part.Position)
		if math.sign(at.X) == side then
			beamHeight = math.max(beamHeight, at.Y)
		end
	end

	local function rope(at: Vector3): BasePart
		local part = Instance.new("Part")
		part.Name = "LiftRope"
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Material = Enum.Material.Fabric
		part.Color = LiftConfig.RopeColor
		part.Size, part.CFrame = ropeShape(top, at.X, at.Z, beamHeight, at.Y)
		part.Parent = ctx:Folder()
		return part
	end
	-- Titik ikat tali terhadap pusat balok papan & pemberat.
	local carTie = car.Size.Y / 2 + LiftConfig.SlingHeight
	local weightTie = weight.Size.Y / 2
	local carRope = rope(carAt + Vector3.yAxis * carTie)
	local weightRope = rope(weightAt + Vector3.yAxis * weightTie)

	-- Benda yang ikut bergerak -> letak awalnya (papan di atas, pemberat di bawah).
	local home: { [BasePart]: CFrame } = { [car] = car.CFrame, [weight] = weight.CFrame }
	local direction: { [BasePart]: number } = { [car] = -1, [weight] = 1 }
	for name, sign in { LiftCar = -1, LiftWeight = 1 } do
		for _, part in ctx:Meshes(name .. sideName) do
			home[part], direction[part] = part.CFrame, sign
		end
	end

	-- Ada orang tepat di bawah papan? Papan menunggu supaya tidak menjepitnya.
	local function occupiedBelow(): boolean
		for _, player in Players:GetPlayers() do
			local root = player.Character and player.Character.PrimaryPart
			if root then
				local offset = car.CFrame:PointToObjectSpace(root.Position)
				if
					math.abs(offset.X) < car.Size.X / 2 + 1
					and math.abs(offset.Z) < car.Size.Z / 2 + 1
					and offset.Y < 0
					and offset.Y > -travel - car.Size.Y
				then
					return true
				end
			end
		end
		return false
	end

	local down = false
	local moving = false
	local function trip()
		task.wait(LiftConfig.BoardDelay)
		while not down and occupiedBelow() do
			task.wait(LiftConfig.ClearCheck)
		end
		down = not down
		local drop = if down then travel else 0
		local info = TweenInfo.new(travel / LiftConfig.Speed, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		for part, start in home do
			ctx:Tween(part, info, { CFrame = start + Vector3.new(0, direction[part] * drop, 0) })
		end
		for part, at in
			{
				[carRope] = carAt + Vector3.yAxis * (carTie - drop),
				[weightRope] = weightAt + Vector3.yAxis * (weightTie + drop),
			}
		do
			local size, frame = ropeShape(top, at.X, at.Z, beamHeight, at.Y)
			ctx:Tween(part, info, { Size = size, CFrame = frame })
		end
		task.wait(info.Time)
		moving = false
	end
	-- Lewat ctx:Spawn: perjalanan yang sedang berlangsung ikut berhenti saat quest diulang.
	local function send()
		if not moving then
			moving = true
			ctx:Spawn(trip)
		end
	end

	local prompts = {}
	for _, spot in { upper, lower } do
		local prompt = ctx:Prompt(ctx:At(spot.Position + PROMPT_HEIGHT), {
			Action = TEXT.Action,
			Object = TEXT.Object,
			Hold = LiftConfig.Hold,
			Distance = LiftConfig.PromptDistance,
		}, send)
		prompt.Enabled = false
		table.insert(prompts, prompt)
	end
	return function()
		for _, prompt in prompts do
			prompt.Enabled = true
		end
	end
end

return CargoLifts
