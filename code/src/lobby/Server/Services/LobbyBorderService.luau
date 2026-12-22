--!strict
-- LobbyBorderService: dinding tak terlihat supaya pemain Lobby tidak bisa masuk ke air.
-- * Pulau = persegi sederhana dari Config.Lobby.Border.Land. Dermaga = tepat mengikuti lantainya (dibaca dari collider
--   FishboneDock, jadi ikut berubah bila ukuran dermaga diubah) dan menyatu dengan pulau tanpa celah.
-- * Setiap kapal dikelilingi dinding di atas pagarnya. Pintunya ada di papan titian: terbuka bila ada kapal, tertutup
--   saat kru pemiliknya Staging/berangkat atau slipnya kosong.
-- * Pengaman: pemain yang tetap jatuh ke air atau berada di tempat yang salah dipindahkan ke tempat semestinya.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local CrewService = require(script.Parent.CrewService)
local Outline = require(script.Parent.Parent.Border.Outline)
local PlotService = require(script.Parent.PlotService)
local ShipRing = require(script.Parent.Parent.Border.ShipRing)

local BorderConfig = Config.Lobby.Border

local SLIP_TAG = "BoatSlip"
local DECK_NAMES = { Collider_Deck = true, Pad = true }
local GANGPLANK_NAME = "Collider_Gangplank"

type Berth = {
	Slip: BasePart,
	Door: ShipRing.Door,
	Gate: BasePart,
	DockSpot: CFrame, -- tempat berdiri di dermaga, di depan papan titian
	Ship: Model?,
	Ring: Model?,
}

local LobbyBorderService = {}

local folder: Folder
local berths: { [BasePart]: Berth } = {}

local function wall(name: string, size: Vector3, cframe: CFrame, parent: Instance): BasePart
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Transparency = 1
	part.CastShadow = false
	part.CanTouch = false
	part.Size = size
	part.CFrame = cframe
	part.Parent = parent
	return part
end

local function rectWall(name: string, rect: Outline.Rect, bottom: number, top: number): BasePart
	return wall(
		name,
		Vector3.new(rect.MaxX - rect.MinX, top - bottom, rect.MaxZ - rect.MinZ),
		CFrame.new((rect.MinX + rect.MaxX) / 2, (bottom + top) / 2, (rect.MinZ + rect.MaxZ) / 2),
		folder
	)
end

local function nearestSlip(position: Vector3): BasePart?
	local best, bestDistance = nil, math.huge
	for _, slip in CollectionService:GetTagged(SLIP_TAG) do
		if slip:IsA("BasePart") then
			local distance = (slip.Position - position).Magnitude
			if distance < bestDistance then
				best, bestDistance = slip, distance
			end
		end
	end
	return best
end

-- Papan titian menyambung lantai cabang dermaga ke pagar kapal di slip terdekat.
local function addBerth(plank: BasePart, area: { Outline.Rect }, openings: { Outline.Rect })
	local slip = nearestSlip(plank.Position)
	if not slip or berths[slip] then
		return
	end
	local center = slip.CFrame:PointToObjectSpace(plank.Position)
	local side = math.sign(center.X)
	local minZ, maxZ = center.Z - plank.Size.X / 2, center.Z + plank.Size.X / 2
	local function span(nearX: number, farX: number): Outline.Rect
		return Outline.rect(
			slip.CFrame:PointToWorldSpace(Vector3.new(side * nearX, 0, minZ)),
			slip.CFrame:PointToWorldSpace(Vector3.new(side * farX, 0, maxZ))
		)
	end
	local gateX = BorderConfig.GateDistance
	local thickness = BorderConfig.Thickness
	table.insert(area, span(gateX, math.abs(center.X) + plank.Size.Z / 2))
	table.insert(openings, span(gateX - thickness, gateX))
	local floorY = plank.Position.Y
	berths[slip] = {
		Slip = slip,
		Door = { Side = side, MinZ = minZ, MaxZ = maxZ },
		Gate = rectWall("Gate", span(gateX, gateX + thickness), BorderConfig.BottomY, BorderConfig.TopY),
		DockSpot = CFrame.new(
			slip.CFrame:PointToWorldSpace(Vector3.new(side * BorderConfig.DockSpotDistance, 0, center.Z))
					* Vector3.new(1, 0, 1)
				+ Vector3.new(0, floorY + BorderConfig.StandHeight, 0)
		),
	}
end

local function buildLobby()
	local dock = workspace:WaitForChild("Lobby"):WaitForChild("Docks"):WaitForChild("FishboneDock")
	local area: { Outline.Rect } = {}
	local openings: { Outline.Rect } = {}
	for _, land in BorderConfig.Land do
		table.insert(area, Outline.rect(land.From, land.To))
	end
	for _, part in dock:GetDescendants() do
		if not part:IsA("BasePart") then
			continue
		end
		if DECK_NAMES[part.Name] then
			local half = part.Size / 2
			table.insert(
				area,
				Outline.rect(
					part.CFrame:PointToWorldSpace(Vector3.new(-half.X, 0, -half.Z)),
					part.CFrame:PointToWorldSpace(Vector3.new(half.X, 0, half.Z))
				)
			)
		elseif part.Name == GANGPLANK_NAME then
			addBerth(part, area, openings)
		end
	end
	for _, rect in Outline.walls(area, openings, BorderConfig.Thickness) do
		rectWall("Wall", rect, BorderConfig.BottomY, BorderConfig.TopY)
	end
	for _, fence in BorderConfig.Fences do
		local rect = Outline.rect(fence.From, fence.To)
		rectWall("Fence", rect, math.min(fence.From.Y, fence.To.Y), math.max(fence.From.Y, fence.To.Y))
	end
end

local function updateRing(berth: Berth, ship: Model?)
	if berth.Ship == ship then
		return
	end
	if berth.Ring then
		berth.Ring:Destroy()
		berth.Ring = nil
	end
	berth.Ship = ship
	if not ship then
		return
	end
	local ring = Instance.new("Model")
	ring.Name = `ShipRing{berth.Slip:GetAttribute("SlipIndex") or ""}`
	ShipRing.build(ship, berth.Slip.CFrame, berth.Door, BorderConfig.ShipWallHeight, function(size, cframe)
		wall("ShipWall", size, cframe, ring)
	end)
	ring.Parent = folder
	berth.Ring = ring
end

local function isAboard(berth: Berth, position: Vector3): boolean
	local point = berth.Slip.CFrame:PointToObjectSpace(position)
	local half = berth.Slip.Size / 2
	return math.abs(point.X) < half.X
		and point.Z > -half.Z - BorderConfig.BowOverhang
		and point.Z < half.Z
		and position.Y > BorderConfig.WaterY
end

local function step()
	local sealed: { [Berth]: boolean } = {}
	local berthOf: { [Player]: Berth } = {} -- kapal tempat pemain harus berada
	for _, player in Players:GetPlayers() do
		local host = CrewService:GetBoardedHost(player)
		local slip = host and PlotService:GetSlip(host)
		local berth = slip and berths[slip]
		if host and berth and PlotService:GetShip(host) then
			berthOf[player] = berth
			sealed[berth] = true
		end
	end

	local shipAt: { [BasePart]: Model } = {}
	for _, player in Players:GetPlayers() do
		local slip, ship = PlotService:GetSlip(player), PlotService:GetShip(player)
		if slip and ship then
			shipAt[slip] = ship
		end
	end
	for slip, berth in berths do
		updateRing(berth, shipAt[slip])
		berth.Gate.CanCollide = sealed[berth] or berth.Ship == nil
	end

	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if not character or not root or not root:IsA("BasePart") then
			continue
		end
		local home = berthOf[player]
		if home then
			if not isAboard(home, root.Position) then
				CrewService:ReturnAboard(player)
			end
			continue
		end
		if root.Position.Y < BorderConfig.WaterY then
			local spawnPoint = workspace:FindFirstChildWhichIsA("SpawnLocation")
			if spawnPoint then
				character:PivotTo(spawnPoint.CFrame * CFrame.new(0, BorderConfig.StandHeight, 0))
			end
			continue
		end
		-- Bukan anggota kru, tapi masih di atas kapal yang baru saja ditutup.
		for berth in sealed do
			if isAboard(berth, root.Position) then
				character:PivotTo(berth.DockSpot)
				break
			end
		end
	end
end

function LobbyBorderService:Init()
	-- Air Roblox di file place setinggi lembah ombak, jadi menembus laut kita. Pemain tidak bisa berenang di Lobby.
	workspace.Terrain:Clear()
	folder = Instance.new("Folder")
	folder.Name = BorderConfig.FolderName
	folder.Parent = workspace
end

function LobbyBorderService:Start()
	buildLobby()
	while true do
		Safe.call("LobbyBorder", step)
		task.wait(BorderConfig.CheckInterval)
	end
end

return LobbyBorderService
