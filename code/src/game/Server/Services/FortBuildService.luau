--!strict
-- FortBuildService: meriam, Barracks, & Workshop Fortress. Pemain menahan tombol di tiang untuk menuang Gold (boleh patungan)
-- sampai naik level. Harga & angka: FortBuildsConfig. Meriam ditembakkan pemain lewat CannonService.
-- Kontrak: Workspace.World > Folder "FortSites" > Part "Post" (Tag "FortSite"; Attribute SiteId, Build, Level, Paid)
--   > ProximityPrompt "SitePrompt"; Model "<SiteId>" (PrimaryPart "Platform", Model "Cannon") atau area (World/BuildArea). Folder ini di luar
--   Landmasses supaya peluru meriam tidak mengenai alasnya sendiri.
-- Pesan: GameNotify { Type = "FortDenied", Error } dan { Type = "FortBuilt", Build, Level }.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ConfigTypes = require(ReplicatedStorage.Shared.Config.FortBuildsConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewTraining = require(script.Parent.Parent.Fort.CrewTraining)
local BuildArea = require(script.Parent.Parent.World.BuildArea)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local FortRestore = require(script.Parent.Parent.World.FortRestore)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local CannonService = require(script.Parent.CannonService)
local FortGateService = require(script.Parent.FortGateService)
local FortressService = require(script.Parent.FortressService)
local GameSessionService = require(script.Parent.GameSessionService)
local GoldService = require(script.Parent.GoldService)
local WorldService = require(script.Parent.WorldService)

local BuildsConfig = Config.FortBuilds
local PostConfig = BuildsConfig.Post
local PlatformConfig = BuildsConfig.Platform

local TEXT = {
	Build = "Hold: Build",
	Upgrade = "Hold: Upgrade",
	Title = "%s  Lv %d",
	NextLevel = "Lv %d: %s\n%d / %d Gold",
	Max = "MAX",
}

type Site = {
	Info: ConfigTypes.Site,
	Build: ConfigTypes.Build,
	Base: CFrame,
	Post: BasePart,
	Label: TextLabel,
	Prompt: ProximityPrompt,
	Level: number, -- 0 = belum dibangun
	Paid: number, -- Gold yang sudah dituang untuk level berikutnya
	Model: Model?,
}

local FortBuildService = {}

local sites: { Site } = {}
local folder: Folder
local pouring: { [Player]: Site } = {}

-- ===== Akibat tiap level menurut Build. `stats` nil = level 0 (kosong). =====

local function installCannon(site: Site, stats: any)
	local model = Instance.new("Model")
	model.Name = site.Info.Id
	local platform = Instance.new("Part")
	platform.Name = "Platform"
	platform.Anchored = true
	platform.Size = PlatformConfig.Size
	platform.Color = PlatformConfig.Color
	platform.Material = Enum.Material.SmoothPlastic
	platform.CFrame = site.Base * CFrame.new(0, PlatformConfig.Size.Y / 2, 0)
	platform.Parent = model
	model.PrimaryPart = platform
	model.Parent = folder
	CannonService:Install(model, CFrame.new(0, PlatformConfig.Size.Y / 2, 0), stats)
	site.Model = model
end

local function refreshArea(site: Site)
	if site.Model then
		site.Model:Destroy()
		site.Model = nil
	end
	local size = site.Build.Area
	if size and site.Level > 0 then
		local area = BuildArea.create(site.Info.Build, site.Level, site.Base, size, BuildsConfig.AreaColor)
		area.Parent = folder
		site.Model = area
	end
end

local EFFECTS: { [string]: (site: Site, stats: any) -> () } = {
	Cannon = function(site, stats)
		local model = site.Model
		local cannon = model and model:FindFirstChild("Cannon") :: Model
		if stats and cannon then
			CannonService:SetStats(cannon, stats)
		elseif stats then
			installCannon(site, stats)
		elseif model and cannon then
			CannonService:Vacate(cannon)
			model:Destroy()
			site.Model = nil
		end
	end,
	Barracks = function(site, stats)
		refreshArea(site)
		CrewTraining.setBonus(if stats then stats.DamagePercent else 0)
	end,
	Workshop = function(site, stats)
		refreshArea(site)
		local percent = if stats then stats.HealthPercent else 0
		FortressService:SetHealthBonus(percent)
		FortGateService:SetHealthBonus(percent)
	end,
}

-- ===== Tampilan =====

local function labelText(site: Site): string
	local title = TEXT.Title:format(site.Build.DisplayName, site.Level)
	local coming = site.Build.Levels[site.Level + 1]
	if not coming then
		return `{title}\n{TEXT.Max}`
	end
	local values: { number } = {}
	for _, key in site.Build.DetailKeys do
		table.insert(values, coming[key])
	end
	local detail = site.Build.Detail:format(table.unpack(values))
	return `{title}\n{TEXT.NextLevel:format(site.Level + 1, detail, site.Paid, coming.Cost)}`
end

local function refresh(site: Site)
	site.Post:SetAttribute("Level", site.Level)
	site.Post:SetAttribute("Paid", site.Paid)
	site.Label.Text = labelText(site)
	site.Prompt.ActionText = if site.Level == 0 then TEXT.Build else TEXT.Upgrade
	site.Prompt.Enabled = site.Build.Levels[site.Level + 1] ~= nil
end

local function setLevel(site: Site, level: number)
	site.Level, site.Paid = level, 0
	EFFECTS[site.Info.Build](site, site.Build.Levels[level])
	refresh(site)
end

-- ===== Menuang Gold =====

-- Hanya pemain anggota sesi yang berdiri di dekat tiang.
local function canUse(player: Player, site: Site): boolean
	local reach = PostConfig.ActivationDistance + PostConfig.DistanceTolerance
	return GameSessionService:IsMember(player)
		and not CharacterCheck.isSeated(player)
		and CharacterCheck.isNear(player, site.Post.Position, reach)
end

-- Satu tuangan. false = selesai atau tidak bisa dilanjutkan.
local function pourOnce(player: Player, site: Site): boolean
	local coming = site.Build.Levels[site.Level + 1]
	if not coming or not canUse(player, site) then
		return false
	end
	local portion = math.ceil(coming.Cost / BuildsConfig.Pour.Steps)
	local amount = math.min(portion, coming.Cost - site.Paid, math.floor(GoldService:Get(player)))
	if amount <= 0 or not GoldService:Spend(player, amount) then
		Net.event("GameNotify"):FireClient(player, { Type = "FortDenied", Error = "NotEnoughGold" })
		return false
	end
	site.Paid += amount
	if site.Paid < coming.Cost then
		refresh(site)
		return true
	end
	setLevel(site, site.Level + 1)
	Net.event("GameNotify"):FireAllClients({ Type = "FortBuilt", Build = site.Info.Build, Level = site.Level })
	return false
end

local function startPouring(player: Player, site: Site)
	if pouring[player] then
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

-- ===== Membangun titik =====

local function createSite(info: ConfigTypes.Site, top: CFrame): Site
	local build = BuildsConfig.Builds[info.Build]
	local base = top * CFrame.new(info.Position) * CFrame.Angles(0, math.rad(info.Yaw), 0)
	local post = Instance.new("Part")
	post.Name = "Post"
	post.Anchored = true
	post.Size = PostConfig.Size
	post.Color = PostConfig.Color
	post.Material = Enum.Material.SmoothPlastic
	post.CFrame = base * CFrame.new(build.PostOffset + Vector3.new(0, PostConfig.Size.Y / 2, 0))
	post:SetAttribute("SiteId", info.Id)
	post:SetAttribute("Build", info.Build)

	local site: Site = {
		Info = info,
		Build = build,
		Base = base,
		Post = post,
		Label = WorldLabel.create(post, "", {
			Height = PostConfig.Size.Y / 2 + 3,
			MaxDistance = PostConfig.LabelDistance,
			Lines = 4,
		}),
		Prompt = Prompts.create(post, {
			Name = "SitePrompt",
			ObjectText = info.DisplayName,
			KeyboardKeyCode = PostConfig.Key,
			GamepadKeyCode = PostConfig.GamepadKey,
			MaxActivationDistance = PostConfig.ActivationDistance,
		}),
		Level = 0,
		Paid = 0,
		Model = nil,
	}
	site.Prompt.Triggered:Connect(function(player)
		startPouring(player, site)
	end)
	site.Prompt.TriggerEnded:Connect(function(player)
		pouring[player] = nil
	end)
	CollectionService:AddTag(post, "FortSite")
	refresh(site)
	post.Parent = folder
	return site
end

function FortBuildService:Start()
	folder = Instance.new("Folder")
	folder.Name = "FortSites"
	local top = WorldService:GetFortressTop()
	local counts: { [string]: number } = {}
	for _, info in BuildsConfig.Sites do
		local count = (counts[info.Build] or 0) + 1
		counts[info.Build] = count
		if count <= (BuildsConfig.Builds[info.Build].MaxPerFort or math.huge) then
			table.insert(sites, createSite(info, top))
		else
			warn(`[Fort] Titik {info.Id} dilewati: {info.Build} melebihi MaxPerFort`)
		end
	end
	-- Tiang bangunan baru ada setelah Fortress beroperasi.
	local fortress = WorldService:GetFortress()
	local world = (fortress.Parent :: Instance).Parent
	FortRestore.observe(fortress, function(restored)
		folder.Parent = if restored then world else nil
	end)
	Players.PlayerRemoving:Connect(function(player)
		pouring[player] = nil
	end)
end

-- ===== Alat uji (DevService) =====

-- Semua titik ke level tertinggi (`max`) atau kembali kosong, tanpa Gold.
function FortBuildService:SetAll(max: boolean)
	for _, site in sites do
		setLevel(site, if max then #site.Build.Levels else 0)
	end
end

return FortBuildService
