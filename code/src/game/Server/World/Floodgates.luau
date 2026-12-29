--!strict
-- Air Floodgate Valley: tiga petak danau yang surut sendiri-sendiri. Jalur airnya selalu menurun sampai laut:
--   Pintu air besar (barat / timur) TURUN ke dalam lantai -> muka danau sisi itu mengikuti bibirnya, tumpah lewat saluran &
--   air terjun ke sungai.
--   Pintu air kecil di petak yang sudah kering turun -> alun-alun mengalir lewat deret rumah itu sampai setinggi lantainya,
--   lalu sisa airnya keluar lewat terowongan di bawah desa. Mulut terowongan ada di kaki kedua air terjun.
--   Air hanya mengalir selama ada yang surut; sesudahnya sungai & air terjun kering.
-- Danau pekat, hanya direnangi di permukaan (Tag WaterPool: GameShared/WaterPools & SwimSimulation).
-- Setelah satu petak kering, lift katrolnya menyala (World/CargoLifts).
--   local water = Floodgates.install(ctx, hooks) ; ctx = Quests/QuestContext. Quest diulang = air, pintu, roda, dan efek
--   kembali ke awal karena semuanya lewat ctx.
--   water.OpenGate("West", cepat?), water.OpenSluice("West", cepat?) -> false bila belum bisa / sudah dibuka;
--   water.IsDeep(posisi) -> true bila terendam danau yang belum surut.   Floodgates.cog() -> Part Gate Cog.
-- Balok pintu hanya kolisi; bila modelnya terpasang, mesh bernama Floodgate<Sisi> / Sluice<Sisi> ikut turun dan roda
-- WheelFlood<Sisi> / WheelSluice<Sisi> berputar (kontrak source/island_extra_FloodgateValley.py).
-- Sisi sebuah balok dibaca dari X-nya terhadap pusat pulau: -1 barat, 1 timur, 0 alun-alun.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local WaterPools = require(ReplicatedStorage.GameShared.WaterPools)
local QuestContext = require(script.Parent.Parent.Quests.QuestContext)
local CargoLifts = require(script.Parent.CargoLifts)
local WaterFlow = require(script.Parent.WaterFlow)

local FloodConfig = Config.Floodgates
local SIDES = { West = -1, East = 1 }
local SQUARE = 0
local PROMPT_HEIGHT = Vector3.new(0, 3, 0) -- tengah roda pemutar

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

-- Gate Cog (greybox: tabung kuningan). Porosnya sumbu X Part.
function Floodgates.cog(): Part
	local look = FloodConfig.Cog
	local cog = Instance.new("Part")
	cog.Name = "GateCog"
	cog.Shape = Enum.PartType.Cylinder
	cog.Size = Vector3.new(look.Thickness, look.Diameter, look.Diameter)
	cog.Color = look.Color
	cog.Material = Enum.Material.Metal
	cog.Anchored = true
	cog.CanCollide, cog.CanQuery, cog.CanTouch = false, false, false
	return cog
end

-- Laju tetap: pintu dan muka air yang bergerak bersamaan selalu sejajar.
local function move(ctx: Context, part: BasePart, rise: number, duration: number)
	local info = TweenInfo.new(duration, Enum.EasingStyle.Linear)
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

function Floodgates.install(ctx: Context, hooks: Hooks): Water
	local top = ctx.Top
	local places = ctx.Plan.Places

	local function localY(part: BasePart): number
		return top:PointToObjectSpace(part.Position).Y
	end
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
	local flow = WaterFlow.new(ctx)

	local lakes = ctx:Blocks("Lake")
	for _, lake in lakes do
		ctx:Keep(lake)
		lake.Transparency = FloodConfig.WaterTransparency
		flow:SkinLake(lake)
		lake:AddTag(WaterPools.Tag)
		ctx:Add(function()
			lake:RemoveTag(WaterPools.Tag)
		end)
	end

	-- Danau deret berhenti di daun pintu besarnya, tidak menjorok ke saluran di baliknya.
	local function trimLake(gate: BasePart, side: Side)
		local gateAt = top:PointToObjectSpace(gate.Position)
		for _, lake in onSide("Lake", side) do
			local at, size = top:PointToObjectSpace(lake.Position), lake.Size
			local excess = side * at.X + size.X / 2 - side * gateAt.X
			if excess > 0 and math.abs(at.Z - gateAt.Z) < size.Z / 2 then
				lake.Size = size - Vector3.new(excess, 0, 0)
				lake.CFrame *= CFrame.new(-side * excess / 2, 0, 0)
				ctx:Add(function()
					lake.Size = size
				end)
			end
		end
	end

	-- Muka air (tinggi dari permukaan tanah) menuju `level`.
	local function drain(side: Side, level: number, duration: number)
		for _, lake in onSide("Lake", side) do
			move(ctx, lake, level - localY(lake) - lake.Size.Y / 2, duration)
		end
	end

	-- Pintu (kolisi + mesh) turun sampai rata lantai. Air di baliknya (`side`) tumpah lewat bibirnya sampai setinggi `level`.
	-- Mengembalikan lamanya.
	local function lower(
		name: string,
		wheel: string,
		sideName: string,
		axis: Vector3,
		spill: WaterFlow.Spill?,
		lakeSide: Side,
		level: number,
		seconds: number,
		extraWheels: { BasePart }
	): number
		local bodies = ctx:Meshes(name .. sideName)
		for _, gate in onSide(name, SIDES[sideName]) do
			table.insert(bodies, gate)
		end
		local gate = bodies[#bodies]
		local total = gate.Size.Y + FloodConfig.GateSink
		local crack = math.min(FloodConfig.CrackTime, seconds)
		local wheels = ctx:Meshes(wheel .. sideName)
		table.move(extraWheels, 1, #extraWheels, #wheels + 1, wheels)
		spin(ctx, wheels, axis, FloodConfig.WheelTurns, crack + seconds)
		for _, body in bodies do
			move(ctx, body, -FloodConfig.CrackDrop, crack)
		end
		ctx:Delay(crack, function()
			for _, body in bodies do
				move(ctx, body, FloodConfig.CrackDrop - total, seconds)
			end
			if spill then
				spill:Start(level, seconds)
				drain(lakeSide, level, seconds)
			end
		end)
		return crack + seconds
	end

	-- Rantai penyambung dari derek ke puncak rantai mesh yang ikut turun bersama pintunya.
	local function chains(name: string, gate: BasePart, seconds: number)
		local look = FloodConfig.Chains[name]
		local at = top:PointToObjectSpace(gate.Position)
		local drop = gate.Size.Y + FloodConfig.GateSink
		for _, offset in look.Offsets do
			local chain = Instance.new("Part")
			chain.Name = "GateChain"
			chain.Anchored = true
			chain.CanCollide, chain.CanQuery, chain.CanTouch = false, false, false
			chain.Material = Enum.Material.Metal
			chain.Color = FloodConfig.Chains.Color
			chain.Size = Vector3.new(look.Width, 0.1, look.Width)
			chain.CFrame = top * CFrame.new(at.X, look.Top, at.Z + offset)
			chain.Parent = ctx:Folder()
			ctx:Tween(chain, TweenInfo.new(seconds, Enum.EasingStyle.Linear), {
				Size = Vector3.new(look.Width, drop, look.Width),
				CFrame = top * CFrame.new(at.X, look.Top - drop / 2, at.Z + offset),
			})
		end
	end

	type Row = {
		Opened: boolean,
		Dry: boolean,
		SluiceOpened: boolean,
		Gate: ProximityPrompt?,
		Sluice: ProximityPrompt?,
		GateSpill: WaterFlow.Spill,
		SluiceSpill: WaterFlow.Spill,
	}
	local rows: { [string]: Row } = {}
	local startLift: { [string]: () -> () } = {}
	local squareOpened = false

	-- Roda gigi yang terpasang di roda pemutar pintu besar.
	local function mountCog(sideName: string): BasePart
		local cog = Floodgates.cog()
		local wheel = ctx:Place(`{sideName}Wheel`).Position
		local best, bestDistance = nil :: BasePart?, math.huge
		for _, switch in ctx:Blocks("Switch") do
			local distance = (switch.Position - wheel).Magnitude
			if distance < bestDistance then
				best, bestDistance = switch, distance
			end
		end
		local center = if best then best.Position else wheel
		cog.CFrame = (top.Rotation + center + top.LookVector * FloodConfig.Cog.Forward)
			* CFrame.Angles(0, math.pi / 2, 0)
		cog.Parent = ctx:Folder()
		return cog
	end

	local function openGate(sideName: string, fast: boolean?): boolean
		local row = rows[sideName]
		if row.Opened then
			return false
		end
		row.Opened = true
		if row.Gate then
			row.Gate.Enabled = false
		end
		local floor = places[`{sideName}Sluice`].Position.Y
		local seconds = lower(
			"Floodgate",
			"WheelFlood",
			sideName,
			top.LookVector,
			row.GateSpill,
			SIDES[sideName],
			floor - FloodConfig.DrainBelowFloor,
			if fast then FloodConfig.FastDrainTime else FloodConfig.RowDrainTime,
			{ mountCog(sideName) }
		)
		for _, gate in onSide("Floodgate", SIDES[sideName]) do
			chains("Floodgate", gate, seconds)
		end
		flow:Set(`Falls{sideName}`, "Row", true)
		flow:Set(`River{sideName}`, "Row", true)
		ctx:Delay(seconds, function()
			flow:Set(`Falls{sideName}`, "Row", false)
			flow:Set(`River{sideName}`, "Row", false)
			row.Dry = true
			if row.Sluice then
				row.Sluice.Enabled = true
			end
			startLift[sideName]()
			hooks.RowDrained(sideName)
		end)
		hooks.GateOpened(sideName, seconds)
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
		local first = not squareOpened -- pintu kecil kedua hanya menambah jalan masuk
		squareOpened = true
		local overSill = lower(
			"Sluice",
			"WheelSluice",
			sideName,
			top.RightVector,
			if first then row.SluiceSpill else nil,
			SQUARE,
			FloodConfig.SquareSill,
			if fast then FloodConfig.FastDrainTime else FloodConfig.SquareDrainTime,
			{}
		)
		for _, sluice in onSide("Sluice", SIDES[sideName]) do
			chains("Sluice", sluice, overSill)
		end
		if not first then
			return true
		end
		local rest = if fast then FloodConfig.FastDrainTime else FloodConfig.TunnelDrainTime
		local names = { `Stream{sideName}`, `Falls{sideName}`, `River{sideName}` }
		for _, name in names do
			flow:Set(name, "Sluice", true)
		end
		for name in SIDES do
			flow:OpenTunnel(name)
			flow:Set(`Tunnel{name}`, "Square", true)
			flow:Set(`River{name}`, "Square", true)
		end
		ctx:Delay(overSill, function()
			for _, name in names do
				flow:Set(name, "Sluice", false)
			end
			local level = FloodConfig.SquareFloor - FloodConfig.DrainBelowFloor
			drain(SQUARE, level, rest)
			flow:Swirl(FloodConfig.SquareSill, level, rest)
		end)
		ctx:Delay(overSill + rest, function()
			for name in SIDES do
				flow:Set(`Tunnel{name}`, "Square", false)
				flow:Set(`River{name}`, "Square", false)
			end
			hooks.SquareDrained()
		end)
		hooks.SluiceOpened(sideName, overSill + rest)
		return true
	end

	for sideName, side in SIDES do
		local gate, sluice = onSide("Floodgate", side)[1], onSide("Sluice", side)[1]
		local falls = onSide("Falls", side)
		local floor = places[`{sideName}Sluice`].Position.Y
		trimLake(gate, side)
		rows[sideName] = {
			Opened = false,
			Dry = false,
			SluiceOpened = false,
			GateSpill = flow:Spill(gate, side, localY(gate) - gate.Size.Y / 2),
			SluiceSpill = flow:Spill(sluice, side, floor),
		}
		flow:Falls(`Falls{sideName}`, falls, gate, side)
		flow:River(`River{sideName}`, onSide("Runoff", side))
		flow:Stream(`Stream{sideName}`, sluice, gate, side, floor)
		flow:Tunnel(`Tunnel{sideName}`, sideName, side)
		startLift[sideName] = CargoLifts.install(ctx, sideName, side)

		local text = FloodConfig.Text
		rows[sideName].Gate = ctx:Prompt(ctx:Place(`{sideName}Wheel`) + PROMPT_HEIGHT, {
			Action = text.Gate.Action,
			Object = text.Gate.Object,
			Hold = FloodConfig.GateHold,
			Distance = FloodConfig.PromptDistance,
		}, function(player)
			if hooks.CanOpenGate(sideName, player) then
				openGate(sideName)
			end
		end)
		local prompt = ctx:Prompt(ctx:Place(`{sideName}Sluice`) + PROMPT_HEIGHT, {
			Action = text.Sluice.Action,
			Object = text.Sluice.Object,
			Hold = FloodConfig.SluiceHold,
			Distance = FloodConfig.PromptDistance,
		}, function()
			openSluice(sideName)
		end)
		prompt.Enabled = false
		rows[sideName].Sluice = prompt
	end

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
