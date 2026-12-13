--!strict
-- TreasureService: peta harta tersembunyi & galian tanda X (vault Design/Map_and_Exploration bagian 5).
-- 1. Setiap pulau punya 1 Treasure Map yang diselipkan di balik salah satu batu.
-- 2. Diambil -> tanda X muncul di tanah, map, dan minimap untuk seluruh kru.
-- 3. Digali dengan Shovel sampai penuh -> Treasure muncul (TreasureItemService).
-- Kontrak: Workspace.World.Props > Model "TreasureMapItem" (ProximityPrompt "TakeMapPrompt") dan
--   Model "TreasureMark" (Tag "TreasureMark", Attribute Progress, Required).
-- Posisi X baru direplikasi ke klien setelah petanya ditemukan.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local MapMarkerService = require(script.Parent.MapMarkerService)
local TreasureItemService = require(script.Parent.TreasureItemService)
local WorldService = require(script.Parent.WorldService)

local TreasureConfig = Config.Treasure
local MapItemConfig = TreasureConfig.MapItem
local DigConfig = TreasureConfig.Dig

local DISTANCE_TOLERANCE = 6 -- toleransi latensi di atas jarak prompt (studs)
local ROCK_GAP = 1.2 -- jarak item peta dari sisi batu (studs)

type Mark = { Model: Model, Marker: Configuration, IslandType: string, CFrame: CFrame, Progress: number }

local TreasureService = {}

local random = Random.new()
local marks: { Mark } = {}
local hiddenMaps: { [Model]: (finder: Player) -> () } = {} -- peta yang belum diambil
local lastDig: { [Player]: number } = {}
local populated = false

local function reveal(island: Model, digSpot: CFrame, finder: Player)
	local model = PropFactory.build("TreasureMark", digSpot)
	model:SetAttribute("Progress", 0)
	model:SetAttribute("Required", DigConfig.Required)
	CollectionService:AddTag(model, "TreasureMark")
	model.Parent = ContainerService:GetPropsFolder()

	table.insert(marks, {
		Model = model,
		Marker = MapMarkerService:AddTreasure(island.Name, digSpot.Position),
		IslandType = island:GetAttribute("IslandType") :: string,
		CFrame = digSpot,
		Progress = 0,
	})
	Net.event("GameNotify"):FireAllClients({ Type = "MapFound", Finder = finder.DisplayName })
	print(`[Treasure] {finder.Name} menemukan peta di {island.Name}`)
end

local function hideMap(island: Model)
	local props = ContainerService:GetPropsFolder()
	local center = (island.PrimaryPart :: BasePart).Position

	local hidingRock = random:NextInteger(1, MapItemConfig.RockCount)
	local itemFrame: CFrame? = nil
	for index = 1, MapItemConfig.RockCount do
		local spot = IslandSpots.take(island)
		local size = random:NextNumber(MapItemConfig.RockSizeMin, MapItemConfig.RockSizeMax)
		PropFactory.rock(size, spot).Parent = props
		if index == hidingRock then
			-- Sisi luar batu (membelakangi tengah pulau) supaya tidak langsung terlihat.
			local outward = (spot.Position - center) * Vector3.new(1, 0, 1)
			local direction = if outward.Magnitude > 0.1 then outward.Unit else Vector3.xAxis
			itemFrame = CFrame.new(spot.Position + direction * (size / 2 + ROCK_GAP)) * spot.Rotation
		end
	end
	local frame = itemFrame :: CFrame
	local digSpot = IslandSpots.take(island, frame.Position, DigConfig.MinDistanceFromMap)

	local item = PropFactory.build("TreasureMapItem", frame)
	local function take(finder: Player)
		hiddenMaps[item] = nil
		item:Destroy()
		reveal(island, digSpot, finder)
	end
	hiddenMaps[item] = take

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "TakeMapPrompt"
	prompt.ActionText = "Take"
	prompt.ObjectText = "Treasure Map"
	prompt.HoldDuration = MapItemConfig.HoldDuration
	prompt.MaxActivationDistance = MapItemConfig.ActivationDistance
	prompt.RequiresLineOfSight = false
	prompt.Parent = item.PrimaryPart
	prompt.Triggered:Connect(function(player)
		local reach = MapItemConfig.ActivationDistance + DISTANCE_TOLERANCE
		if not item.Parent or not GameSessionService:IsMember(player) then
			return
		end
		if not CharacterCheck.isNear(player, frame.Position, reach) then
			return
		end
		take(player)
	end)
	item.Parent = props
end

local function populate()
	if populated then
		return
	end
	populated = true
	for _, island in WorldService:GetIslands() do
		hideMap(island)
	end
end

function TreasureService:Init()
	WorldService.MapReady:Connect(populate)
	Players.PlayerRemoving:Connect(function(player)
		lastDig[player] = nil
	end)
end

function TreasureService:Start()
	if WorldService:GetMapData() then
		populate()
	end
end

local function nearestMark(position: Vector3): number?
	local best: number? = nil
	local bestDistance = DigConfig.Distance
	for index, mark in marks do
		local distance = (mark.CFrame.Position - position).Magnitude
		if distance <= bestDistance then
			best, bestDistance = index, distance
		end
	end
	return best
end

-- Alat uji (DevService): ambil semua Treasure Map yang belum ditemukan.
function TreasureService:RevealAll(finder: Player)
	for _, take in table.clone(hiddenMaps) do
		take(finder)
	end
end

-- Letak tanda X terdekat yang belum digali, sejauh apa pun.
function TreasureService:GetNearestMark(position: Vector3): CFrame?
	local best: CFrame? = nil
	local bestDistance = math.huge
	for _, mark in marks do
		local distance = (mark.CFrame.Position - position).Magnitude
		if distance < bestDistance then
			best, bestDistance = mark.CFrame, distance
		end
	end
	return best
end

-- Satu ayunan Shovel di tanda X terdekat.
function TreasureService:Dig(player: Player, tool: ToolsTypes.ToolInfo): (boolean, string?)
	local root = CharacterCheck.aliveRoot(player)
	if not root then
		return false, "Unavailable"
	end
	local index = nearestMark(root.Position)
	if not index then
		return false, "NothingToDig"
	end
	local now = os.clock()
	if now - (lastDig[player] or 0) < tool.UseCooldown then
		return false, "Cooldown"
	end
	lastDig[player] = now

	local mark = marks[index]
	mark.Progress = math.min(mark.Progress + (tool.DigPower or 1), DigConfig.Required)
	mark.Model:SetAttribute("Progress", mark.Progress)
	local notify = Net.event("GameNotify")
	notify:FireAllClients({
		Type = "Dig",
		Position = mark.CFrame.Position,
		Ratio = mark.Progress / DigConfig.Required,
	})
	if mark.Progress < DigConfig.Required then
		return true, nil
	end

	table.remove(marks, index)
	mark.Model:Destroy()
	mark.Marker:SetAttribute("Dug", true)
	TreasureItemService:Spawn(TreasureConfig.ByIsland[mark.IslandType], mark.CFrame)
	notify:FireAllClients({ Type = "ChestFound", Finder = player.DisplayName })
	print(`[Treasure] {player.Name} menggali peti`)
	return true, nil
end

return TreasureService
