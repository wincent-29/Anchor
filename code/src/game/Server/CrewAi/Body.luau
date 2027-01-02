--!strict
-- Badan kru AI & guard Fortress: model greybox dan cara bergeraknya. Tidak mengambil keputusan; aksi memakainya lewat Crew.travel.
-- Tiga cara bergerak (Body.Mode):
--   "Ship"    = dilas ke Hull dan digeser di atas petak Deck, jadi tidak tertinggal atau jatuh saat kapal bergerak.
--   "Land"    = Humanoid biasa (PathfindingService, lompat & pindah bila macet).
--   "Transit" = menyeberang kapal <-> darat dengan lompatan melengkung.
-- Kontrak: Workspace.World.<Tag> > Model "<Id>" (Tag "CrewAi" atau "FortGuard"; Part HumanoidRootPart, Body, Head; Humanoid).

local CollectionService = game:GetService("CollectionService")
local PathfindingService = game:GetService("PathfindingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local NpcSwim = require(script.Parent.Parent.World.NpcSwim)
local Sight = require(script.Parent.Parent.World.Sight)
local Deck = require(script.Parent.Deck)
local Places = require(script.Parent.Places)

local CrewConfig = Config.AICrew
local Move = CrewConfig.Move
local Transit = CrewConfig.Transit
local BodyConfig = CrewConfig.Body
local NudgeDistance = Config.Enemies.Siege.NudgeDistance

local TAG = "CrewAi"
local HALF_HEIGHT = BodyConfig.Size.Y / 2
local GOAL_CHANGE = 2 -- tujuan bergeser lebih dari ini = cari jalur lagi
local NUDGES = {
	Vector3.zero,
	Vector3.new(1, 0, 0),
	Vector3.new(-1, 0, 0),
	Vector3.new(0, 0, 1),
	Vector3.new(0, 0, -1),
}

export type Mode = "Ship" | "Land" | "Transit"
export type Body = {
	Model: Model,
	Root: BasePart,
	Humanoid: Humanoid,
	Mode: Mode,
	Speed: number,
	-- Ship
	Weld: Weld?,
	DeckPoint: Vector3, -- pijakan sekarang, lokal Hull
	DeckGoal: Vector3?,
	DeckPath: { Vector3 },
	Facing: Vector3, -- arah hadap lokal Hull
	-- Land
	Ground: BasePart?,
	Goal: Vector3?,
	Path: { Vector3 },
	PathTime: number,
	PathBusy: boolean,
	StuckPoint: Vector3,
	StuckTime: number,
	StuckCount: number,
	-- Transit
	From: Vector3,
	To: () -> Vector3,
	Elapsed: number,
	Duration: number,
	Arrive: (() -> ())?,
}

local Body = {}
Body.Tag = TAG

local flat = Flat.vector

function Body.folder(tag: string): Folder
	local world = EnemyFactory.folder().Parent :: Instance
	local folder = world:FindFirstChild(tag)
	if not folder then
		folder = Instance.new("Folder");
		(folder :: Folder).Name = tag;
		(folder :: Folder).Parent = world
	end
	return folder :: Folder
end

local function attach(model: Model, root: BasePart, name: string, size: Vector3, color: Color3, offset: CFrame)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.CanCollide = false
	part.CanTouch = false
	part.Massless = true
	part.CFrame = root.CFrame * offset
	local weld = Instance.new("Weld")
	weld.Part0 = root
	weld.Part1 = part
	weld.C0 = offset
	weld.Parent = part
	part.Parent = model
end

local function build(id: string, color: Color3, tag: string): (Model, BasePart, Humanoid)
	EnemyFactory.ensureCollisionGroups()
	local model = Instance.new("Model")
	model.Name = id
	local root = Instance.new("Part")
	root.Name = "HumanoidRootPart"
	root.Size = BodyConfig.Size - Vector3.new(0, BodyConfig.HipHeight * 2, 0)
	root.Transparency = 1
	root.CanTouch = false
	root.CollisionGroup = EnemyFactory.CrewGroup -- tidak saling dorong dengan musuh & sesama AI
	root.Parent = model
	model.PrimaryPart = root
	attach(model, root, "Body", BodyConfig.Size, color, CFrame.identity)
	attach(
		model,
		root,
		"Head",
		Vector3.one * BodyConfig.HeadSize,
		color:Lerp(Color3.new(1, 1, 1), 0.5),
		CFrame.new(0, HALF_HEIGHT + BodyConfig.HeadSize / 2, 0)
	)

	local humanoid = Instance.new("Humanoid")
	humanoid.RigType = Enum.HumanoidRigType.R15
	humanoid.RequiresNeck = false
	humanoid.BreakJointsOnDeath = false
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HipHeight = BodyConfig.HipHeight
	humanoid.Parent = model
	CollectionService:AddTag(model, tag)
	return model, root, humanoid
end

local function unweld(body: Body)
	local weld = body.Weld
	if weld then
		weld:Destroy()
		body.Weld = nil
	end
end

local function clearGoals(body: Body)
	body.DeckGoal, body.DeckPath = nil, {}
	body.Goal, body.Path = nil, {}
	body.StuckCount = 0
end

local function updateWeld(body: Body)
	local weld = body.Weld
	if weld then
		weld.C0 = CFrame.lookAlong(body.DeckPoint + Vector3.new(0, HALF_HEIGHT, 0), body.Facing)
	end
end

-- ===== Menempatkan =====

-- Langsung berdiri di dek pada petak terdekat `localPoint`.
function Body.placeOnDeck(body: Body, localPoint: Vector3): boolean
	local hull = Deck.hull()
	local point = Deck.nearest(localPoint)
	if not hull or not point then
		return false
	end
	unweld(body)
	clearGoals(body)
	body.Mode = "Ship"
	body.Ground = nil
	body.DeckPoint = point
	body.Humanoid.PlatformStand = true
	body.Root.CanCollide = false
	body.Root.Massless = true
	local weld = Instance.new("Weld")
	weld.Name = "DeckWeld"
	body.Weld = weld
	updateWeld(body)
	body.Root.CFrame = hull.CFrame * weld.C0
	weld.Part0 = hull
	weld.Part1 = body.Root
	weld.Parent = body.Root
	body.Root.Anchored = false
	return true
end

-- Langsung berdiri di daratan.
function Body.placeOnLand(body: Body, ground: BasePart, point: Vector3)
	local spot = Places.clamp(ground, point)
	local look = flat(body.Root.CFrame.LookVector)
	unweld(body)
	clearGoals(body)
	body.Mode = "Land"
	body.Ground = ground
	body.Root.CFrame = CFrame.lookAlong(
		spot + Vector3.new(0, HALF_HEIGHT + 0.1, 0),
		if look.Magnitude > 0.01 then look.Unit else Vector3.zAxis
	)
	body.Root.Massless = false
	body.Root.CanCollide = true
	body.Root.Anchored = false
	body.Root.AssemblyLinearVelocity = Vector3.zero
	body.Root.AssemblyAngularVelocity = Vector3.zero
	body.Humanoid.PlatformStand = false
	body.Humanoid:ChangeState(Enum.HumanoidStateType.GettingUp)
	body.StuckPoint = spot
	body.StuckTime = os.clock()
	pcall(function()
		body.Root:SetNetworkOwner(nil)
	end)
end

local function create(id: string, color: Color3, speed: number, tag: string): Body
	local model, root, humanoid = build(id, color, tag)
	local body: Body = {
		Model = model,
		Root = root,
		Humanoid = humanoid,
		Mode = "Ship",
		Speed = speed,
		Weld = nil,
		DeckPoint = Vector3.zero,
		DeckGoal = nil,
		DeckPath = {},
		Facing = -Vector3.zAxis,
		Ground = nil,
		Goal = nil,
		Path = {},
		PathTime = 0,
		PathBusy = false,
		StuckPoint = Vector3.zero,
		StuckTime = 0,
		StuckCount = 0,
		From = Vector3.zero,
		To = function()
			return Vector3.zero
		end,
		Elapsed = 0,
		Duration = 0,
		Arrive = nil,
	}
	model.Parent = Body.folder(tag)
	return body
end

-- Kru AI: hasilnya sudah berdiri di dek; nil bila kapal belum siap.
function Body.new(id: string, color: Color3, speed: number): Body?
	local start = if Deck.hull() then Deck.random() else nil
	if not start then
		return nil
	end
	local body = create(id, color, speed, TAG)
	Body.placeOnDeck(body, start)
	return body
end

-- NPC yang tinggal di darat (guard). `tag` = tag Model sekaligus nama foldernya.
function Body.newOnLand(id: string, color: Color3, speed: number, tag: string, ground: BasePart, point: Vector3): Body
	local body = create(id, color, speed, tag)
	Body.placeOnLand(body, ground, point)
	return body
end

-- ===== Menyeberang =====

local function startTransit(body: Body, to: () -> Vector3, arrive: () -> ())
	unweld(body)
	clearGoals(body)
	body.Mode = "Transit"
	body.Root.Anchored = true
	body.Root.CanCollide = false
	body.From = body.Root.Position
	body.To = to
	body.Elapsed = 0
	body.Duration = math.clamp((to() - body.From).Magnitude / Transit.Speed, Transit.MinSeconds, Transit.MaxSeconds)
	body.Arrive = arrive
end

function Body.transitToShip(body: Body)
	local hull = Deck.hull()
	local point = hull and Deck.nearest(hull.CFrame:PointToObjectSpace(body.Root.Position))
	if not hull or not point then
		return
	end
	startTransit(body, function()
		return hull.CFrame:PointToWorldSpace(point + Vector3.new(0, HALF_HEIGHT, 0))
	end, function()
		Body.placeOnDeck(body, point)
	end)
end

function Body.transitToLand(body: Body, ground: BasePart, point: Vector3)
	local spot = Places.clamp(ground, point)
	startTransit(body, function()
		return spot + Vector3.new(0, HALF_HEIGHT, 0)
	end, function()
		Body.placeOnLand(body, ground, spot)
	end)
end

-- ===== Berjalan =====

function Body.stop(body: Body)
	if body.Mode == "Land" and body.Goal then
		body.Humanoid:MoveTo(body.Root.Position)
	end
	clearGoals(body)
end

function Body.face(body: Body, position: Vector3)
	if body.Mode == "Ship" then
		local hull = Deck.hull()
		if hull then
			local direction = flat(hull.CFrame:VectorToObjectSpace(position - body.Root.Position))
			if direction.Magnitude > 0.1 then
				body.Facing = direction.Unit
				updateWeld(body)
			end
		end
	elseif body.Mode == "Land" then
		local direction = flat(position - body.Root.Position)
		if direction.Magnitude > 0.1 then
			body.Root.CFrame = CFrame.lookAlong(body.Root.Position, direction.Unit)
		end
	end
end

-- Mode Ship: jalan ke petak dek terdekat `localPoint`. true bila sudah sampai.
function Body.walkDeck(body: Body, localPoint: Vector3, speed: number): boolean
	local goal = Deck.nearest(localPoint)
	if not goal or (goal - body.DeckPoint).Magnitude < 0.1 then
		body.DeckGoal, body.DeckPath = nil, {}
		return true
	end
	body.Speed = speed
	if goal ~= body.DeckGoal then
		body.DeckGoal = goal
		body.DeckPath = Deck.path(body.DeckPoint, goal)
	end
	return false
end

local function requestPath(body: Body, goal: Vector3, now: number)
	if body.PathBusy or now - body.PathTime < Move.RepathSeconds then
		return
	end
	body.PathBusy = true
	body.PathTime = now
	task.spawn(function()
		local path = PathfindingService:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = true })
		local from = body.Root.Position
		local found = false
		for _, nudge in NUDGES do
			local ok = pcall(function()
				path:ComputeAsync(from, goal + nudge * NudgeDistance)
			end)
			found = ok and path.Status == Enum.PathStatus.Success
			if found then
				break
			end
		end
		body.PathBusy = false
		if body.Goal ~= goal or not found then
			return -- tujuan sudah berganti, atau tidak ada jalur: tetap jalan lurus
		end
		local points: { Vector3 } = {}
		for index, waypoint in path:GetWaypoints() do
			if index > 1 then
				table.insert(points, waypoint.Position)
			end
		end
		body.Path = points
	end)
end

-- Mode Land: jalan ke `point` di daratan yang sama. true bila sudah sedekat `stopDistance`, atau sudah di tepi pulau
-- yang paling dekat dengannya.
function Body.walkLand(body: Body, point: Vector3, stopDistance: number, speed: number): boolean
	local ground = body.Ground
	if not ground then
		return true
	end
	local position = body.Root.Position
	local target = Places.clamp(ground, point)
	local sameLevel = math.abs(target.Y - (position.Y - HALF_HEIGHT)) <= Move.LevelHeight
	if sameLevel and (flat(point - position).Magnitude <= stopDistance or flat(target - position).Magnitude <= 1) then
		Body.stop(body)
		return true
	end
	local now = os.clock()
	body.Humanoid.WalkSpeed = speed
	local goal = body.Goal
	if not goal then
		body.StuckPoint, body.StuckTime = position, now
	end
	if not goal or (goal - target).Magnitude > GOAL_CHANGE then
		goal = target
		body.Goal = target
		body.Path = {}
	end
	local current = goal :: Vector3
	local blocked = not Sight.clear(position, current)
	if #body.Path == 0 and (not sameLevel or blocked or flat(current - position).Magnitude > Move.DirectDistance) then
		requestPath(body, current, now)
	end
	while body.Path[1] and Flat.reached(body.Path[1], position, Move.WaypointReach, Move.LevelHeight) do
		table.remove(body.Path, 1)
	end
	body.Humanoid:MoveTo(body.Path[1] or target)

	-- Macet: lompat & cari jalur lagi; tetap macet = langsung pindah ke tujuan.
	if now - body.StuckTime >= Move.StuckSeconds then
		if flat(position - body.StuckPoint).Magnitude < Move.StuckDistance then
			body.StuckCount += 1
			if body.StuckCount >= Move.StuckLimit then
				Body.placeOnLand(body, ground, target)
				return false
			end
			body.Humanoid.Jump = true
			body.Path = {}
			requestPath(body, current, now)
		else
			body.StuckCount = 0
		end
		body.StuckPoint, body.StuckTime = position, now
	end
	return false
end

-- Dipanggil tiap frame.
function Body.step(body: Body, dt: number)
	if body.Mode == "Ship" then
		local target = body.DeckPath[1]
		if not target then
			return
		end
		local offset = target - body.DeckPoint
		local travel = body.Speed * dt
		if offset.Magnitude <= travel then
			body.DeckPoint = target
			table.remove(body.DeckPath, 1)
		else
			body.DeckPoint += offset.Unit * travel
		end
		if flat(offset).Magnitude > 0.05 then
			body.Facing = flat(offset).Unit
		end
		updateWeld(body)
	elseif body.Mode == "Transit" then
		body.Elapsed += dt
		local alpha = math.min(body.Elapsed / body.Duration, 1)
		local to = body.To()
		local direction = flat(to - body.From)
		local position = body.From:Lerp(to, alpha) + Vector3.new(0, math.sin(alpha * math.pi) * Transit.ArcHeight, 0)
		body.Root.CFrame =
			CFrame.lookAlong(position, if direction.Magnitude > 0.1 then direction.Unit else Vector3.zAxis)
		local arrive = body.Arrive
		if alpha >= 1 and arrive then
			body.Arrive = nil
			arrive()
		end
	elseif body.Ground then
		NpcSwim.step(body.Root, body.Humanoid)
		if body.Root.Position.Y < Places.top(body.Ground) - Move.FallBelow then
			Body.placeOnLand(body, body.Ground, body.Root.Position)
		end
	end
end

-- Tumbang = setengah tembus pandang; mati = tidak terlihat sampai muncul lagi.
function Body.setLook(body: Body, look: "Normal" | "Downed" | "Hidden")
	for _, name in { "Body", "Head" } do
		local part = body.Model:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			part.Transparency = if look == "Hidden" then 1 elseif look == "Downed" then 0.5 else 0
			part.CanQuery = look ~= "Hidden"
		end
	end
end

return Body
