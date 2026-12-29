--!strict
-- Aliran air Floodgate Valley (dipakai World/Floodgates): air terjun, sungai, tumpahan di atas pintu, aliran di deret rumah, dan
-- mulut terowongan. Tiap aliran bernama; menyala selama masih ada sumber yang mengalirinya, lalu mengering.
--   local flow = WaterFlow.new(ctx) ; flow:Falls/River/Stream/Tunnel(nama, ...) mendaftarkan ; flow:Set(nama, sumber, menyala)
--   flow:Spill(pintu, sisi, lantai) -> Spill ; spill:Start(muka air akhir, detik) = lembar air yang ikut turun bersama danau
--   flow:SkinLake(danau) ; flow:OpenTunnel("West") ; flow:Swirl(muka awal, muka akhir, detik) = buih di atas lubang masuk terowongan
-- Semua tinggi = dari permukaan tanah pulau. Angka: Config.Floodgates.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestContext = require(script.Parent.Parent.Quests.QuestContext)

local FloodConfig = Config.Floodgates
local Look = FloodConfig.Falls
local TunnelConfig = FloodConfig.Tunnel
local Skin = FloodConfig.Skin
local SCROLL_TAG = "WaterScroll" -- digeser klien (Client/WaterScroll)
local SOFT_PARTICLE = "rbxasset://textures/particles/smoke_main.dds"
local EPSILON = 0.06 -- beda tinggi dua permukaan air yang bertumpuk

type Context = QuestContext.Context
type Stream = { Parts: { BasePart }, Emitters: { ParticleEmitter }, Sources: { [string]: true }, On: boolean }

local WaterFlow = {}
WaterFlow.__index = WaterFlow

function WaterFlow.new(ctx: Context)
	return setmetatable({
		_ctx = ctx,
		_color = Config.Waves.Ocean.SurfaceColor,
		_streams = {} :: { [string]: Stream },
		_hatches = {} :: { [string]: BasePart },
	}, WaterFlow)
end

export type WaterFlow = typeof(WaterFlow.new(nil :: any))
export type Spill = { Start: (Spill, level: number, seconds: number) -> () }

function WaterFlow._part(self: WaterFlow, name: string, size: Vector3, at: CFrame, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = color
	part.Size = size
	part.CFrame = self._ctx.Top * at
	part.Parent = self._ctx:Folder()
	return part
end

-- Tekstur laut di satu sisi Part; `scroll` = arah & laju geserannya.
function WaterFlow._skin(self: WaterFlow, part: BasePart, face: Enum.NormalId, tile: Vector2, scroll: Vector2): Texture
	local texture = Instance.new("Texture")
	texture.Name = "WaterSkin"
	texture.Texture = Skin.Texture
	texture.Face = face
	texture.StudsPerTileU, texture.StudsPerTileV = tile.X, tile.Y
	texture.Color3 = self._color
	texture.Transparency = part.Transparency
	texture:SetAttribute("Scroll", scroll)
	texture.Parent = part
	CollectionService:AddTag(texture, SCROLL_TAG)
	return self._ctx:Add(texture)
end

function WaterFlow.SkinLake(self: WaterFlow, lake: BasePart)
	local tile = Vector2.one * Skin.LakeTile
	self:_skin(lake, Enum.NormalId.Top, tile, Vector2.new(Skin.LakeDrift, Skin.LakeDrift * 0.7))
end

-- Lembar air tegak: kedua mukanya mengalir ke bawah (di sisi tegak, V positif = naik).
function WaterFlow._skinSheet(self: WaterFlow, sheet: BasePart)
	for _, face in { Enum.NormalId.Left, Enum.NormalId.Right } do
		self:_skin(sheet, face, Skin.FallsTile, Vector2.new(0, -Look.StreakSpeed))
	end
end

-- Muka atas air yang mengalir; `flow` = arah arus di bidang (X, Z) Part.
function WaterFlow._skinRun(self: WaterFlow, part: BasePart, flow: Vector2)
	self:_skin(part, Enum.NormalId.Top, Vector2.one * Skin.RiverTile, flow * Look.RiverSpeed)
end

-- Air yang belum mengalir.
function WaterFlow._water(self: WaterFlow, name: string, size: Vector3, at: CFrame): Part
	local part = self:_part(name, size, at, self._color)
	part.Transparency = 1
	return part
end

local function emitter(parent: Instance, name: string, direction: Enum.NormalId): ParticleEmitter
	local result = Instance.new("ParticleEmitter")
	result.Name = name
	result.Texture = SOFT_PARTICLE
	result.Color = ColorSequence.new(Look.Color)
	result.EmissionDirection = direction
	result.LightInfluence = 1
	result.LightEmission = 0.25
	result.Enabled = false
	result.Parent = parent
	return result
end

-- Buih yang hanyut di atas `part`; `direction` = sisi Part yang dituju arus.
function WaterFlow._foam(self: WaterFlow, part: BasePart, direction: Enum.NormalId, length: number): ParticleEmitter
	local offset = CFrame.new(0, part.Size.Y / 2 + 0.2, 0)
	local at = self._ctx.Top:ToObjectSpace(part.CFrame * offset)
	local carrier = self:_part("Foam", Vector3.new(part.Size.X, 0.2, part.Size.Z), at, Look.Color)
	carrier.Transparency = 1
	local foam = emitter(carrier, "Foam", direction)
	foam.Shape = Enum.ParticleEmitterShape.Box
	foam.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	foam.Size = NumberSequence.new(Look.RiverFoamSize * 0.5, Look.RiverFoamSize)
	foam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.25, 0.15),
		NumberSequenceKeypoint.new(1, 1),
	})
	foam.Speed = NumberRange.new(Look.RiverSpeed * 0.8, Look.RiverSpeed)
	foam.Lifetime = NumberRange.new(math.min(length / Look.RiverSpeed / 2, 2))
	foam.Rate = Look.RiverRate
	return foam
end

-- Percikan & kabut di kaki jatuhan air.
function WaterFlow._spray(self: WaterFlow, size: Vector3, at: CFrame): ParticleEmitter
	local foot = self:_part("FallsFoot", size, at, Look.Color)
	foot.Transparency = 1
	local spray = emitter(foot, "Spray", Enum.NormalId.Top)
	spray.Size = NumberSequence.new(Look.SpraySize * 0.4, Look.SpraySize)
	spray.Transparency = NumberSequence.new(0.5, 1)
	spray.Speed = NumberRange.new(3, 7)
	spray.SpreadAngle = Vector2.new(40, 40)
	spray.Lifetime = NumberRange.new(0.9, 1.6)
	spray.Rate = Look.SprayRate
	return spray
end

-- Butiran turun di muka lembar air.
local function streaks(sheet: BasePart): ParticleEmitter
	local streak = emitter(sheet, "Streak", Enum.NormalId.Bottom)
	streak.Orientation = Enum.ParticleOrientation.VelocityParallel
	streak.Size = NumberSequence.new(1.6)
	streak.Squash = NumberSequence.new(2)
	streak.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	streak.Speed = NumberRange.new(Look.StreakSpeed * 0.8, Look.StreakSpeed)
	streak.Lifetime = NumberRange.new(sheet.Size.Y / Look.StreakSpeed)
	streak.Rate = Look.StreakRate
	streak.Shape = Enum.ParticleEmitterShape.Box
	streak.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	return streak
end

function WaterFlow._show(self: WaterFlow, stream: Stream, on: boolean)
	stream.On = on
	local info = TweenInfo.new(FloodConfig.FadeTime)
	for _, part in stream.Parts do
		local goal = { Transparency = if on then FloodConfig.WaterTransparency else 1 }
		self._ctx:Tween(part, info, goal)
		for _, child in part:GetChildren() do
			if child:IsA("Texture") then
				self._ctx:Add(TweenService:Create(child, info, goal)):Play()
			end
		end
	end
	for _, effect in stream.Emitters do
		effect.Enabled = on
	end
end

function WaterFlow._register(self: WaterFlow, name: string, parts: { BasePart }, emitters: { ParticleEmitter })
	self._streams[name] = { Parts = parts, Emitters = emitters, Sources = {}, On = false }
end

function WaterFlow.Set(self: WaterFlow, name: string, source: string, on: boolean)
	local stream = self._streams[name]
	stream.Sources[source] = if on then true else nil
	local flowing = next(stream.Sources) ~= nil
	if flowing ~= stream.On then
		self:_show(stream, flowing)
	end
end

-- ===== Bagian-bagian jalur air =====

-- Air terjun di tebing luar + saluran dari pintu besar sampai bibirnya.
function WaterFlow.Falls(self: WaterFlow, name: string, falls: { BasePart }, gate: BasePart, side: number)
	local ctx = self._ctx
	local parts, emitters = {}, {}
	for _, sheet in falls do
		ctx:Keep(sheet)
		sheet.Transparency = 1
		self:_skinSheet(sheet)
		table.insert(parts, sheet)
		local streak = streaks(sheet)
		ctx:Add(streak)
		table.insert(emitters, streak)
		local at = ctx.Top:ToObjectSpace(sheet.CFrame) * CFrame.new(0, 1 - sheet.Size.Y / 2, 0)
		table.insert(emitters, self:_spray(Vector3.new(sheet.Size.X * 2, 1, sheet.Size.Z), at))

		local gateAt = ctx.Top:PointToObjectSpace(gate.Position)
		local floor = gateAt.Y - gate.Size.Y / 2
		local height = ctx.Top:PointToObjectSpace(sheet.Position).Y + sheet.Size.Y / 2 - floor - EPSILON
		local length = FloodConfig.ChannelLength
		local channel = self:_water(
			"Channel",
			Vector3.new(length, height, sheet.Size.Z - 1),
			CFrame.new(gateAt.X + side * (gate.Size.X / 2 + length / 2), floor + height / 2, gateAt.Z)
		)
		self:_skinRun(channel, Vector2.new(side, 0))
		table.insert(parts, channel)
		local seaward = if side > 0 then Enum.NormalId.Right else Enum.NormalId.Left
		table.insert(emitters, self:_foam(channel, seaward, length))
	end
	self:_register(name, parts, emitters)
end

-- Sungai ke laut. Sumbu +Z tiap ruas mengarah ke laut (tools/island_floodgate_valley.py).
function WaterFlow.River(self: WaterFlow, name: string, runoff: { BasePart })
	local emitters = {}
	for _, part in runoff do
		self._ctx:Keep(part)
		part.Transparency = 1
		self:_skinRun(part, Vector2.new(0, 1))
		table.insert(emitters, self:_foam(part, Enum.NormalId.Back, part.Size.Z))
	end
	self:_register(name, runoff, emitters)
end

-- Aliran di lantai deret rumah yang sudah kering, dari pintu kecil ke pintu besar.
function WaterFlow.Stream(self: WaterFlow, name: string, sluice: BasePart, gate: BasePart, side: number, floor: number)
	local top = self._ctx.Top
	local from, goal = top:PointToObjectSpace(sluice.Position), top:PointToObjectSpace(gate.Position)
	local start = Vector3.new(from.X + side * sluice.Size.X / 2, floor, from.Z)
	local finish = Vector3.new(goal.X, floor, goal.Z)
	local length = (finish - start).Magnitude
	local height = FloodConfig.StreamTop
	local at = CFrame.lookAt((start + finish) / 2, finish) * CFrame.new(0, height / 2, 0)
	local part = self:_water("RowStream", Vector3.new(FloodConfig.StreamWidth, height, length), at)
	self:_skinRun(part, Vector2.new(0, -1))
	self:_register(name, { part }, { self:_foam(part, Enum.NormalId.Front, length) })
end

function WaterFlow.Tunnel(self: WaterFlow, name: string, sideName: string, side: number)
	local shape = TunnelConfig
	local length = shape.Far - shape.Near
	local x = side * (shape.Near + shape.Far) / 2
	local function stone(size: Vector3, at: Vector3, color: Color3)
		local part = self:_part("TunnelMouth", size, CFrame.new(at), color)
		part.CanCollide, part.CanQuery, part.CastShadow = true, true, true
	end
	for _, sign in { -1, 1 } do
		stone(
			Vector3.new(length, shape.Height, shape.Wall),
			Vector3.new(x, shape.Height / 2, sign * (shape.Width + shape.Wall) / 2),
			shape.StoneColor
		)
	end
	stone(
		Vector3.new(length + shape.Wall / 2, shape.Wall, shape.Width + shape.Wall * 2.8),
		Vector3.new(x, shape.Height + shape.Wall / 2, 0),
		shape.StoneColor
	)
	stone(
		Vector3.new(1, shape.Height, shape.Width),
		Vector3.new(side * (shape.Near + 0.8), shape.Height / 2, 0),
		shape.DarkColor
	)
	-- Pelat besi penutup; terangkat saat pintu kecil dibuka.
	local hatch = self:_part(
		"TunnelHatch",
		Vector3.new(0.6, shape.Height - 0.2, shape.Width - 0.2),
		CFrame.new(side * (shape.Far - 0.6), shape.Height / 2, 0),
		shape.HatchColor
	)
	hatch.Material = Enum.Material.Metal
	hatch.CanCollide = true
	self._hatches[sideName] = hatch

	local water = self:_water(
		"TunnelWater",
		Vector3.new(length, shape.WaterHeight, shape.Width - 0.2),
		CFrame.new(x + side * 0.7, shape.WaterHeight / 2, 0)
	)
	self:_skinRun(water, Vector2.new(side, 0))
	local seaward = if side > 0 then Enum.NormalId.Right else Enum.NormalId.Left
	local foam = self:_foam(water, seaward, length)
	local spray = self:_spray(Vector3.new(4, 1, shape.Width), CFrame.new(side * (shape.Far + 2), 1, 0))
	self:_register(name, { water }, { foam, spray })
end

function WaterFlow.OpenTunnel(self: WaterFlow, sideName: string)
	local hatch = self._hatches[sideName]
	self._ctx:Tween(hatch, TweenInfo.new(TunnelConfig.HatchTime, Enum.EasingStyle.Sine), {
		CFrame = hatch.CFrame + Vector3.new(0, TunnelConfig.HatchLift, 0),
	})
end

-- Buih berkumpul di atas kedua lubang masuk terowongan sementara sisa air alun-alun turun.
function WaterFlow.Swirl(self: WaterFlow, from: number, to: number, seconds: number)
	local ctx = self._ctx
	for _, culvert in ctx:Blocks("Culvert") do
		local at = ctx.Top:PointToObjectSpace(culvert.Position)
		local size = TunnelConfig.SwirlSize
		local x = at.X - math.sign(at.X) * size / 2
		local float = self:_part("Swirl", Vector3.new(size, 0.2, size), CFrame.new(x, from + 0.3, at.Z), Look.Color)
		float.Transparency = 1
		local foam = emitter(float, "Foam", if at.X > 0 then Enum.NormalId.Right else Enum.NormalId.Left)
		foam.Shape = Enum.ParticleEmitterShape.Box
		foam.Size = NumberSequence.new(Look.RiverFoamSize)
		foam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.3, 0.35),
			NumberSequenceKeypoint.new(1, 1),
		})
		foam.Speed = NumberRange.new(4, 7)
		foam.RotSpeed = NumberRange.new(60, 160)
		foam.Lifetime = NumberRange.new(0.8, 1.3)
		foam.Rate = TunnelConfig.SwirlRate
		foam.Enabled = true
		ctx:Tween(float, TweenInfo.new(seconds, Enum.EasingStyle.Linear), {
			CFrame = float.CFrame + Vector3.new(0, to - from, 0),
		})
		ctx:Delay(seconds, function()
			foam.Enabled = false
		end)
	end
end

-- Air yang melewati bibir pintu: lapisan di atas daun pintu + lembar yang jatuh di sisi luarnya sampai `floor`.
function WaterFlow.Spill(self: WaterFlow, gate: BasePart, side: number, floor: number): Spill
	local ctx = self._ctx
	local spill = {} :: any
	function spill.Start(_: Spill, level: number, seconds: number)
		local at = ctx.Top:PointToObjectSpace(gate.Position)
		local width = gate.Size.Z - 1
		local surface = -math.huge
		for _, lake in ctx:Blocks("Lake") do -- danau yang masih penuh = permukaan tertinggi di dekat pintu
			local offset = lake.CFrame:PointToObjectSpace(gate.Position)
			if math.abs(offset.X) < lake.Size.X / 2 + gate.Size.X * 2 and math.abs(offset.Z) < lake.Size.Z / 2 then
				surface = math.max(surface, ctx.Top:PointToObjectSpace(lake.Position).Y + lake.Size.Y / 2)
			end
		end
		local lipLength = gate.Size.X * 2 + 1
		local sheetX = at.X + side * (gate.Size.X / 2 + 1)
		local lip =
			self:_water("SpillLip", Vector3.new(lipLength, 1, width), CFrame.new(at.X, surface - 0.5 - EPSILON, at.Z))
		local function sheetShape(water: number): (Vector3, CFrame)
			local height = math.max(water - floor - EPSILON * 2, 0.1)
			return Vector3.new(1, height, width - 0.2), CFrame.new(sheetX, floor + height / 2, at.Z)
		end
		local size, frame = sheetShape(surface)
		local sheet = self:_water("SpillSheet", size, frame)
		self:_skin(lip, Enum.NormalId.Top, Vector2.one * Skin.RiverTile, Vector2.new(side * Look.RiverSpeed, 0))
		self:_skinSheet(sheet)
		local streak = streaks(sheet)
		local spray = self:_spray(Vector3.new(4, 1, width), CFrame.new(sheetX + side * 2, floor + 1, at.Z))
		local stream: Stream = { Parts = { lip, sheet }, Emitters = { streak, spray }, Sources = {}, On = false }
		self:_show(stream, true)

		local info = TweenInfo.new(seconds, Enum.EasingStyle.Linear)
		local lastSize, lastFrame = sheetShape(level)
		ctx:Tween(lip, info, { CFrame = lip.CFrame + Vector3.new(0, level - surface, 0) })
		ctx:Tween(sheet, info, { Size = lastSize, CFrame = ctx.Top * lastFrame })
		ctx:Delay(math.max(seconds - FloodConfig.FadeTime, 0), function()
			self:_show(stream, false)
		end)
	end
	return spill
end

return WaterFlow
