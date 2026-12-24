--!strict
-- Buih di garis air satu daratan: pita Beam keliling pulau yang maju-mundur mengikuti ombak di lereng pantai.
-- Lereng dipindai sekali (beberapa titik per frame), sesudah itu garis airnya hanya dihitung.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local WaveMath = require(ReplicatedStorage.Shared.Ocean.WaveMath)

local WorldConfig = Config.World
local FoamConfig = WorldConfig.Shore.Foam
local SAMPLES = math.floor((FoamConfig.ScanInside + FoamConfig.ScanOutside) / FoamConfig.ScanStep) + 1
local SCAN_TOP = 12 -- awal sinar pemindai di atas permukaan laut (studs)
local SCAN_DEPTH = 24
-- Hanya lereng pantai; batu, dermaga, dan bangunan diabaikan.
local BEACH = { Ground = true, Foot = true }
local MAX_LAYERS = 4 -- benda bertumpuk yang ditembus satu sinar

type Point = {
	Attachment: Attachment,
	Beam: Beam,
	Edge: Vector3, -- titik di tepi daratan
	Outward: Vector3,
	Next: number, -- titik berikutnya di garis pantai yang sama
	Heights: { number },
	Distance: number, -- letak garis air terakhir dari tepi daratan
}

export type Foam = { Folder: Folder, Points: { Point }, Scanned: number, Params: RaycastParams }

local ShoreFoam = {}

-- Titik ke-`fraction` keliling persegi daratan + arah keluarnya (di sudut arahnya serong).
local function edgeAt(ground: BasePart, fraction: number): (Vector3, Vector3)
	local angle = fraction * 2 * math.pi
	local x, z = math.cos(angle), math.sin(angle)
	local half = ground.Size / 2
	local reach = 1 / math.max(math.abs(x), math.abs(z))
	local edge = Vector3.new(x * reach * half.X, 0, z * reach * half.Z)
	local outward = Vector3.new(x * math.abs(x) ^ 2, 0, z * math.abs(z) ^ 2).Unit
	local position = ground.CFrame:PointToWorldSpace(edge)
	return Vector3.new(position.X, WorldConfig.SeaLevel, position.Z), ground.CFrame:VectorToWorldSpace(outward)
end

-- { titik tepi, arah keluar, nomor titik berikutnya }. Pulau berlubang membaca garis pantainya dari Config.
local function outline(land: Model, ground: BasePart): { { Edge: Vector3, Outward: Vector3, Next: number } }
	local result = {}
	local coast = Config.IslandPlans.Coasts[(land:GetAttribute("PrefabId") or "") :: string]
	if coast then
		for _, loop in coast do
			local first = #result + 1
			for index, entry in loop do
				local position = ground.CFrame:PointToWorldSpace(Vector3.new(entry[1], 0, entry[2]))
				table.insert(result, {
					Edge = Vector3.new(position.X, WorldConfig.SeaLevel, position.Z),
					Outward = ground.CFrame:VectorToWorldSpace(Vector3.new(entry[3], 0, entry[4])),
					Next = if index < #loop then #result + 2 else first,
				})
			end
		end
		return result
	end
	for index = 1, FoamConfig.Points do
		local edge, outward = edgeAt(ground, index / FoamConfig.Points)
		table.insert(result, { Edge = edge, Outward = outward, Next = index % FoamConfig.Points + 1 })
	end
	return result
end

function ShoreFoam.create(land: Model, ground: BasePart, parent: Instance): Foam
	local folder = Instance.new("Folder")
	folder.Name = `Foam_{land.Name}`
	local anchor = Instance.new("Part")
	anchor.Name = "Anchor"
	anchor.Anchored = true
	anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = false, false, false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.CFrame = CFrame.new(ground.Position)
	anchor.Parent = folder

	local points: { Point } = {}
	local rng = Random.new(1)
	for index, spot in outline(land, ground) do
		local attachment = Instance.new("Attachment")
		attachment.Parent = anchor
		local beam = Instance.new("Beam")
		beam.Enabled = false
		beam.FaceCamera = false
		beam.Segments = 1
		beam.Color = ColorSequence.new(FoamConfig.Color)
		beam.Transparency = NumberSequence.new(FoamConfig.Transparency)
		beam.LightInfluence = 1
		beam.ZOffset = 1 -- digambar sesudah air yang tembus pandang
		beam.Width0 = FoamConfig.Width * (1 + rng:NextNumber(-1, 1) * FoamConfig.WidthJitter)
		beam.Attachment0 = attachment
		beam.Parent = anchor
		points[index] = {
			Attachment = attachment,
			Beam = beam,
			Edge = spot.Edge,
			Outward = spot.Outward,
			Next = spot.Next,
			Heights = {},
			Distance = 0,
		}
	end
	for _, point in points do
		local following = points[point.Next]
		point.Beam.Attachment1 = following.Attachment
		point.Beam.Width1 = following.Beam.Width0
	end
	folder.Parent = parent

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { land }
	return { Folder = folder, Points = points, Scanned = 0, Params = params }
end

local function beachHeight(position: Vector3, params: RaycastParams): number
	local top = SCAN_TOP
	for _ = 1, MAX_LAYERS do
		local origin = Vector3.new(position.X, WorldConfig.SeaLevel + top, position.Z)
		local hit = Workspace:Raycast(origin, Vector3.new(0, -SCAN_DEPTH - top, 0), params)
		if not hit then
			break
		elseif BEACH[hit.Instance.Name] then
			return hit.Position.Y
		end
		top = hit.Position.Y - WorldConfig.SeaLevel - 0.05
	end
	return -math.huge
end

local function scan(foam: Foam, point: Point)
	for index = 1, SAMPLES do
		local distance = (index - 1) * FoamConfig.ScanStep - FoamConfig.ScanInside
		point.Heights[index] = beachHeight(point.Edge + point.Outward * distance, foam.Params)
	end
end

-- Jarak dari tepi daratan ke tempat lereng setinggi `level`, dicari dari laut ke darat. nil = tidak ada pantai di sini.
local function shoreline(point: Point, level: number): number?
	local heights = point.Heights
	for index = SAMPLES - 1, 1, -1 do
		local high, low = heights[index], heights[index + 1]
		if high >= level and low < level then
			if low == -math.huge then
				return nil
			end
			return (index - 1 + (high - level) / (high - low)) * FoamConfig.ScanStep - FoamConfig.ScanInside
		end
	end
	return nil
end

function ShoreFoam.step(foam: Foam, now: number)
	local points = foam.Points
	if foam.Scanned < #points then
		for _ = 1, math.min(FoamConfig.PointsPerFrame, #points - foam.Scanned) do
			foam.Scanned += 1
			scan(foam, points[foam.Scanned])
		end
		return
	end
	local intensity = WaveMath.getIntensity()
	local visible: { boolean } = {}
	for index, point in points do
		-- Tinggi ombak diambil di garis air terakhir, bukan di tepi daratan.
		local guess = point.Edge + point.Outward * point.Distance
		local level = WaveMath.getHeight(guess.X, guess.Z, now, intensity)
		local distance = shoreline(point, level)
		visible[index] = distance ~= nil
		if distance then
			point.Distance = distance
			local position = point.Edge + point.Outward * distance
			point.Attachment.WorldCFrame = CFrame.fromMatrix(
				Vector3.new(position.X, level + FoamConfig.Lift, position.Z),
				Vector3.xAxis,
				Vector3.yAxis
			)
		end
	end
	for index, point in points do
		point.Beam.Enabled = visible[index] and visible[point.Next]
	end
end

function ShoreFoam.destroy(foam: Foam)
	foam.Folder:Destroy()
end

return ShoreFoam
