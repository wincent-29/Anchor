--!strict
-- Air Floodgate Valley: tiga petak danau yang surut sendiri-sendiri.
--   Pintu air besar (barat / timur) dibuka -> petak desa di sisi itu surut & air terjunnya jalan.
--   Pintu air kecil di petak yang sudah kering dibuka -> alun-alun Beacon surut.
-- Danau di ketinggian tidak bisa direnangi: pemain yang tercebur dikembalikan ke tempat kering terakhirnya.
-- Setelah satu petak kering, lift katrolnya menyala (World/CargoLifts).
--   local water = Floodgates.install(ctx, hooks) ; ctx = Quests/QuestContext. Quest diulang = air, pintu, roda, dan efek
--   kembali ke awal karena semuanya lewat ctx.
--   water.OpenGate("West", cepat?), water.OpenSluice("West", cepat?) -> false bila belum bisa / sudah dibuka;
--   water.IsDeep(posisi) -> true bila terendam danau yang belum surut.
-- Balok pintu hanya kolisi; bila modelnya terpasang, mesh bernama Floodgate<Sisi> / Sluice<Sisi> ikut naik dan roda
-- WheelFlood<Sisi> / WheelSluice<Sisi> berputar (kontrak source/island_extra_FloodgateValley.py).
-- Sisi sebuah balok dibaca dari X-nya terhadap pusat pulau: -1 barat, 1 timur, 0 alun-alun.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestContext = require(script.Parent.Parent.Quests.QuestContext)
local CargoLifts = require(script.Parent.CargoLifts)

local FloodConfig = Config.Floodgates
local SIDES = { West = -1, East = 1 }
local SQUARE = 0
local PROMPT_HEIGHT = Vector3.new(0, 3, 0) -- tengah roda pemutar
local SOFT_PARTICLE = "rbxasset://textures/particles/smoke_main.dds"

type Side = number
type Context = QuestContext.Context
export type Hooks = {
	CanOpenGate: (sideName: string, player: Player) -> boolean, -- false = roda belum boleh diputar
	GateOpened: (sideName: string, seconds: number) -> (), -- `seconds` = lama air surut
	RowDrained: (sideName: string) -> (),
	SluiceOpened: (sideName: string, seconds: number) -> (), -- hanya pintu kecil pertama
	SquareDrained: () -> (),
}
export type Water = {
	OpenGate: (sideName: string, fast: boolean?) -> boolean,
	OpenSluice: (sideName: string, fast: boolean?) -> boolean,
	IsDeep: (position: Vector3) -> boolean,
}

local Floodgates = {}

local function move(ctx: Context, part: BasePart, rise: number, duration: number)
	local info = TweenInfo.new(duration, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	ctx:Tween(part, info, { CFrame = part.CFrame + Vector3.new(0, rise, 0) })
end

-- Roda berputar di pusatnya. Seperempat putaran per tween: tween CFrame selalu mengambil jalan terpendek.
local function spin(ctx: Context, wheels: { BasePart }, axis: Vector3, turns: number, duration: number)
	local steps = math.max(1, math.round(turns * 4))
	local info = TweenInfo.new(duration / steps, Enum.EasingStyle.Linear)
	for _, wheel in wheels do
		ctx:Spawn(function()
			for _ = 1, steps do
				local turned = CFrame.new(wheel.Position)
					* CFrame.fromAxisAngle(axis, math.pi / 2)
					* wheel.CFrame.Rotation
				ctx:Tween(wheel, info, { CFrame = turned }).Completed:Wait()
				if ctx.Destroyed then
					return
				end
			end
		end)
	end
end

-- Butiran air turun di sepanjang air terjun + kabut percikan di kakinya; baru menyala saat pintunya dibuka.
local function addFallsEffect(ctx: Context, falls: BasePart): { ParticleEmitter }
	local look = FloodConfig.Falls
	local streak = Instance.new("ParticleEmitter")
	streak.Name = "Streak"
	streak.Texture = SOFT_PARTICLE
	streak.Color = ColorSequence.new(look.Color)
	streak.EmissionDirection = Enum.NormalId.Bottom
	streak.Orientation = Enum.ParticleOrientation.VelocityParallel
	streak.Size = NumberSequence.new(1.6)
	streak.Squash = NumberSequence.new(2)
	streak.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.45),
		NumberSequenceKeypoint.new(1, 1),
	})
	streak.Speed = NumberRange.new(look.StreakSpeed * 0.8, look.StreakSpeed)
	streak.Lifetime = NumberRange.new(falls.Size.Y / look.StreakSpeed)
	streak.Rate = look.StreakRate
	streak.Shape = Enum.ParticleEmitterShape.Box
	streak.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	streak.Enabled = false
	streak.Parent = falls
	ctx:Add(streak)

	local foot = Instance.new("Part")
	foot.Name = "FallsFoot"
	foot.Anchored = true
	foot.CanCollide, foot.CanQuery, foot.CanTouch = false, false, false
	foot.Transparency = 1
	foot.Size = Vector3.new(falls.Size.X * 2, 1, falls.Size.Z)
	foot.CFrame = falls.CFrame * CFrame.new(0, 1 - falls.Size.Y / 2, 0)
	foot.Parent = ctx:Folder()
	local spray = Instance.new("ParticleEmitter")
	spray.Name = "Spray"
	spray.Texture = SOFT_PARTICLE
	spray.Color = ColorSequence.new(look.Color)
	spray.EmissionDirection = Enum.NormalId.Top
	spray.Size = NumberSequence.new(look.SpraySize * 0.4, look.SpraySize)
	spray.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.7),
		NumberSequenceKeypoint.new(1, 1),
	})
	spray.Speed = NumberRange.new(3, 7)
	spray.SpreadAngle = Vector2.new(40, 40)
	spray.Lifetime = NumberRange.new(0.9, 1.6)
	spray.Rate = look.SprayRate
	spray.Enabled = false
	spray.Parent = foot
	return { streak, spray }
end

-- Mengembalikan pemain yang tercebur ke danau yang belum surut. Yang belum punya tempat kering (quest baru diulang
-- saat ia di dasar desa) dibawa ke titik LakeReturn terdekat.
local function watch(ctx: Context, lakes: { BasePart })
	local dry: { [Player]: CFrame } = {}
	local shores = { ctx:Place("LakeReturnWest"), ctx:Place("LakeReturnEast") }
	local function nearestShore(position: Vector3): CFrame
		local west, east = shores[1], shores[2]
		return if (west.Position - position).Magnitude < (east.Position - position).Magnitude then west else east
	end
	ctx:Every(FloodConfig.CheckInterval, function()
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local root = character and character.PrimaryPart
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if not character or not root or not humanoid then
				continue
			end
			local over, deep = false, false
			for _, lake in lakes do
				local offset = lake.CFrame:PointToObjectSpace(root.Position)
				if math.abs(offset.X) < lake.Size.X / 2 and math.abs(offset.Z) < lake.Size.Z / 2 then
					over = over or offset.Y < 0
					-- Batas bawah: contoh pulau & laut lain di bawah pulau ini tidak ikut dihitung.
					deep = deep or (offset.Y < -FloodConfig.DrownDepth and offset.Y > -FloodConfig.LakeDepth)
				end
			end
			if deep then
				local safe = dry[player] or nearestShore(root.Position)
				root.AssemblyLinearVelocity = Vector3.zero
				character:PivotTo(safe + Vector3.new(0, FloodConfig.RescueLift, 0))
			elseif not over and humanoid.FloorMaterial ~= Enum.Material.Air then
				dry[player] = character:GetPivot()
			end
		end
		for player in dry do
			if not player.Parent then
				dry[player] = nil
			end
		end
	end)
end

function Floodgates.install(ctx: Context, hooks: Hooks): Water
	local top = ctx.Top
	local places = ctx.Plan.Places

	local function onSide(name: string, side: Side): { BasePart }
		local list = {}
		for _, part in ctx:Blocks(name) do
			local x = top:PointToObjectSpace(part.Position).X
			if (if math.abs(x) < part.Size.X / 2 then SQUARE else math.sign(x)) == side then
				table.insert(list, part)
			end
		end
		return list
	end

	local lakes = ctx:Blocks("Lake")
	for _, lake in lakes do
		ctx:Keep(lake)
		lake.Transparency = FloodConfig.WaterTransparency
	end

	-- Muka air turun sampai sedikit di bawah `floor` (tinggi dari permukaan tanah), lalu `after` dipanggil.
	local function drain(side: Side, floor: number, duration: number, after: () -> ())
		for _, lake in onSide("Lake", side) do
			local surface = top:PointToObjectSpace(lake.Position).Y + lake.Size.Y / 2
			move(ctx, lake, floor - FloodConfig.DrainBelowFloor - surface, duration)
		end
		ctx:Delay(duration, after)
	end

	-- Pintu (kolisi + mesh) naik bersama rodanya yang berputar.
	local function lift(name: string, wheel: string, sideName: string, axis: Vector3)
		for _, gate in onSide(name, SIDES[sideName]) do
			move(ctx, gate, FloodConfig.GateLift, FloodConfig.GateTime)
		end
		for _, mesh in ctx:Meshes(name .. sideName) do
			move(ctx, mesh, FloodConfig.GateLift, FloodConfig.GateTime)
		end
		spin(ctx, ctx:Meshes(wheel .. sideName), axis, FloodConfig.WheelTurns, FloodConfig.GateTime)
	end

	type Row =
		{ Opened: boolean, Dry: boolean, SluiceOpened: boolean, Gate: ProximityPrompt?, Sluice: ProximityPrompt? }
	local rows: { [string]: Row } = {}
	local streams: { [string]: { BasePart } } = {}
	local effects: { [string]: { ParticleEmitter } } = {}
	local startLift: { [string]: () -> () } = {}
	local squareOpened = false

	local function openGate(sideName: string, fast: boolean?): boolean
		local row = rows[sideName]
		if row.Opened then
			return false
		end
		row.Opened = true
		if row.Gate then
			row.Gate.Enabled = false
		end
		lift("Floodgate", "WheelFlood", sideName, top.LookVector)
		for _, stream in streams[sideName] do
			stream.Transparency = FloodConfig.WaterTransparency
		end
		for _, effect in effects[sideName] do
			effect.Enabled = true
		end
		local duration = if fast then FloodConfig.FastDrainTime else FloodConfig.RowDrainTime
		drain(SIDES[sideName], places[`{sideName}Sluice`].Position.Y, duration, function()
			row.Dry = true
			if row.Sluice then
				row.Sluice.Enabled = true
			end
			startLift[sideName]()
			hooks.RowDrained(sideName)
		end)
		hooks.GateOpened(sideName, duration)
		return true
	end

	local function openSluice(sideName: string, fast: boolean?): boolean
		local row = rows[sideName]
		if not row.Dry or row.SluiceOpened then
			return false
		end
		row.SluiceOpened = true
		if row.Sluice then
			row.Sluice.Enabled = false
		end
		lift("Sluice", "WheelSluice", sideName, top.RightVector)
		if squareOpened then
			return true -- pintu kecil kedua hanya menambah jalan masuk
		end
		squareOpened = true
		local duration = if fast then FloodConfig.FastDrainTime else FloodConfig.SquareDrainTime
		drain(SQUARE, FloodConfig.SquareFloor, duration, hooks.SquareDrained)
		hooks.SluiceOpened(sideName, duration)
		return true
	end

	for sideName, side in SIDES do
		local row: Row = { Opened = false, Dry = false, SluiceOpened = false }
		rows[sideName] = row
		streams[sideName], effects[sideName] = {}, {}
		for _, falls in onSide("Falls", side) do
			table.insert(streams[sideName], falls)
			for _, effect in addFallsEffect(ctx, falls) do
				table.insert(effects[sideName], effect)
			end
		end
		for _, runoff in onSide("Runoff", side) do
			table.insert(streams[sideName], runoff)
		end
		for _, stream in streams[sideName] do -- sungai & air terjun kering sampai pintunya dibuka
			ctx:Keep(stream)
			stream.Transparency = 1
		end
		startLift[sideName] = CargoLifts.install(ctx, sideName, side)

		local text = FloodConfig.Text
		row.Gate = ctx:Prompt(ctx:Place(`{sideName}Wheel`) + PROMPT_HEIGHT, {
			Action = text.Gate.Action,
			Object = text.Gate.Object,
			Hold = FloodConfig.GateHold,
			Distance = FloodConfig.PromptDistance,
		}, function(player)
			if hooks.CanOpenGate(sideName, player) then
				openGate(sideName)
			end
		end)
		local sluice = ctx:Prompt(ctx:Place(`{sideName}Sluice`) + PROMPT_HEIGHT, {
			Action = text.Sluice.Action,
			Object = text.Sluice.Object,
			Hold = FloodConfig.SluiceHold,
			Distance = FloodConfig.PromptDistance,
		}, function()
			openSluice(sideName)
		end)
		sluice.Enabled = false
		row.Sluice = sluice
	end
	watch(ctx, lakes)

	return {
		OpenGate = openGate,
		OpenSluice = openSluice,
		IsDeep = function(position)
			for _, lake in lakes do
				local offset = lake.CFrame:PointToObjectSpace(position)
				if
					math.abs(offset.X) < lake.Size.X / 2
					and math.abs(offset.Z) < lake.Size.Z / 2
					and offset.Y < -FloodConfig.DrownDepth
				then
					return true
				end
			end
			return false
		end,
	}
end

return Floodgates
