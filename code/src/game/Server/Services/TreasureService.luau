--!strict
-- TreasureService: peta harta tersembunyi & galian tanda X (vault Design/Map_and_Exploration bagian 5).
-- 1. Setiap pulau punya 1 Treasure Map di salah satu titik spawn tool (dibagikan IslandContentService).
-- 2. Diambil -> semua tanda X pulau itu muncul di tanah, map, dan minimap untuk seluruh kru.
-- 3. Digali dengan Shovel sampai penuh -> Treasure muncul (TreasureItemService). Tier-nya naik menurut ukuran kru.
-- Kontrak: Workspace.World.Props > Model "TreasureMapItem" (ProximityPrompt "TakeMapPrompt") dan
--   Model "TreasureMark" (Tag "TreasureMark", Attribute Progress, Required).
-- Posisi X baru direplikasi ke klien setelah petanya ditemukan.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local Interaction = require(script.Parent.Parent.Interaction)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local MapMarkerService = require(script.Parent.MapMarkerService)
local TreasureItemService = require(script.Parent.TreasureItemService)

local TreasureConfig = Config.Treasure
local MapItemConfig = TreasureConfig.MapItem
local DigConfig = TreasureConfig.Dig

type Mark = { Model: Model, Marker: Configuration, IslandType: string, CFrame: CFrame, Progress: number }

local TreasureService = {}

local random = Random.new()
local marks: { Mark } = {}
local hiddenMaps: { [Model]: (finder: Player) -> () } = {} -- peta yang belum diambil
local lastDig: { [Player]: number } = {}

local function addMark(island: Model, digSpot: CFrame)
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
end

-- Letakkan Treasure Map di `frame`; mengambilnya membuka semua X di `digSpots`.
function TreasureService:HideMap(island: Model, frame: CFrame, digSpots: { CFrame })
	local item = PropFactory.build("TreasureMapItem", frame)
	local function take(finder: Player)
		hiddenMaps[item] = nil
		item:Destroy()
		for _, digSpot in digSpots do
			addMark(island, digSpot)
		end
		Net.event("GameNotify"):FireAllClients({ Type = "MapFound", Finder = finder.DisplayName, Count = #digSpots })
		print(`[Treasure] {finder.Name} menemukan peta di {island.Name}`)
	end
	hiddenMaps[item] = take

	local prompt = Prompts.create(item.PrimaryPart, {
		Name = "TakeMapPrompt",
		ActionText = "Take",
		ObjectText = "Treasure Map",
		HoldDuration = MapItemConfig.HoldDuration,
		MaxActivationDistance = MapItemConfig.ActivationDistance,
	})
	prompt.Triggered:Connect(function(player)
		if item.Parent and Interaction.canUse(player, frame.Position, MapItemConfig.ActivationDistance) then
			take(player)
		end
	end)
	item.Parent = ContainerService:GetPropsFolder()
end

-- Hapus peta yang belum diambil & semua X yang belum digali (sebelum isi pulau dibagi ulang).
-- `inside` = hanya yang posisinya lolos.
function TreasureService:Clear(inside: ((Vector3) -> boolean)?)
	for item in table.clone(hiddenMaps) do
		if not inside or inside(item:GetPivot().Position) then
			hiddenMaps[item] = nil
			item:Destroy()
		end
	end
	for index = #marks, 1, -1 do
		local mark = marks[index]
		if not inside or inside(mark.CFrame.Position) then
			mark.Model:Destroy()
			mark.Marker:Destroy()
			table.remove(marks, index)
		end
	end
end

function TreasureService:Init()
	Players.PlayerRemoving:Connect(function(player)
		lastDig[player] = nil
	end)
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
	local treasureId = CrewScaling.treasure(
		random,
		TreasureConfig.ByIsland[mark.IslandType],
		TreasureConfig.Order,
		GameSessionService:GetCrewSize(),
		Config.CrewScaling
	)
	TreasureItemService:Spawn(treasureId, mark.CFrame)
	notify:FireAllClients({ Type = "ChestFound", Finder = player.DisplayName })
	print(`[Treasure] {player.Name} menggali {treasureId}`)
	return true, nil
end

return TreasureService
