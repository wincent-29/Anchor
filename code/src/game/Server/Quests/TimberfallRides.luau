--!strict
-- Kabel turun Timberfall Chute (`Ride Chute`): empat kabel dari puncak ke pantai, dibuka setelah Beacon menyala.
--   Rides.open(ctx) ; dipanggil sekali.
-- Server yang memindahkan pemain (Server Authority): HumanoidRootPart dijangkar selama meluncur dan selalu dilepas lagi saat
-- sampai, tumbang, keluar, atau quest dibersihkan. Beberapa pemain boleh meluncur bersamaan.

local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local Surface = require(script.Parent.Parent.World.Surface)
local Motion = require(script.Parent.TimberfallMotion)

type Line = { Top: Vector3, Bottom: Vector3 }
type Rider = {
	Root: BasePart,
	Start: Vector3,
	Distance: number,
	Speed: number,
	Time: number,
	Line: Line,
	Path: { Vector3 },
}

local Rides = {}

-- Ujung atas & bawah tiap kabel turun, dibaca dari baloknya.
local function lines(ctx: any): { Line }
	local list: { Line } = {}
	for _, cable in ctx:Blocks("Cable") do
		if cable.Size.X <= ctx.Config.Ride.MaxThickness then
			local half = Vector3.new(0, 0, cable.Size.Z / 2)
			local a, b = cable.CFrame * half, cable.CFrame * -half
			table.insert(list, if a.Y > b.Y then { Top = a, Bottom = b } else { Top = b, Bottom = a })
		end
	end
	return list
end

-- Lintasan badan di bawah kabel. Bila ada atap atau tumpukan kayu di bawahnya, badan terangkat melewatinya, dan naik-turunnya
-- dibagi ke titik-titik di sekitarnya supaya tidak tersentak.
local function pathOf(ctx: any, line: Line): { Vector3 }
	local look = ctx.Config.Ride
	local length = (line.Bottom - line.Top).Magnitude
	local points: { Vector3 } = {}
	local lifts: { number } = {}
	for index = 0, look.Samples do
		local distance = look.StartAt + (length - look.StartAt - look.EndBack) * index / look.Samples
		local alpha = distance / length
		local cable = line.Top:Lerp(line.Bottom, alpha)
		local floor = Surface.find(ctx.Ground, cable).Y
		local height = cable.Y - look.Sag * 4 * alpha * (1 - alpha) - look.Hang
		table.insert(points, Vector3.new(cable.X, height, cable.Z))
		table.insert(lifts, math.max(floor + look.Clearance - height, 0))
	end
	for index = 2, #lifts do
		lifts[index] = math.max(lifts[index], lifts[index - 1] - look.LiftStep)
	end
	for index = #lifts - 1, 1, -1 do
		lifts[index] = math.max(lifts[index], lifts[index + 1] - look.LiftStep)
	end
	for index, lift in lifts do
		points[index] += Vector3.yAxis * lift
	end
	return points
end

function Rides.open(ctx: any)
	local look = ctx.Config.Ride
	local riders: { [Player]: Rider } = {}

	local function release(player: Player)
		local rider = riders[player]
		riders[player] = nil
		if rider and rider.Root.Parent then
			rider.Root.Anchored = false
			rider.Root.AssemblyLinearVelocity = Vector3.zero
		end
	end

	-- true bila pemain ini sudah selesai meluncur.
	local function advance(player: Player, rider: Rider, dt: number): boolean
		if CharacterCheck.aliveRoot(player) ~= rider.Root then
			return true
		end
		rider.Time += dt
		rider.Speed = math.min(rider.Speed + look.Accel * dt, look.Speed)
		rider.Distance += rider.Speed * dt
		local path = rider.Path
		local length = (path[#path] - path[1]).Magnitude
		local alpha = math.min(rider.Distance / length, 1)
		local place = alpha * (#path - 1) + 1
		local index = math.min(math.floor(place), #path - 1)
		local position = path[index]:Lerp(path[index + 1], place - index)
		position = rider.Start:Lerp(position, math.min(rider.Time / look.Blend, 1))
		local ahead = (rider.Line.Bottom - rider.Line.Top) * Vector3.new(1, 0, 1)
		rider.Root.CFrame = CFrame.lookAt(position, position + ahead)
		return alpha >= 1
	end

	ctx:Add(function()
		for player in table.clone(riders) do
			release(player)
		end
	end)
	Motion.loop(ctx, 0, function(dt)
		for player, rider in table.clone(riders) do
			if advance(player, rider, dt) then
				release(player)
			end
		end
		return false
	end)

	for _, line in lines(ctx) do
		local path: { Vector3 }? = nil
		local base = ctx.Top:PointToObjectSpace(line.Top)
		local spot = ctx:At(Vector3.new(base.X, look.TopFloor + look.PromptHeight, base.Z))
		ctx:Prompt(spot, ctx.Text.Ride, function(player)
			local root = CharacterCheck.aliveRoot(player)
			if not root or riders[player] then
				return
			end
			path = path or pathOf(ctx, line)
			root.Anchored = true
			riders[player] = {
				Root = root,
				Start = root.Position,
				Distance = 0,
				Speed = look.StartSpeed,
				Time = 0,
				Line = line,
				Path = path :: { Vector3 },
			}
		end)
	end
end

return Rides
