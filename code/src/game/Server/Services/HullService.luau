--!strict
-- HullService: kerusakan per bagian hull, lubang air, kebocoran (DOT), tambal dengan Wood, dan pemulihan HP kapal.
-- Damage meriam/musuh lewat CombatService (tim "Crew") -> bagian terdekat dari titik kena (merembet bila penuh).
-- HP kapal selalu berkurang penuh lewat ShipService:ChangeHealth; lubang hanya menentukan bocor & tambal.
-- Kontrak: Kapal > Part "HullHole" (Tag "HullHole", Attribute Level, Section, WoodPerLevel, anak Part "HullHoleSide" dan
--   ProximityPrompt "RepairPrompt" + ParticleEmitter "Splash"). Kapal berdek bawah (ShipStats.LowerDeck): lubangnya di
--   dinding dek bawah dan airnya menyucur ke dalam (World/WaterLeak), tanpa "Splash".
-- Status HUD: ReplicatedStorage > Configuration "ShipHull" (Attribute Holes, Levels, Recovering).
-- Pesan gagal: Remote GameNotify { Type = "RepairFailed", Error = "NoWood" }.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local Interaction = require(script.Parent.Parent.Interaction)
local Compartments = require(script.Parent.Parent.World.Compartments)
local DamageMark = require(script.Parent.Parent.World.DamageMark)
local WaterLeak = require(script.Parent.Parent.World.WaterLeak)
local WoodRepair = require(script.Parent.Parent.World.WoodRepair)
local CombatService = require(script.Parent.CombatService)
local ShipService = require(script.Parent.ShipService)

local HullConfig = Config.Hull
local Visual = HullConfig.Visual
local EPSILON = 1e-3

local HullService = {}

local ship: Model
local hull: BasePart
local status: Configuration
local sections: { any } = {} -- ShipsConfig.HullSection
local parts: Compartments.Compartments
local lowerDeck: number? = nil -- tinggi lantai dek bawah (ShipStats.LowerDeck)
local holeParts: { [number]: BasePart } = {}
local leaks: { [number]: WaterLeak.WaterLeak } = {}
local leakHolds: { [any]: boolean } = {} -- pemilik yang sedang menahan kebocoran
local lastHealth = 0
local lastDamageTime = 0
local recovering = false

local function publishStatus()
	local holes, levels = parts:totals()
	status:SetAttribute("Holes", holes)
	status:SetAttribute("Levels", levels)
	status:SetAttribute("Recovering", recovering)
end

-- Catat HP sekarang sebagai acuan deteksi kerusakan dari luar (kandas dsb.).
local function syncHealth()
	local health = ShipService:GetHealth()
	lastHealth = health
end

-- true bila kapal tenggelam karena perubahan ini.
local function changeHealth(delta: number): boolean
	local sunk = ShipService:ChangeHealth(delta)
	syncHealth()
	return sunk
end

-- ===== Tampilan lubang =====

local function weld(part: BasePart, offset: CFrame)
	local joint = Instance.new("Weld")
	joint.Part0 = hull
	joint.Part1 = part
	joint.C0 = offset
	joint.Parent = part
	part.CFrame = hull.CFrame * offset
end

local function applyLevel(index: number, disc: BasePart, level: number)
	local leak = leaks[index]
	DamageMark.resize(disc, level, if leak then HullConfig.Leak.MarkScale else Visual.Scale)
	if leak then
		leak:Set(level)
	end
	disc:SetAttribute("Level", level)
	local side = disc:FindFirstChild("HullHoleSide")
	if side and side:IsA("BasePart") then
		DamageMark.resize(side, level, Visual.SideScale)
	end
	local splash = disc:FindFirstChild("Splash")
	if splash and splash:IsA("ParticleEmitter") then
		splash.Rate = Visual.SplashRateBase + Visual.SplashRatePerLevel * level
		local speed = Visual.SplashSpeedBase + Visual.SplashSpeedPerLevel * level
		splash.Speed = NumberRange.new(speed * 0.7, speed)
	end
end

local refreshSection: (index: number) -> ()

local function onRepairTriggered(player: Player, index: number)
	local disc = holeParts[index]
	local level = parts:level(index)
	if not disc or level <= 0 then
		return
	end
	if not Interaction.canUse(player, disc.Position, HullConfig.Repair.ActivationDistance) then
		return
	end

	local fixed = WoodRepair.pay(player, level, HullConfig.Repair.WoodPerLevel)
	if fixed <= 0 then
		return
	end
	parts:patch(index, fixed)
	refreshSection(index)
	publishStatus()
end

-- Semburan ke atas dari lubang di dek.
local function addSplash(disc: BasePart)
	-- Sumbu X cakram setelah diputar = atas dunia, jadi "Right" = semburan ke atas.
	local splash = Instance.new("ParticleEmitter")
	splash.Name = "Splash"
	splash.EmissionDirection = Enum.NormalId.Right
	splash.Color = ColorSequence.new(Visual.SplashColor)
	splash.Lifetime = NumberRange.new(0.5, 0.9)
	splash.SpreadAngle = Vector2.new(22, 22)
	splash.Acceleration = Vector3.new(0, -28, 0)
	splash.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35),
		NumberSequenceKeypoint.new(1, 0.1),
	})
	splash.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	splash.LightEmission = 0.3
	splash.Parent = disc
end

local function buildHole(index: number, level: number)
	local section = sections[index]
	local disc = DamageMark.new("HullHole", index * Visual.RollStep)
	disc:SetAttribute("Section", index)
	disc:SetAttribute("WoodPerLevel", HullConfig.Repair.WoodPerLevel)
	CollectionService:AddTag(disc, "HullHole")

	local outward = if section.Center.X < 0 then -1 else 1
	if lowerDeck then
		-- Di dinding dek bawah yang melengkung: sumbu X tanda = normal dinding, ke dalam ruangan.
		local normal = section.Normal or Vector3.new(-outward, 0, 0)
		local back = normal:Cross(Vector3.yAxis).Unit
		local offset = CFrame.fromMatrix(section.Hole + normal * Visual.Lift, normal, back:Cross(normal), back)
		weld(disc, offset)
		leaks[index] = WaterLeak.new(disc, offset.Rotation, section.Hole.Y - lowerDeck, section.Run or 0)
	else
		-- Sumbu X tanda = keluar; diputar 90 derajat di Z agar rebah di dek.
		weld(disc, CFrame.new(section.Hole + Vector3.new(0, Visual.Lift, 0)) * CFrame.Angles(0, 0, math.pi / 2))
		addSplash(disc)
	end

	local side = DamageMark.new("HullHoleSide", (index + #sections) * Visual.RollStep)
	weld(
		side,
		CFrame.new(section.Center.X + outward * Visual.Lift, section.Center.Y + Visual.SideHeight, section.Center.Z)
			* CFrame.Angles(0, if outward < 0 then math.pi else 0, 0)
	)
	side.Parent = disc

	local prompt = Prompts.create(disc, {
		Name = "RepairPrompt",
		ActionText = "Repair",
		ObjectText = "Hole",
		HoldDuration = HullConfig.Repair.HoldDuration,
		MaxActivationDistance = HullConfig.Repair.ActivationDistance,
	})
	prompt.Triggered:Connect(function(player)
		onRepairTriggered(player, index)
	end)

	applyLevel(index, disc, level)
	disc.Parent = ship
	holeParts[index] = disc
end

refreshSection = function(index: number)
	local level = parts:level(index)
	local existing = holeParts[index]
	if level <= 0 then
		if existing then
			existing:Destroy()
			holeParts[index], leaks[index] = nil, nil
		end
		return
	end
	if existing then
		applyLevel(index, existing, level)
	else
		buildHole(index, level)
	end
end

local function refreshAll()
	for index = 1, #sections do
		refreshSection(index)
	end
	publishStatus()
end

-- ===== Damage =====

-- true bila kapal tenggelam karena damage ini.
local function applyHit(worldPosition: Vector3, amount: number): boolean
	parts:hit(hull.CFrame:PointToObjectSpace(worldPosition), amount)
	lastDamageTime = os.clock()
	local sunk = changeHealth(-amount)
	if sunk then
		parts:reset()
	end
	refreshAll()
	return sunk
end

function HullService:DamageRandom(amount: number)
	if #sections == 0 or amount <= 0 then
		return
	end
	local section = sections[math.random(1, #sections)]
	applyHit(hull.CFrame:PointToWorldSpace(section.Center), amount)
end

-- Rusak & lubangi bagian lambung terdekat dari titik dunia `worldPosition` (dipakai tabrakan kapal).
function HullService:DamageAt(worldPosition: Vector3, amount: number): boolean
	if not hull or not hull.Parent or amount <= 0 then
		return false
	end
	return applyHit(worldPosition, amount)
end

-- Lubang yang terbuka, tingkat tertinggi dulu. Position = tempat menambal, lokal Hull.
function HullService:GetHoles(): { { Index: number, Level: number, Position: Vector3 } }
	local holes = {}
	for index, section in sections do
		local level = parts:level(index)
		if level > 0 then
			table.insert(holes, { Index = index, Level = level, Position = section.Hole })
		end
	end
	table.sort(holes, function(a, b)
		return if a.Level == b.Level then a.Index < b.Index else a.Level > b.Level
	end)
	return holes
end

-- Turunkan lubang satu tingkat (kru AI). Biaya Wood diurus pemanggil; false bila sudah tertutup.
function HullService:Patch(index: number): boolean
	local level = parts:level(index)
	if level <= 0 then
		return false
	end
	parts:patch(index, 1)
	refreshSection(index)
	publishStatus()
	return true
end

function HullService:RepairAll()
	parts:reset()
	refreshAll()
end

-- ===== Bocor & pemulihan =====

-- Tahan kebocoran selama `held` (quest darat yang panjang, supaya kapal tidak tenggelam sendiri saat ditinggal).
-- Lubangnya tetap ada dan bocor lagi setelah dilepas. `key` = pemilik; boleh lebih dari satu.
function HullService:HoldLeaks(key: any, held: boolean)
	leakHolds[key] = if held then true else nil
end

local function tick(dt: number)
	local health, maxHealth = ShipService:GetHealth()
	if health < lastHealth - EPSILON then
		lastDamageTime = os.clock() -- kerusakan dari luar HullService (mis. kandas)
	end

	local _, levels = parts:totals()
	if levels > 0 then
		recovering = false
		lastDamageTime = os.clock()
		if next(leakHolds) == nil and changeHealth(-(levels * HullConfig.LeakPerLevel * dt)) then
			HullService:RepairAll()
		end
	else
		health, maxHealth = ShipService:GetHealth()
		recovering = health < maxHealth - EPSILON and os.clock() - lastDamageTime >= HullConfig.Recovery.Delay
		if recovering then
			changeHealth(HullConfig.Recovery.HealthPerSecond * dt)
		else
			lastHealth = health
		end
	end
	publishStatus()
end

function HullService:Init()
	status = Instance.new("Configuration")
	status.Name = "ShipHull"
	status:SetAttribute("Holes", 0)
	status:SetAttribute("Levels", 0)
	status:SetAttribute("Recovering", false)
	status.Parent = ReplicatedStorage
end

-- Bagian lambung, lubang, dan sasaran tembak mengikuti kapal sesi (juga setelah diganti).
local function adoptShip()
	ship, hull = ShipService:WaitForShip()
	table.clear(leaks)
	table.clear(holeParts) -- lubang lama ikut terhapus bersama kapalnya
	recovering = false

	local stats = ShipService:GetStats()
	sections = stats.Sections
	lowerDeck = stats.LowerDeck
	local centers: { Vector3 } = {}
	for index, section in sections do
		centers[index] = section.Center
	end
	parts = Compartments.new(centers, stats.SectionHealth, HullConfig.HoleLevels)

	syncHealth()
	lastDamageTime = os.clock() - HullConfig.Recovery.Delay

	CombatService:Register(ship, {
		Team = "Crew",
		Damage = function(amount, hit)
			return applyHit(hit.Position, amount)
		end,
	})
	publishStatus()
end

function HullService:Start()
	adoptShip()
	ShipService.Replaced:Connect(function(old: Model)
		CombatService:Unregister(old)
		adoptShip()
	end)
	ShipService.Sunk:Connect(function()
		HullService:RepairAll()
		syncHealth()
	end)

	local last = os.clock()
	while true do
		task.wait(HullConfig.TickInterval)
		local now = os.clock()
		Safe.call("Hull", tick, now - last)
		last = now
	end
end

return HullService
