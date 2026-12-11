--!strict
-- PlotShowcaseService: memajang pemilik tiap boat slip agar pemain lain (terutama pemula) melihat "goal" nyata.
-- Setiap slip punya 1 Model showcase greybox di Studio (Tag "PlotShowcase", Attribute SlipIndex sama dengan slip):
--   * Part "StatsBoard"    -> server memasang SurfaceGui "StatsGui" (statistik per mode + total, bahasa Inggris).
--   * Part "MannequinSpot" -> posisi & arah hadap mannequin avatar pemilik (model diam, semua part di-anchor).
-- Murni tampilan server -> replikasi ke semua klien. Tidak ada Remote; data diambil dari PlayerDataService.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local Types = require(ReplicatedStorage.Shared.Types)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local PlotService = require(script.Parent.PlotService)

local SHOWCASE_TAG = "PlotShowcase"
local ShowcaseConfig = Config.Lobby.Showcase

local PlotShowcaseService = {}

type Entry = {
	showcase: Model,
	gui: SurfaceGui?,
	mannequin: Model?,
	refreshQueued: boolean,
}

local entries: { [Player]: Entry } = {}

local function findShowcase(slip: BasePart): Model?
	local index = slip:GetAttribute("SlipIndex")
	for _, showcase in CollectionService:GetTagged(SHOWCASE_TAG) do
		if showcase:IsA("Model") and showcase:GetAttribute("SlipIndex") == index then
			return showcase
		end
	end
	return nil
end

-- 1234567 -> "1.2M"
local function compact(value: number): string
	if value >= 1e9 then
		return string.format("%.1fB", value / 1e9)
	elseif value >= 1e6 then
		return string.format("%.1fM", value / 1e6)
	elseif value >= 1e4 then
		return string.format("%.1fK", value / 1e3)
	end
	return tostring(value)
end

local function row(parent: Instance, name: string, cells: { string }, order: number, color: Color3?)
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.fromScale(1, 0.075)
	frame.LayoutOrder = order
	frame.Parent = parent
	local width = 1 / #cells
	for i, text in cells do
		Greybox.label(`Cell{i}`, text, {
			Size = UDim2.fromScale(width, 1),
			Position = UDim2.fromScale(width * (i - 1), 0),
			TextXAlignment = if i == 1 then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center,
			TextColor3 = color or Greybox.Colors.Text,
		}, frame)
	end
end

local function buildBoard(player: Player, profile: Types.PlayerProfile, board: BasePart): SurfaceGui
	local gui = Instance.new("SurfaceGui")
	gui.Name = "StatsGui"
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 50
	gui.LightInfluence = 0
	gui.MaxDistance = 120

	local container = Greybox.frame("Container", {
		Size = UDim2.fromScale(1, 1),
	}, gui)
	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0.04, 0)
	padding.PaddingBottom = UDim.new(0.04, 0)
	padding.PaddingLeft = UDim.new(0.05, 0)
	padding.PaddingRight = UDim.new(0.05, 0)
	padding.Parent = container
	local layout = Instance.new("UIListLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0.008, 0)
	layout.Parent = container

	Greybox.label("Title", `{player.DisplayName}'s Ship`, {
		Size = UDim2.fromScale(1, 0.12),
		Font = Enum.Font.GothamBold,
		LayoutOrder = 1,
	}, container)

	local dim = Color3.fromRGB(190, 190, 190)
	row(container, "ModeHeader", { "Mode", "Wins", "Voyages", "Streak" }, 2, dim)
	for i, mode in Config.Modes.Order do
		local stats = profile.Stats.Modes[mode :: Types.ModeName]
		local locked = Config.Modes.Modes[mode].RequiresLateGame and not profile.UnlockedLateGame
		if locked then
			row(container, `Mode_{mode}`, { mode, "Locked", "", "" }, 2 + i, dim)
		else
			row(container, `Mode_{mode}`, {
				mode,
				compact(stats.Won),
				compact(stats.Played),
				compact(stats.WinStreak),
			}, 2 + i)
		end
	end

	local totals = profile.Stats.Totals
	local totalRows = {
		{ "Damage_Enemies", "Enemy Damage", compact(totals.EnemyDamage) },
		{ "Damage_Ships", "Ship Damage", compact(totals.ShipDamage) },
		{ "EnemiesKilled", "Enemies Defeated", compact(totals.EnemiesKilled) },
		{ "Repairs", "Repairs", compact(totals.Repairs) },
		{ "Playtime", "Playtime", string.format("%.1f h", totals.PlaytimeSeconds / 3600) },
	}
	for i, info in totalRows do
		row(container, info[1], { info[2], info[3] }, 20 + i)
	end

	gui.Parent = board
	return gui
end

local function refreshBoard(player: Player)
	local entry = entries[player]
	local profile = PlayerDataService:GetProfile(player)
	if not entry or not profile then
		return
	end
	local board = entry.showcase:FindFirstChild("StatsBoard")
	if not board or not board:IsA("BasePart") then
		warn(`[Showcase] {entry.showcase:GetFullName()} tidak punya Part "StatsBoard"`)
		return
	end
	if entry.gui then
		entry.gui:Destroy()
	end
	entry.gui = buildBoard(player, profile, board)
end

-- Gabungkan perubahan profil beruntun menjadi 1 refresh.
local function queueRefresh(player: Player)
	local entry = entries[player]
	if not entry or entry.refreshQueued then
		return
	end
	entry.refreshQueued = true
	task.delay(ShowcaseConfig.BoardRefreshDelay, function()
		if entries[player] == entry then
			entry.refreshQueued = false
			refreshBoard(player)
		end
	end)
end

local function spawnMannequin(player: Player, entry: Entry)
	local spot = entry.showcase:FindFirstChild("MannequinSpot")
	if not ShowcaseConfig.MannequinEnabled or not spot or not spot:IsA("BasePart") then
		return
	end

	local model: Model? = nil
	for attempt = 1, ShowcaseConfig.MannequinLoadAttempts do
		local ok, result = pcall(Players.CreateHumanoidModelFromUserIdAsync, Players, player.UserId)
		if ok then
			model = result
			break
		end
		warn(`[Showcase] Gagal memuat avatar {player.Name} (percobaan {attempt}): {result}`)
		task.wait(attempt)
	end
	-- Pemain bisa keluar / slip berganti selama yield.
	if not model or entries[player] ~= entry then
		if model then
			model:Destroy()
		end
		return
	end

	model.Name = "Mannequin"
	model:SetAttribute("OwnerUserId", player.UserId)
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.Anchored = true
			descendant.CanTouch = false
		elseif descendant:IsA("Script") or descendant:IsA("LocalScript") then
			descendant:Destroy() -- Animate & sejenisnya tidak dibutuhkan untuk patung diam
		end
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None -- nama sudah ada di papan
		humanoid.BreakJointsOnDeath = false
	end

	-- Kaki berdiri di atas MannequinSpot, menghadap arah LookVector spot.
	-- Pivot model (HumanoidRootPart) tidak berada di dasar kaki: hitung jarak pivot -> dasar bounding box.
	local boxCFrame, size = model:GetBoundingBox()
	local pivotAboveFeet = model:GetPivot().Position.Y - (boxCFrame.Position.Y - size.Y / 2)
	local feet = (spot.CFrame * CFrame.new(0, spot.Size.Y / 2, 0)).Position
	local position = feet + Vector3.new(0, pivotAboveFeet, 0)
	local look = spot.CFrame.LookVector * Vector3.new(1, 0, 1)
	model:PivotTo(CFrame.lookAt(position, position + look))
	model.Parent = entry.showcase
	entry.mannequin = model
end

local function onPlotAssigned(player: Player, slip: BasePart)
	local showcase = findShowcase(slip)
	if not showcase then
		warn(`[Showcase] Tidak ada Model bertag {SHOWCASE_TAG} untuk SlipIndex {slip:GetAttribute("SlipIndex")}`)
		return
	end
	local entry: Entry = { showcase = showcase, gui = nil, mannequin = nil, refreshQueued = false }
	entries[player] = entry
	showcase:SetAttribute("OwnerUserId", player.UserId)
	refreshBoard(player) -- no-op jika profil belum dimuat; ProfileLoaded akan memicu ulang
	task.spawn(spawnMannequin, player, entry)
end

local function onPlotReleased(player: Player)
	local entry = entries[player]
	if not entry then
		return
	end
	entries[player] = nil
	entry.showcase:SetAttribute("OwnerUserId", nil)
	if entry.gui then
		entry.gui:Destroy()
	end
	if entry.mannequin then
		entry.mannequin:Destroy()
	end
end

function PlotShowcaseService:Start()
	PlotService.PlotAssigned:Connect(onPlotAssigned)
	PlotService.PlotReleased:Connect(onPlotReleased)
	PlayerDataService.ProfileLoaded:Connect(refreshBoard)
	PlayerDataService.ProfileUpdated:Connect(queueRefresh)
	-- Slip yang sudah dibagikan sebelum service ini Start (urutan Start antar modul tidak dijamin).
	for _, player in Players:GetPlayers() do
		local slip = PlotService:GetSlip(player)
		if slip and not entries[player] then
			onPlotAssigned(player, slip)
		end
	end
end

return PlotShowcaseService
