--!strict
-- ContainerService: benda berisi resource di pulau (barrel, crate, pohon buah).
-- Prompt membuka panel di klien; pemindahan isi lewat TransferService. Kosong = terisi lagi setelah jeda.
-- Kontrak: Workspace.World.Props > Model "<Kind>" (Tag "ResourceContainer")
--   Attribute "Slots", "AcceptsItems" (boleh diisi pemain), "Item_<Resource>" (baru ada setelah dibuka).
--   > Part "Root" > Attachment "PromptAnchor" > ProximityPrompt "SearchPrompt".

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ResourcesTypes = require(ReplicatedStorage.Shared.Config.ResourcesConfig)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local IslandSpots = require(script.Parent.Parent.World.IslandSpots)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local GameSessionService = require(script.Parent.GameSessionService)
local WorldService = require(script.Parent.WorldService)

local ResourcesConfig = Config.Resources
local ContainerConfig = ResourcesConfig.Container

type KindInfo = { ActionText: string, ObjectText: string, AcceptsItems: boolean }
type LootTable = { ResourcesTypes.LootEntry }
type Amounts = { [string]: number }

local KINDS: { [string]: KindInfo } = {
	Barrel = { ActionText = "Open", ObjectText = "Barrel", AcceptsItems = true },
	Crate = { ActionText = "Open", ObjectText = "Crate", AcceptsItems = true },
	FruitTree = { ActionText = "Search", ObjectText = "Tree", AcceptsItems = false },
}

local ContainerService = {}

local random = Random.new()
local propsFolder: Folder
local populated = false
local refills: { () -> () } = {}
local endpoints: { [Model]: Stacks.Endpoint } = {}

local function roll(loot: LootTable, multiplier: number): Amounts
	local contents: Amounts = {}
	for _, entry in loot do
		if random:NextNumber() <= entry.Chance then
			contents[entry.Resource] = math.round(random:NextInteger(entry.Min, entry.Max) * multiplier)
		end
	end
	-- Isi awal jangan pernah kosong.
	if next(contents) == nil then
		contents[loot[1].Resource] = loot[1].Min
	end
	return contents
end

local function stackSize(resource: string): number
	return (ResourcesConfig.Items :: any)[resource].BarrelStack
end

-- Folder benda pulau. Sengaja di luar "Landmasses" agar kapal tidak menganggapnya daratan.
function ContainerService:GetPropsFolder(): Folder
	return propsFolder
end

-- Alat uji (DevService): isi ulang semua container sekarang juga.
function ContainerService:RefillAll()
	for _, refill in refills do
		refill()
	end
end

function ContainerService:GetEndpoint(model: Model): Stacks.Endpoint?
	return endpoints[model]
end

local function spawnContainer(kind: string, cframe: CFrame, loot: LootTable, multiplier: number)
	local model = PropFactory.build(kind, cframe)
	local info = KINDS[kind]
	local contents = roll(loot, multiplier)
	local opened = false

	-- Isi baru dikirim ke klien setelah dibuka, supaya tidak bisa diintip dari jauh.
	local function publish()
		for _, resource in ResourcesConfig.Order do
			model:SetAttribute(`Item_{resource}`, if opened then contents[resource] or 0 else nil)
		end
	end

	local function refill()
		contents = roll(loot, multiplier)
		opened = false
		publish()
		PropFactory.setFilled(model, true)
	end
	table.insert(refills, refill)

	local function onEmptied()
		PropFactory.setFilled(model, false)
		task.delay(ContainerConfig.RespawnSeconds, function()
			-- Bila sudah diisi pemain, biarkan; jeda dimulai lagi saat kosong berikutnya.
			if next(contents) == nil and model.Parent then
				refill()
			end
		end)
	end

	endpoints[model] = {
		get = function(resource)
			return if opened then contents[resource] or 0 else 0
		end,
		room = function(resource)
			return Stacks.room(contents, resource, stackSize, ContainerConfig.Slots)
		end,
		change = function(resource, delta)
			local amount = (contents[resource] or 0) + delta
			contents[resource] = if amount > 0 then amount else nil
			publish()
			if next(contents) == nil then
				onEmptied()
			end
		end,
	}

	local anchor = Instance.new("Attachment")
	anchor.Name = "PromptAnchor"
	anchor.Position = Vector3.new(0, 2, 0)
	anchor.Parent = model.PrimaryPart

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "SearchPrompt"
	prompt.ActionText = info.ActionText
	prompt.ObjectText = info.ObjectText
	prompt.HoldDuration = ContainerConfig.HoldDuration
	prompt.MaxActivationDistance = ContainerConfig.ActivationDistance
	prompt.RequiresLineOfSight = false
	prompt.Parent = anchor
	prompt.Triggered:Connect(function(player)
		if GameSessionService:IsMember(player) then
			opened = true
			publish()
		end
	end)

	model:SetAttribute("Slots", ContainerConfig.Slots)
	model:SetAttribute("AcceptsItems", info.AcceptsItems)
	CollectionService:AddTag(model, "ResourceContainer")
	model.Parent = propsFolder
end

local function populate()
	if populated then
		return
	end
	populated = true
	local count = 0
	for _, island in WorldService:GetIslands() do
		local info = ResourcesConfig.Islands[island:GetAttribute("IslandType") :: string]
		if info then
			for kind, amount in info.Containers do
				for _ = 1, amount do
					spawnContainer(kind, IslandSpots.take(island), ResourcesConfig.Loot[kind], info.LootMultiplier)
					count += 1
				end
			end
		end
	end
	print(`[Container] {count} container tersebar di pulau`)
end

function ContainerService:Init()
	propsFolder = Instance.new("Folder")
	propsFolder.Name = "Props"
	WorldService.MapReady:Connect(populate)
end

function ContainerService:Start()
	propsFolder.Parent = Workspace:WaitForChild("World")
	if WorldService:GetMapData() then
		populate()
	end
end

return ContainerService
