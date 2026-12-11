--!strict
-- PlotService: setiap pemain di Lobby mendapat 1 boat slip (plot) di Dock + kapalnya sendiri.
-- Slip = Part bertag "BoatSlip" (Attribute SlipIndex, DockName) di Workspace.Lobby.Docks (greybox di Studio).
-- Kapal = clone dari ServerStorage.Assets.Ships.<ShipId> (greybox "StarterShip" sampai sistem kapal ada).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")

local SLIP_TAG = "BoatSlip"
local DEFAULT_SHIP_ID = "StarterShip"
-- Pusat Hull berada 1.5 stud di atas anchor slip; kapal diputar agar haluan menghadap ke laut.
local SHIP_OFFSET = CFrame.new(0, 1.5, 0) * CFrame.Angles(0, math.pi, 0)

local PlotService = {}

local assignedEvent = Instance.new("BindableEvent")
local releasedEvent = Instance.new("BindableEvent")
-- (player, slip) setelah pemain mendapat slip + kapal.
PlotService.PlotAssigned = assignedEvent.Event
-- (player, slip) saat pemain keluar dan slip dikosongkan.
PlotService.PlotReleased = releasedEvent.Event

local slipOf: { [Player]: BasePart } = {}
local shipOf: { [Player]: Model } = {}
local shipsFolder: Folder

local function freeSlips(): { BasePart }
	local taken: { [BasePart]: boolean } = {}
	for _, slip in slipOf do
		taken[slip] = true
	end
	local free = {}
	for _, slip in CollectionService:GetTagged(SLIP_TAG) do
		if slip:IsA("BasePart") and not taken[slip] then
			table.insert(free, slip)
		end
	end
	table.sort(free, function(a, b)
		return (a:GetAttribute("SlipIndex") or 0) < (b:GetAttribute("SlipIndex") or 0)
	end)
	return free
end

local function spawnShip(player: Player, slip: BasePart)
	local templates = ServerStorage:FindFirstChild("Assets")
	local template = templates
		and templates:FindFirstChild("Ships")
		and (templates :: any).Ships:FindFirstChild(DEFAULT_SHIP_ID)
	if not template then
		warn("[Plot] Template kapal tidak ditemukan: ServerStorage.Assets.Ships." .. DEFAULT_SHIP_ID)
		return
	end
	local ship = template:Clone() :: Model
	ship.Name = `Ship_{player.UserId}`
	ship:SetAttribute("OwnerUserId", player.UserId)
	ship:PivotTo(slip.CFrame * SHIP_OFFSET)
	ship.Parent = shipsFolder
	shipOf[player] = ship
end

local function onPlayerAdded(player: Player)
	local slip = freeSlips()[1]
	if not slip then
		warn(`[Plot] Tidak ada slip kosong untuk {player.Name}`)
		return
	end
	slipOf[player] = slip
	slip:SetAttribute("OwnerUserId", player.UserId)
	spawnShip(player, slip)
	assignedEvent:Fire(player, slip)
end

local function onPlayerRemoving(player: Player)
	local slip = slipOf[player]
	if slip then
		slip:SetAttribute("OwnerUserId", nil)
		releasedEvent:Fire(player, slip)
	end
	local ship = shipOf[player]
	if ship then
		ship:Destroy()
	end
	slipOf[player] = nil
	shipOf[player] = nil
end

function PlotService:Init()
	shipsFolder = Instance.new("Folder")
	shipsFolder.Name = "LobbyShips"
	shipsFolder.Parent = workspace
end

function PlotService:Start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

-- Slip (plot) milik pemain (nil jika belum dapat).
function PlotService:GetSlip(player: Player): BasePart?
	return slipOf[player]
end

-- Kapal pemain di Dock (nil jika belum ada).
function PlotService:GetShip(player: Player): Model?
	return shipOf[player]
end

-- Posisi berdiri di dek kapal pemain (dari Attachment "DeckSpawn*"), diurutkan.
function PlotService:GetDeckSpawns(player: Player): { CFrame }
	local ship = shipOf[player]
	local spawns = {}
	if not ship then
		return spawns
	end
	local attachments = {}
	for _, descendant in ship:GetDescendants() do
		if descendant:IsA("Attachment") and string.sub(descendant.Name, 1, 9) == "DeckSpawn" then
			table.insert(attachments, descendant)
		end
	end
	table.sort(attachments, function(a, b)
		return a.Name < b.Name
	end)
	for _, attachment in attachments do
		table.insert(spawns, attachment.WorldCFrame)
	end
	return spawns
end

return PlotService
