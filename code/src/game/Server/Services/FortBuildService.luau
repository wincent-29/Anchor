--!strict
-- FortBuildService: 8 Titik Bangun Fortress. Pemain memilih bangunan lewat panel, lalu menahan tombol di tiang untuk
-- menuang Gold (boleh patungan). Pilihan, harga, dan angka: FortBuildsConfig. Perilaku: Fort/Defenses.
-- Kontrak: Workspace.World > Folder "FortSites" > Part "Post" (Tag "FortSite"; Attribute SiteId, Build, Level, Paid,
--   Refund = Gold yang kembali bila diganti) > ProximityPrompt "SitePrompt" (kosong: klien membuka panel; terisi:
--   server menuang Gold), "ChangePrompt" (klien membuka panel), "SiteRepairPrompt". Model bangunan di folder yang sama,
--   di luar Landmasses supaya meriam tidak mengenai alasnya sendiri; terdaftar di CombatService (tim "Crew").
-- Remote "FortAction": ("Choose", { Post, Build }).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ConfigTypes = require(ReplicatedStorage.Shared.Config.FortBuildsConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local BuildModels = require(script.Parent.Parent.Fort.BuildModels)
local Defenses = require(script.Parent.Parent.Fort.Defenses)
local SiteTypes = require(script.Parent.Parent.Fort.SiteTypes)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local WoodRepair = require(script.Parent.Parent.World.WoodRepair)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local CombatService = require(script.Parent.CombatService)
local EnemyShipService = require(script.Parent.EnemyShipService)
local FortStorageService = require(script.Parent.FortStorageService)
local FortressService = require(script.Parent.FortressService)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)
local WorldService = require(script.Parent.WorldService)

local BuildsConfig = Config.FortBuilds
local PostConfig = BuildsConfig.Post
local RATE_BURST = 6
local RATE_PER_SECOND = 3

local TEXT = {
	Empty = "%s\nEmpty",
	Planned = "%s\n%d / %d Gold",
	Built = "%s  Lv %d\nNext: %d / %d Gold",
	Max = "%s  Lv %d\nMAX",
	Broken = "%s\nBROKEN",
	Build = "Build",
	Pour = "Hold: Pour Gold",
	Change = "Change",
	Repair = `Repair (up to {BuildsConfig.Repair.WoodPerUse} Wood)`,
}

type Site = SiteTypes.Site

local FortBuildService = {}

local sites: { Site } = {}
local siteOfPost: { [Instance]: Site } = {}
local folder: Folder
local pouring: { [Player]: Site } = {}
local limiter = RateLimiter.new(RATE_BURST, RATE_PER_SECOND)

-- ===== Tampilan =====

local function levelsOf(site: Site): { ConfigTypes.Level }
	return BuildsConfig.Builds[site.Build :: string].Levels
end

-- nil = belum memilih bangunan atau sudah level tertinggi.
local function nextCost(site: Site): number?
	local level = if site.Build then levelsOf(site)[site.Level + 1] else nil
	return if level then level.Cost else nil
end

local function sumOf(shares: { [number]: number }): number
	local sum = 0
	for _, amount in shares do
		sum += amount
	end
	return sum
end

local function labelText(site: Site): string
	if not site.Build then
		return TEXT.Empty:format(site.Info.DisplayName)
	end
	local name = BuildsConfig.Builds[site.Build].DisplayName
	local cost = nextCost(site)
	if site.Level > 0 and site.Health <= 0 then
		return TEXT.Broken:format(name)
	elseif not cost then
		return TEXT.Max:format(name, site.Level)
	elseif site.Level == 0 then
		return TEXT.Planned:format(name, site.Paid, cost)
	end
	return TEXT.Built:format(name, site.Level, site.Paid, cost)
end

local function refresh(site: Site)
	local post = site.Post
	post:SetAttribute("Build", site.Build)
	post:SetAttribute("Level", site.Level)
	post:SetAttribute("Paid", site.Paid)
	post:SetAttribute("Refund", sumOf(site.Pending) + math.floor(sumOf(site.Spent) * BuildsConfig.RefundRatio))
	site.Label.Text = labelText(site)
	site.BuildPrompt.ActionText = if site.Build then TEXT.Pour else TEXT.Build
	site.BuildPrompt.Enabled = site.Build == nil or nextCost(site) ~= nil
	site.ChangePrompt.Enabled = site.Build ~= nil
	site.RepairPrompt.Enabled = site.Level > 0 and site.Health < site.MaxHealth
end

-- Efek tetap dihitung ulang setiap ada bangunan yang jadi, rusak, pulih, atau diganti.
local function applyEffects()
	FortStorageService:SetSlots(Defenses.total(sites, "Storage", "Slots"))
	FortressService:SetArmor(Defenses.total(sites, "Armor", "ArmorPercent") / 100)
end

-- ===== Bangunan =====

local function setHealth(site: Site, value: number)
	local wasBroken = site.Health <= 0
	site.Health = math.clamp(value, 0, site.MaxHealth)
	local broken = site.Health <= 0
	if site.Model and broken ~= wasBroken then
		BuildModels.setBroken(site.Model, broken)
		local barrel = site.Model:FindFirstChild("FortBarrel")
		local prompt = barrel and barrel:FindFirstChild("StoragePrompt")
		if prompt and prompt:IsA("ProximityPrompt") then
			prompt.Enabled = not broken
		end
		applyEffects()
	end
	refresh(site)
end

local function removeModel(site: Site)
	if site.Model then
		CombatService:Unregister(site.Model)
		site.Model:Destroy()
		site.Model = nil
	end
end

local function rebuild(site: Site)
	removeModel(site)
	if site.Level > 0 then
		local stats = Defenses.stats(site)
		local model = BuildModels.create(site, site.Build :: string, site.Level, stats)
		local barrel = model:FindFirstChild("FortBarrel")
		if barrel and barrel:IsA("BasePart") then
			FortStorageService:AddBarrel(barrel)
		end
		CombatService:Register(model, {
			Team = "Crew",
			Damage = function(amount)
				local alive = site.Health > 0
				setHealth(site, site.Health - amount)
				return alive and site.Health <= 0
			end,
		})
		site.Model = model
		site.MaxHealth = stats.Health
		site.Health = stats.Health
		model.Parent = folder
	end
	applyEffects()
	refresh(site)
end

local function refund(site: Site)
	for userId, amount in site.Pending do
		GoldService:AddTo(userId, amount)
	end
	for userId, amount in site.Spent do
		GoldService:AddTo(userId, math.floor(amount * BuildsConfig.RefundRatio))
	end
	table.clear(site.Pending)
	table.clear(site.Spent)
end

-- Hanya pemain anggota sesi yang berdiri di dekat tiang.
local function canUse(player: Player, site: Site): boolean
	local reach = PostConfig.ActivationDistance + PostConfig.DistanceTolerance
	return GameSessionService:IsMember(player)
		and CharacterCheck.aliveRoot(player) ~= nil
		and not CharacterCheck.isSeated(player)
		and CharacterCheck.isNear(player, site.Post.Position, reach)
end

local function choose(player: Player, request: any): (boolean, string?)
	if type(request) ~= "table" or type(request.Build) ~= "string" or typeof(request.Post) ~= "Instance" then
		return false, "Invalid"
	end
	local site = siteOfPost[request.Post]
	if not site or not table.find(BuildsConfig.Categories[site.Info.Category], request.Build) then
		return false, "Invalid"
	elseif not canUse(player, site) then
		return false, "TooFar"
	elseif site.Build == request.Build then
		return true, nil
	end
	refund(site)
	site.Build = request.Build
	site.Level, site.Paid = 0, 0
	rebuild(site)
	return true, nil
end

-- ===== Menuang Gold =====

-- Satu tuangan. false = selesai atau tidak bisa dilanjutkan.
local function pourOnce(player: Player, site: Site): boolean
	local cost = nextCost(site)
	if not cost or not canUse(player, site) then
		return false
	end
	local amount =
		math.min(math.ceil(cost / BuildsConfig.Pour.Steps), cost - site.Paid, math.floor(GoldService:Get(player)))
	if amount <= 0 or not GoldService:Spend(player, amount) then
		Net.event("GameNotify"):FireClient(player, { Type = "FortDenied", Error = "NotEnoughGold" })
		return false
	end
	site.Paid += amount
	site.Pending[player.UserId] = (site.Pending[player.UserId] or 0) + amount
	if site.Paid < cost then
		refresh(site)
		return true
	end
	for userId, share in site.Pending do
		site.Spent[userId] = (site.Spent[userId] or 0) + share
	end
	table.clear(site.Pending)
	site.Paid = 0
	site.Level += 1
	rebuild(site)
	Net.event("GameNotify"):FireAllClients({ Type = "FortBuilt", Build = site.Build, Level = site.Level })
	return false
end

local function startPouring(player: Player, site: Site)
	if not site.Build or pouring[player] then
		return
	end
	pouring[player] = site
	while pouring[player] == site and pourOnce(player, site) do
		task.wait(BuildsConfig.Pour.Interval)
	end
	if pouring[player] == site then
		pouring[player] = nil
	end
end

local function repair(player: Player, site: Site)
	if site.Level > 0 and site.Health < site.MaxHealth and canUse(player, site) then
		local healed = WoodRepair.use(player, site.MaxHealth - site.Health, BuildsConfig.Repair)
		if healed > 0 then
			setHealth(site, site.Health + healed)
		end
	end
end

-- ===== Membangun titik =====

local function createSite(info: ConfigTypes.Site, top: CFrame): Site
	local post = Instance.new("Part")
	post.Name = "Post"
	post.Anchored = true
	post.Size = PostConfig.Size
	post.Color = PostConfig.Color
	post.Material = Enum.Material.SmoothPlastic
	post.CFrame = top * CFrame.new(info.Post + Vector3.new(0, PostConfig.Size.Y / 2, 0))
	post:SetAttribute("SiteId", info.Id)

	local function prompt(name: string, text: string, props: { [string]: any }): ProximityPrompt
		props.Name = name
		props.ActionText = text
		props.ObjectText = info.DisplayName
		props.MaxActivationDistance = PostConfig.ActivationDistance
		return Prompts.create(post, props)
	end
	local yaw = if info.Position.Z > 0 and info.Category == "Wall" then math.pi else 0
	local site: Site = {
		Info = info,
		Base = top * CFrame.new(info.Position) * CFrame.Angles(0, yaw, 0),
		Post = post,
		Label = WorldLabel.create(post, "", {
			Height = PostConfig.Size.Y / 2 + 2.5,
			MaxDistance = PostConfig.LabelDistance,
			Lines = 2,
		}),
		BuildPrompt = prompt("SitePrompt", TEXT.Build, {}),
		ChangePrompt = prompt("ChangePrompt", TEXT.Change, {
			KeyboardKeyCode = PostConfig.ChangeKey,
			GamepadKeyCode = PostConfig.ChangeGamepadKey,
			UIOffset = Vector2.new(0, 76),
		}),
		RepairPrompt = prompt("SiteRepairPrompt", TEXT.Repair, {
			KeyboardKeyCode = PostConfig.RepairKey,
			GamepadKeyCode = PostConfig.RepairGamepadKey,
			HoldDuration = BuildsConfig.Repair.HoldDuration,
			UIOffset = Vector2.new(0, -76),
		}),
		Build = nil,
		Level = 0,
		Paid = 0,
		Pending = {},
		Spent = {},
		Health = 0,
		MaxHealth = 0,
		Model = nil,
		ReadyAt = 0,
	}
	site.BuildPrompt.Triggered:Connect(function(player)
		startPouring(player, site)
	end)
	site.BuildPrompt.TriggerEnded:Connect(function(player)
		pouring[player] = nil
	end)
	site.RepairPrompt.Triggered:Connect(function(player)
		repair(player, site)
	end)
	CollectionService:AddTag(post, "FortSite")
	refresh(site)
	post.Parent = folder
	return site
end

local function healAll(amount: number)
	if amount <= 0 then
		return
	end
	FortressService:Heal(amount)
	for _, site in sites do
		if site.Level > 0 and site.Health < site.MaxHealth then
			setHealth(site, site.Health + amount)
		end
	end
end

function FortBuildService:Start()
	local fortress = WorldService:GetFortress()
	local ground = fortress.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	folder = Instance.new("Folder")
	folder.Name = "FortSites"
	folder.Parent = (fortress.Parent :: Instance).Parent
	for _, info in BuildsConfig.Sites do
		local site = createSite(info, top)
		table.insert(sites, site)
		siteOfPost[site.Post] = site
	end

	EnemyShipService:AddSpeedModifier(function(position)
		return Defenses.slowAt(sites, position)
	end)
	Players.PlayerRemoving:Connect(function(player)
		pouring[player] = nil
	end)
	Net.func("FortAction").OnServerInvoke = function(player: Player, action: unknown, value: unknown)
		if action ~= "Choose" or not limiter:check(player) then
			return { Ok = false, Error = "Invalid" }
		end
		local ok, err = choose(player, value)
		return { Ok = ok, Error = err }
	end

	while true do
		local elapsed = task.wait(BuildsConfig.UpdateInterval)
		local now = os.clock()
		for _, site in sites do
			if Defenses.isWorking(site) then
				Defenses.act(site, now)
			end
		end
		healAll(Defenses.total(sites, "Repair", "HealPerSecond") * elapsed)
	end
end

-- ===== Alat uji (DevService) =====

-- Isi semua titik dengan pilihan bangunan bergiliran di level tertinggi, tanpa Gold.
function FortBuildService:FillAll()
	for index, site in sites do
		if not site.Build then
			local options = BuildsConfig.Categories[site.Info.Category]
			site.Build = options[(index - 1) % #options + 1]
		end
		refund(site)
		site.Paid = 0
		site.Level = #levelsOf(site)
		rebuild(site)
	end
end

function FortBuildService:Reset()
	for _, site in sites do
		refund(site)
		site.Build, site.Level, site.Paid = nil, 0, 0
		rebuild(site)
	end
end

-- `ratio` = bagian HP maksimum yang hilang.
function FortBuildService:DamageAll(ratio: number)
	for _, site in sites do
		if site.Level > 0 then
			setHealth(site, site.Health - site.MaxHealth * ratio)
		end
	end
end

return FortBuildService
