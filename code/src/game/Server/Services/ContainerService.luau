--!strict
-- ContainerService: benda berisi resource di pulau (barrel, crate, pohon buah).
-- Jumlah & letaknya ditentukan IslandContentService.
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
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local GameSessionService = require(script.Parent.GameSessionService)

local ResourcesConfig = Config.Resources
local ContainerConfig = ResourcesConfig.Container

type KindInfo = { ActionText: string, ObjectText: string, AcceptsItems: boolean }
type LootTable = { ResourcesTypes.LootEntry }
type Amounts = { [string]: number }

local KINDS: { [string]: KindInfo } = {
	Barrel = { ActionText = "Open", ObjectText = "Barrel", AcceptsItems = true },
	Crate = { ActionText = "Open", ObjectText = "Crate", AcceptsItems = true },
	FruitTree = { ActionText = "Search", ObjectText = "Tree", AcceptsItems = false },
	EnemyDrop = { ActionText = "Open", ObjectText = "Dropped Loot", AcceptsItems = false },
	Wreckage = { ActionText = "Search", ObjectText = "Wreckage", AcceptsItems = false },
}

local ContainerService = {}

local random = Random.new()
local propsFolder: Folder
local refills: { [Model]: () -> () } = {}
local endpoints: { [Model]: Stacks.Endpoint } = {}
local drops: { [Model]: boolean } = {} -- sekali pakai (jatuhan musuh), tidak terisi lagi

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

-- Hapus semua container (sebelum isi pulau dibagi ulang).
function ContainerService:Clear()
	for model in refills do
		model:Destroy()
	end
	for model in drops do
		model:Destroy()
	end
	table.clear(drops)
	table.clear(refills)
	table.clear(endpoints)
end

-- `multiplier` = pengali isi (LootMultiplier tipe pulau).
-- `isDrop` = jatuhan musuh: hilang saat kosong atau setelah Container.DropLifetime.
function ContainerService:Spawn(kind: string, cframe: CFrame, multiplier: number, isDrop: boolean?)
	local loot: LootTable = ResourcesConfig.Loot[kind]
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
	local function remove()
		drops[model] = nil
		endpoints[model] = nil
		model:Destroy()
	end
	if isDrop then
		drops[model] = true
		task.delay(ContainerConfig.DropLifetime, remove)
	else
		refills[model] = refill
	end

	local function onEmptied()
		if isDrop then
			remove()
			return
		end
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

function ContainerService:Init()
	propsFolder = Instance.new("Folder")
	propsFolder.Name = "Props"
end

function ContainerService:Start()
	propsFolder.Parent = Workspace:WaitForChild("World")
end

return ContainerService
