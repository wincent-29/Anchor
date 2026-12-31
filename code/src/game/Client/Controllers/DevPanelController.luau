--!strict
-- Panel developer untuk mempercepat pengujian. Hanya muncul untuk pemain yang diizinkan server (DevGate); pelaksananya DevService.
-- Buka/tutup: F2 atau tombol "DEV" di tepi kanan layar. Sengaja polos tanpa animasi.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local IslandCatalog = require(ReplicatedStorage.GameShared.IslandCatalog)
local FlySimulation = require(ReplicatedStorage.GameShared.FlySimulation)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local NoCooldown = require(ReplicatedStorage.GameShared.NoCooldown)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local AimState = require(script.Parent.Parent.AimState)
local DevGate = require(script.Parent.Parent.DevGate)
local StudioKit = require(script.Parent.Parent.Ui.StudioKit)

local DevConfig = Config.Dev

local WIDTH = 270
local ROW_HEIGHT = 26
local GAP = 4
local SECTION_HEIGHT = 26
local INFO_HEIGHT = 100 -- lima baris + cadangan bila teks wave terlipat
local SUBHEADER_HEIGHT = 20
local COLORS = StudioKit.Colors
local style, button, numberBox, setOn = StudioKit.style, StudioKit.button, StudioKit.numberBox, StudioKit.setOn

local TEXT = {
	Errors = {
		NoCharacter = "No living character.",
		NotDown = "You are not down.",
		NoShip = "Ship is not available.",
		SameShip = "Your crew is already using that ship.",
		NoSea = "No open sea near that spot in an unlocked layer.",
		NoIsland = "No island found.",
		NoQuest = "Every quest on this island is finished. Press Restart Quest.",
		NoQuestIsland = "Pick an island below first.",
		NotOnMap = "No island on this map can be replaced.",
		NoMark = "No X yet. Press Reveal All X first.",
		Full = "No room left for that item.",
		NotOnIsland = "Stand on an island first.",
		NoSpot = "No spawn point of that kind here.",
		SpotsInModel = "These points come from the island model. Move them there.",
		AlreadyOwned = "You already hold that tool or a better one. Turn on Unlimited Slots.",
		HotbarFull = "Hotbar is full. Turn on Unlimited Slots.",
		HandsFull = "Stand up with empty hands first.",
		NoAlly = "No ally ships.",
		FleetFull = "The fleet is full. Press Clear Allies.",
		MarkLocked = "That spot is in a locked layer.",
		CrewFull = "No crew slots left. Press Clear Crew AI.",
		GuardsFull = "Every guard post is taken. Press Clear Test Guards.",
		WaveRunning = "A wave is already running. Press Reset Wave first.",
		WaveNotSafe = "Safe time is already over.",
		Invalid = "Invalid value.",
		NoAccess = "This account is not allowed to use developer tools.",
		Failed = "Command failed. Check the Output window.",
	} :: { [string]: string },
	Ready = "Ready",
	Opened = "▼",
	Closed = "▶",
	CloseAll = "Close All",
	Info = "Seed %s\nLayer %d / unlocked %d of %d\nPos %d, %d, %d\nShip HP %d\nWave: %s (%s)",
}

local DevPanelController = {}

local player = Players.LocalPlayer
local content: ScrollingFrame
local container: GuiObject -- tempat baris berikutnya: badan bagian yang sedang diisi
local closers: { () -> () } = {}
local status: TextLabel
local order = 0

-- ===== Elemen dasar =====

local function label(text: string, height: number, color: Color3): TextLabel
	order += 1
	local object = Instance.new("TextLabel")
	style(object, text, COLORS.Panel)
	object.TextColor3 = color
	object.BackgroundTransparency = 1
	object.TextXAlignment = Enum.TextXAlignment.Left
	object.TextWrapped = true
	object.LayoutOrder = order
	object.Size = UDim2.new(1, 0, 0, height)
	object.Parent = container
	return object
end

local function subheader(text: string)
	label(text, SUBHEADER_HEIGHT, COLORS.Header)
end

local function stack(parent: Instance)
	local list = Instance.new("UIListLayout")
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, GAP)
	list.Parent = parent
end

-- Bagian yang bisa dibuka & ditutup lewat judulnya; awalnya tertutup. Baris sesudahnya masuk ke badannya.
local function section(title: string)
	local body = Instance.new("Frame")
	body.Name = `{title} Body`
	body.BackgroundTransparency = 1
	body.Size = UDim2.fromScale(1, 0)
	body.AutomaticSize = Enum.AutomaticSize.Y
	stack(body)

	local toggle: TextButton
	local function setOpen(open: boolean)
		body.Visible = open
		toggle.Text = `{if open then TEXT.Opened else TEXT.Closed}  {title}`
		toggle.TextColor3 = if open then COLORS.Header else COLORS.Text
	end
	toggle = button(title, function()
		setOpen(not body.Visible)
	end)
	toggle.TextXAlignment = Enum.TextXAlignment.Left
	toggle.Size = UDim2.new(1, 0, 0, SECTION_HEIGHT)
	local inset = Instance.new("UIPadding")
	inset.PaddingLeft = UDim.new(0, 8)
	inset.Parent = toggle
	setOpen(false)
	table.insert(closers, function()
		setOpen(false)
	end)

	toggle.LayoutOrder, body.LayoutOrder = order + 1, order + 2
	order += 2
	toggle.Parent, body.Parent = content, content
	container = body
end

-- Satu baris berisi beberapa elemen selebar sama.
local function row(items: { GuiObject })
	order += 1
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.LayoutOrder = order
	frame.Size = UDim2.new(1, 0, 0, ROW_HEIGHT)
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, GAP)
	list.Parent = frame
	for index, item in items do
		item.LayoutOrder = index
		item.Size = UDim2.new(1 / #items, -GAP * (#items - 1) / #items, 1, 0)
		item.Parent = frame
	end
	frame.Parent = container
end

-- ===== Perintah =====

local function run(action: string, value: any?): boolean
	local ok, result = pcall(function()
		return Net.func("DevAction"):InvokeServer(action, value)
	end)
	local success = ok and type(result) == "table" and result.Ok == true
	if success then
		status.Text = `{TEXT.Ready}: {action}`
		status.TextColor3 = COLORS.Text
	else
		local code = if ok and type(result) == "table" then result.Error else nil
		status.Text = TEXT.Errors[code or "Failed"] or TEXT.Errors.Failed
		status.TextColor3 = COLORS.Error
	end
	return success
end

-- Tombol nyala/mati yang keadaannya disimpan server di Attribute pemain.
local function attributeToggle(text: string, action: string, attribute: string): TextButton
	local function isOn(): boolean
		return player:GetAttribute(attribute) == true
	end
	local object = button(text, function()
		run(action, not isOn())
	end)
	player:GetAttributeChangedSignal(attribute):Connect(function()
		setOn(object, isOn())
	end)
	setOn(object, isOn())
	return object
end

local function command(text: string, action: string, value: any?): TextButton
	return button(text, function()
		run(action, value)
	end)
end

-- ===== Bagian panel =====

local function buildMovement()
	section("MOVEMENT")
	-- Melihat animasi dari segala arah: tanpa shiftlock, serangan mengikuti arah badan.
	local freeCamera
	freeCamera = button("Free Camera (no shift lock)", function()
		AimState.FreeCamera = not AimState.FreeCamera
		setOn(freeCamera, AimState.FreeCamera)
	end)
	row({ freeCamera })
	subheader("Fly: Space up, Ctrl down")
	local function flying(): boolean
		return ((player:GetAttribute(FlySimulation.SpeedAttribute) or 0) :: number) > 0
	end
	local readFly: () -> number
	local flyBox
	flyBox, readFly = numberBox("FlySpeed", DevConfig.FlySpeed, function()
		if flying() then
			run("Fly", readFly())
		end
	end)
	local flyButton = button("Fly", function()
		run("Fly", if flying() then 0 else readFly())
	end)
	player:GetAttributeChangedSignal(FlySimulation.SpeedAttribute):Connect(function()
		setOn(flyButton, flying())
	end)
	row({ flyButton, flyBox })

	local walkBox, readWalk = numberBox("WalkSpeed", DevConfig.WalkSpeed)
	row({
		button("Set Walk Speed", function()
			run("WalkSpeed", readWalk())
		end),
		walkBox,
	})

	local god = attributeToggle("God Mode", "GodMode", "DevGodMode")
	row({ god, command("Heal", "Heal") })
	row({
		attributeToggle("No Cooldown", "NoCooldown", NoCooldown.Attribute),
		attributeToggle("Full Resource", "FreeResources", FreeResources.Attribute),
	})
	row({ command("Down Me", "Down"), command("Revive Me", "Revive"), command("Respawn", "Respawn") })
end

-- Dipanggil paling akhir (menunggu peta siap); `body` = bagian yang sudah disiapkan di urutannya.
local function buildProgress(body: GuiObject)
	container = body
	local travel = true
	local travelButton: TextButton
	travelButton = button("Travel there with ship", function()
		travel = not travel
		setOn(travelButton, travel)
	end)
	setOn(travelButton, travel)
	row({ travelButton })

	-- Jumlah layer bergantung mode, jadi tombolnya dibuat setelah peta siap.
	while not Workspace:GetAttribute("MapLayerCount") do
		Workspace:GetAttributeChangedSignal("MapLayerCount"):Wait()
	end
	local layerCount = Workspace:GetAttribute("MapLayerCount") :: number
	local buttons: { GuiObject } = {}
	for layer = 1, layerCount + 1 do
		local final = layer > layerCount
		local object = button(if final then "Final" else `Layer {layer}`, function()
			run("Progress", { Layer = math.min(layer, layerCount), Final = final, Travel = travel })
		end)
		local function refresh()
			local finalUnlocked = Workspace:GetAttribute("FinalUnlocked") == true
			setOn(object, finalUnlocked == final and (final or Workspace:GetAttribute("UnlockedLayer") == layer))
		end
		Workspace:GetAttributeChangedSignal("UnlockedLayer"):Connect(refresh)
		Workspace:GetAttributeChangedSignal("FinalUnlocked"):Connect(refresh)
		refresh()
		table.insert(buttons, object)
	end
	row(buttons)
end

local function buildTeleport()
	section("TELEPORT")
	row({ command("Fortress", "Teleport", "Fortress"), command("Ship Deck", "Teleport", "Ship") })
	row({ command("Next Island", "Teleport", "NextIsland"), command("Nearest X", "Teleport", "NearestMark") })
	row({ command("Next Merchant", "Teleport", "NextMerchant") })
end

local function buildItems()
	section("ITEMS")
	local target = "Bag"
	local bagButton: TextButton, shipButton: TextButton
	local function setTarget(choice: string)
		target = choice
		setOn(bagButton, choice == "Bag")
		setOn(shipButton, choice == "Ship")
	end
	bagButton = button("To Backpack", function()
		setTarget("Bag")
	end)
	shipButton = button("To Ship", function()
		setTarget("Ship")
	end)
	setTarget("Bag")
	local amountBox, readAmount = numberBox("ItemAmount", DevConfig.ItemAmount)
	row({ bagButton, shipButton, amountBox })

	local give: { GuiObject } = {}
	for _, resource in Config.Resources.Order do
		table.insert(
			give,
			button(`+ {Config.Resources.Items[resource].DisplayName}`, function()
				run("GiveItem", { Target = target, Resource = resource, Amount = readAmount() })
			end)
		)
		if #give == 2 then
			row(give)
			give = {}
		end
	end
	if #give > 0 then
		row(give)
	end
	row({
		button("Max of Each", function()
			for _, resource in Config.Resources.Order do
				-- Stok kapal berbagi slot: satu tumpukan penuh per jenis supaya semua kebagian.
				local amount = if target == "Ship"
					then Config.Resources.Items[resource].BarrelStack
					else DevConfig.ItemAmount.Max
				run("GiveItem", { Target = target, Resource = resource, Amount = amount })
			end
		end),
		button("Clear", function()
			run("ClearItems", target)
		end),
	})

	local goldBox, readGold = numberBox("GoldAmount", DevConfig.GoldAmount)
	row({
		button("+ Gold", function()
			run("GiveGold", readGold())
		end),
		goldBox,
	})

	local ids: { string } = {}
	for id in Config.Treasure.Treasures do
		table.insert(ids, id)
	end
	table.sort(ids, function(a, b)
		return Config.Treasure.Treasures[a].Gold < Config.Treasure.Treasures[b].Gold
	end)
	local chests: { GuiObject } = {}
	for _, id in ids do
		table.insert(chests, command(Config.Treasure.Treasures[id].DisplayName, "GiveTreasure", id))
		if #chests == 2 then
			row(chests)
			chests = {}
		end
	end
	if #chests > 0 then
		row(chests)
	end
end

-- Tombol dua kolom dari daftar { teks, aksi, nilai }.
local function grid(entries: { { any } }): { GuiObject }
	local all: { GuiObject } = {}
	local items: { GuiObject } = {}
	for index, entry in entries do
		local item = command(entry[1], entry[2], entry[3])
		-- Nama panjang mengecil sendiri supaya tidak meluber ke kolom sebelah.
		local limit = Instance.new("UITextSizeConstraint")
		limit.MaxTextSize = item.TextSize
		limit.Parent = item
		item.TextScaled = true
		table.insert(items, item)
		table.insert(all, item)
		if #items == 2 or index == #entries then
			row(items)
			items = {}
		end
	end
	return all
end

-- Contoh pulau yang sudah punya layout, di bawah laut (server: ShowcaseService).
local function buildShowcase()
	section("ISLAND SHOWCASE")
	for _, group in IslandCatalog.groups() do
		subheader(group.Title)
		local entries = {}
		for _, id in group.Ids do
			table.insert(entries, { IslandCatalog.displayName(id), "Showcase", id })
		end
		grid(entries)
	end
	row({ command("Ruined / Rebuilt (stand on Havenbrook)", "ToggleRebuilt") })
end

-- Quest pulau (server: IslandQuestService). Memilih pulau = quest-nya diulang dan pemain mulai dari kapal di laut; dua
-- tombol teratas berlaku untuk pulau yang dipijak, atau yang terakhir dipilih.
local function buildQuests()
	section("ISLAND QUESTS")
	row({ command("Finish Step", "QuestSkip"), command("Restart Quest", "QuestRestart") })
	subheader("Sail there and start its quests")
	local buttons: { [string]: GuiObject } = {}
	for _, group in IslandCatalog.groups() do
		local entries = {}
		for _, id in group.Ids do
			if Config.IslandQuests.Islands[id] then
				table.insert(entries, { IslandCatalog.displayName(id), "QuestIsland", id })
			end
		end
		if #entries > 0 then
			subheader(group.Title)
			for index, item in grid(entries) do
				buttons[entries[index][3]] = item
			end
		end
	end
	player:GetAttributeChangedSignal("DevQuestIsland"):Connect(function()
		for id, item in buttons do
			setOn(item :: TextButton, player:GetAttribute("DevQuestIsland") == id)
		end
	end)
end

local function buildTools()
	section("TOOLS")
	local function isUnlimited(): boolean
		return player:GetAttribute(EquippedTool.UnlimitedAttribute) == true
	end
	local unlimited = button("Unlimited Slots", function()
		run("UnlimitedSlots", not isUnlimited())
	end)
	player:GetAttributeChangedSignal(EquippedTool.UnlimitedAttribute):Connect(function()
		setOn(unlimited, isUnlimited())
	end)
	row({ unlimited })
	local entries: { { any } } = {}
	for _, toolId in Config.Tools.Order do
		table.insert(entries, { Config.Tools.Tools[toolId].DisplayName, "GiveTool", toolId })
	end
	table.insert(entries, { "Reset Tools", "ResetTools" })
	grid(entries)
end

-- Musuh darat per spesies, urut d1 -> d4. Muncul di depan pemain; galeri = semua musuh sebagai patung.
local function buildEnemies()
	section("ENEMIES")
	subheader("Spawn in front of you")
	row({ command("Enemy Gallery", "EnemyGallery"), command("Kill All Enemies", "KillEnemies") })
	row({ command("+ Crew AI Beside You", "SpawnCrewAi", "Deckhand"), command("Clear Crew AI", "ClearCrewAi") })
	local ids: { string } = {}
	for enemyId in Config.Enemies.Land do
		table.insert(ids, enemyId)
	end
	local land = Config.Enemies.Land
	table.sort(ids, function(a, b)
		local first, second = land[a], land[b]
		if first.Species ~= second.Species then
			return first.Species > second.Species -- Skeleton lebih dulu
		elseif first.Level ~= second.Level then
			return first.Level < second.Level
		end
		return a < b
	end)
	local entries: { { any } } = {}
	local species: string? = nil
	for _, enemyId in ids do
		local info = land[enemyId]
		if info.Species ~= species then
			grid(entries)
			entries = {}
			species = info.Species
			subheader(info.Species)
		end
		table.insert(entries, { `d{info.Level} {info.DisplayName}`, "SpawnEnemy", enemyId })
	end
	grid(entries)
end

-- Kapal musuh, muncul di laut dekat kapal pemain. Kapal bertingkat (d1 -> d4) lebih dulu.
local function buildEnemyShips()
	section("ENEMY SHIPS")
	subheader("Spawn near your ship")
	local ships = Config.Enemies.Ships
	local ids: { string } = {}
	for shipId in ships do
		table.insert(ids, shipId)
	end
	table.sort(ids, function(a, b)
		local first, second = ships[a].Level or math.huge, ships[b].Level or math.huge
		if first ~= second then
			return first < second
		end
		return a < b
	end)
	local entries: { { any } } = {}
	for _, shipId in ids do
		local info = ships[shipId]
		local prefix = if info.Level then `d{info.Level} ` else ""
		table.insert(entries, { prefix .. info.DisplayName, "SpawnEnemyShip", shipId })
	end
	grid(entries)
end

local function buildCombat()
	section("COMBAT")
	local freeze = button("Freeze Enemies", function()
		run("FreezeEnemies", Workspace:GetAttribute("DevEnemiesFrozen") ~= true)
	end)
	Workspace:GetAttributeChangedSignal("DevEnemiesFrozen"):Connect(function()
		setOn(freeze, Workspace:GetAttribute("DevEnemiesFrozen") == true)
	end)
	row({ freeze, command("Kill All Enemies", "KillEnemies") })
	local states = button("Show AI States", function()
		run("SquadStates", Workspace:GetAttribute("DevSquadStates") ~= true)
	end)
	Workspace:GetAttributeChangedSignal("DevSquadStates"):Connect(function()
		setOn(states, Workspace:GetAttribute("DevSquadStates") == true)
	end)
	row({ states })
	row({ command("Force Wave", "ForceWave"), command("Reset Wave", "ResetWave") })
	row({ command("Skip Wave Safe Time", "SkipWaveSafe") })
	row({ command("Fort HP 100%", "FortressHealth", 1), command("Fort HP 50%", "FortressHealth", 0.5) })
end

local function buildFortress()
	section("FORTRESS")
	row({ command("Max All Buildings", "FortSites", true), command("Reset Buildings", "FortSites", false) })
	row({ command("Raid the Fort", "RaidFortress"), command("Beach Raid", "BeachRaid") })
	row({ command("Open Gates", "FortGates", true), command("Close Gates", "FortGates", false) })
	row({ command("Repair Gates", "FortGates"), command("Fort HP 10%", "FortressHealth", 0.1) })
	row({ command("Add Test Guards", "TestGuards", true), command("Clear Test Guards", "TestGuards", false) })
	row({ command("Down All Guards", "DownGuards"), command("Reset to Abandoned", "FortAbandoned") })
end

local function buildCrewAi()
	section("CREW AI")
	local entries: { { any } } = {}
	for _, roleId in Config.AICrew.RoleOrder do
		table.insert(entries, { `+ {Config.AICrew.Roles[roleId].DisplayName}`, "SpawnCrewAi", roleId })
	end
	grid(entries)
	row({ command("Down All Crew AI", "DownCrewAi"), command("Clear Crew AI", "ClearCrewAi") })
end

-- Captain's Wheel & armada (ShipOrderService, FleetService).
local function buildFleet()
	section("FLEET & ORDERS")
	subheader("Hold C on the ship: left = Sail, right = Combat")
	row({ command("Fleet Battle Test", "FleetBattle") })
	row({ command("+ Ally Ship", "AddAlly"), command("Clear Allies", "ClearAllies") })
	row({ command("Mark Next Island", "MarkNextIsland"), command("Ally HP 20%", "AllyHealth", 0.2) })
	row({ command("Sink an Ally", "SinkAlly") })
end

local function buildShip()
	section("SHIP")
	row({ command("Call Ship Here", "CallShip"), command("Return to Dock", "DockShip") })
	row({
		command("HP 100%", "ShipHealth", 1),
		command("50%", "ShipHealth", 0.5),
		command("10%", "ShipHealth", 0.1),
		command("Sink", "ShipHealth", 0),
	})
	row({
		command("Hole (small)", "HullDamage", 30),
		command("Hole (big)", "HullDamage", 150),
		command("Close Holes", "HullDamage", 0),
	})
	row({
		command("Use Starter Ship", "ChangeShip", "StarterShip"),
		command("Use Wavebreaker", "ChangeShip", "Wavebreaker"),
	})
	row({ command("Bilge Test Ship", "BilgeTestShip") })
	subheader("Ship parts (look only)")
	local parts = Config.ShipParts
	for index = 1, #parts.SetOrder, 2 do
		local buttons = {}
		for offset = 0, 1 do
			local setId = parts.SetOrder[index + offset]
			if setId then
				table.insert(buttons, command(parts.Sets[setId].DisplayName, "ShipSet", setId))
			end
		end
		row(buttons)
	end
end

local function buildWorld()
	section("WORLD")
	row({ command("Reveal All X", "RevealMaps"), command("Refill Containers", "RefillContainers") })
	row({ command("Restock Merchants", "RestockMerchants") })
	-- Loot, musuh, & ambang wave seolah kru berisi sekian orang; isi pulau & kapal Roaming dibagi ulang.
	local sizeBox, readSize = numberBox("CrewSize", DevConfig.CrewSize)
	row({
		button("Test Crew Size", function()
			run("CrewSize", math.round(readSize()))
		end),
		sizeBox,
		command("Real Size", "CrewSize", 0),
	})
end

-- Menata titik spawn pulau yang dipijak. Hasilnya dicetak ke Output untuk ditempel ke IslandLayoutsConfig.
local SPOT_KINDS = { "Tool", "Container", "Mark", "Merchant", "Enemy" }

local function buildSpawnPoints()
	section("SPAWN POINTS")
	subheader("Of this island")
	local show = button("Show Points", function()
		run("ShowSpawnPoints", player:GetAttribute("DevSpawnPoints") ~= true)
	end)
	player:GetAttributeChangedSignal("DevSpawnPoints"):Connect(function()
		setOn(show, player:GetAttribute("DevSpawnPoints") == true)
	end)
	row({ show, command("Reroll Islands", "RerollIslands") })

	local selected = SPOT_KINDS[1]
	local choices: { [string]: TextButton } = {}
	local items: { GuiObject } = {}
	local function choose(kind: string)
		selected = kind
		for name, object in choices do
			setOn(object, name == kind)
		end
	end
	for _, kind in SPOT_KINDS do
		local object = button(kind, function()
			choose(kind)
		end)
		choices[kind] = object
		table.insert(items, object)
		if #items == 3 or kind == SPOT_KINDS[#SPOT_KINDS] then
			row(items)
			items = {}
		end
	end
	choose(selected)
	row({
		button("+ Add Here", function()
			run("SpawnPoint", { Action = "Add", Kind = selected })
		end),
		button("- Remove Nearest", function()
			run("SpawnPoint", { Action = "Remove", Kind = selected })
		end),
	})
	row({ command("Print Layout to Output", "SpawnPoint", { Action = "Print" }) })
end

local function shipHealth(): number
	local controls = ReplicatedStorage:FindFirstChild("ShipControls")
	local control = controls and controls:FindFirstChildOfClass("Configuration")
	return if control then (control:GetAttribute("Health") or 0) :: number else 0
end

local function watchInfo(info: TextLabel, panel: GuiObject)
	while true do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if panel.Visible and root and root:IsA("BasePart") then
			local position = root.Position
			info.Text = TEXT.Info:format(
				tostring(Workspace:GetAttribute("MapSeed") or "-"),
				HexGrid.layerAt(position.X, position.Z, Config.World.Map.HexRadius),
				WorldProgress.unlockedLayer(),
				(Workspace:GetAttribute("MapLayerCount") or 0) :: number,
				math.round(position.X),
				math.round(position.Y),
				math.round(position.Z),
				math.round(shipHealth()),
				tostring(Workspace:GetAttribute("WavePhase") or "-"),
				tostring(Workspace:GetAttribute("DevWaveTimer") or "-")
			)
		end
		task.wait(DevConfig.InfoInterval)
	end
end

function DevPanelController:Start()
	if not DevGate.waitForAccess() then
		return
	end
	FlySimulation.initialize()

	local gui = Greybox.screen("DevPanel", { DisplayOrder = 100 })

	local panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(1, 0.5)
	panel.Position = UDim2.new(1, -44, 0.5, 0)
	panel.Size = UDim2.new(0, WIDTH, 0.86, 0)
	panel.BackgroundColor3 = COLORS.Panel
	panel.BackgroundTransparency = 0.1
	panel.BorderSizePixel = 0
	panel.Active = true
	panel.Visible = false
	panel.Parent = gui

	content = Instance.new("ScrollingFrame")
	content.Name = "Content"
	content.BackgroundTransparency = 1
	content.BorderSizePixel = 0
	content.Size = UDim2.fromScale(1, 1)
	content.CanvasSize = UDim2.new()
	content.AutomaticCanvasSize = Enum.AutomaticSize.Y
	content.ScrollBarThickness = 5
	content.Parent = panel
	stack(content)
	container = content
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 8)
	padding.PaddingRight = UDim.new(0, 12)
	padding.PaddingTop = UDim.new(0, 6)
	padding.PaddingBottom = UDim.new(0, 6)
	padding.Parent = content

	StudioKit.opener(gui, panel, "DEV", 0, "ToggleDevPanel")

	status = label(TEXT.Ready, 36, COLORS.Text)
	local info = label("", INFO_HEIGHT, COLORS.Text)
	row({
		button(TEXT.CloseAll, function()
			for _, close in closers do
				close()
			end
		end),
	})
	buildMovement()
	section("GAME PROGRESS")
	local progress = container
	buildTeleport()
	buildShowcase()
	buildQuests()
	buildItems()
	buildTools()
	buildEnemies()
	buildEnemyShips()
	buildCombat()
	buildFortress()
	buildCrewAi()
	buildFleet()
	buildShip()
	buildWorld()
	buildSpawnPoints()
	gui.Parent = player:WaitForChild("PlayerGui")
	task.spawn(watchInfo, info, panel)
	buildProgress(progress)
end

return DevPanelController
