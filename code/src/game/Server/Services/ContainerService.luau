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
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local Interaction = require(script.Parent.Parent.Interaction)
local LootRoller = require(script.Parent.Parent.World.LootRoller)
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
local doors: { [Model]: { open: () -> (), isFilled: () -> boolean } } = {}
local drops: { [Model]: boolean } = {} -- sekali pakai (jatuhan musuh), tidak terisi lagi

local function stackSize(resource: string): number
	return (ResourcesConfig.Items :: any)[resource].BarrelStack
end

local function rollLoot(loot: LootTable, multiplier: number): Amounts
	local crewMultiplier = CrewScaling.resources(GameSessionService:GetCrewSize(), Config.CrewScaling)
	return LootRoller.roll(random, loot, multiplier, crewMultiplier)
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

-- Buka tanpa pemain (kru AI); isinya lalu bisa diambil lewat GetEndpoint.
function ContainerService:Open(model: Model)
	local door = doors[model]
	if door then
		door.open()
	end
end

function ContainerService:IsFilled(model: Model): boolean
	local door = doors[model]
	return door ~= nil and door.isFilled()
end

-- Hapus satu container (quest pulau diulang).
function ContainerService:Remove(model: Model)
	refills[model], drops[model], endpoints[model], doors[model] = nil, nil, nil, nil
	model:Destroy()
end

-- Hapus semua container sebelum isi pulau dibagi ulang; `inside` = hanya yang posisinya lolos.
function ContainerService:Clear(inside: ((Vector3) -> boolean)?)
	for _, list in { refills, drops } :: { any } do
		for model in table.clone(list) do
			if not inside or inside(model:GetPivot().Position) then
				ContainerService:Remove(model)
			end
		end
	end
end

-- `multiplier` = pengali isi (LootMultiplier tipe pulau).
-- `isDrop` = jatuhan musuh: hilang saat kosong atau setelah Container.DropLifetime.
function ContainerService:Spawn(kind: string, cframe: CFrame, multiplier: number, isDrop: boolean?): Model
	local loot: LootTable = ResourcesConfig.Loot[kind]
	local model = PropFactory.build(kind, cframe)
	local info = KINDS[kind]
	local contents: Amounts = rollLoot(loot, multiplier)
	local opened = false
	local emptied = 0 -- berapa kali kosong; hitungan isi ulang yang lama tidak berlaku lagi

	-- Isi baru dikirim ke klien setelah dibuka, supaya tidak bisa diintip dari jauh.
	local function publish()
		for _, resource in ResourcesConfig.Order do
			model:SetAttribute(`Item_{resource}`, if opened then contents[resource] or 0 else nil)
		end
	end

	local function refill()
		contents = rollLoot(loot, multiplier)
		opened = false
		publish()
		PropFactory.setFilled(model, true)
	end
	local function remove()
		drops[model] = nil
		endpoints[model] = nil
		doors[model] = nil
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
		emptied += 1
		local turn = emptied
		task.delay(ContainerConfig.RespawnSeconds, function()
			-- Bila sudah diisi pemain, biarkan; jeda dimulai lagi saat kosong berikutnya.
			if turn == emptied and next(contents) == nil and model.Parent then
				refill()
			end
		end)
	end

	local function open()
		opened = true
		publish()
	end
	doors[model] = {
		open = open,
		isFilled = function()
			return next(contents) ~= nil
		end,
	}
	endpoints[model] = {
		get = function(resource)
			return if opened then contents[resource] or 0 else 0
		end,
		room = function(resource)
			return Stacks.room(contents, resource, stackSize, ContainerConfig.Slots)
		end,
		change = function(resource, delta)
			opened = true
			local amount = (contents[resource] or 0) + delta
			contents[resource] = if amount > 0 then amount else nil
			publish()
			if next(contents) == nil then
				onEmptied()
			elseif delta > 0 then
				PropFactory.setFilled(model, true)
			end
		end,
	}

	local anchor = Instance.new("Attachment")
	anchor.Name = "PromptAnchor"
	anchor.Position = Vector3.new(0, 2, 0)
	anchor.Parent = model.PrimaryPart

	local prompt = Prompts.create(anchor, {
		Name = "SearchPrompt",
		ActionText = info.ActionText,
		ObjectText = info.ObjectText,
		HoldDuration = ContainerConfig.HoldDuration,
		MaxActivationDistance = ContainerConfig.ActivationDistance,
	})
	prompt.Triggered:Connect(function(player)
		if Interaction.canUse(player, anchor.WorldPosition, ContainerConfig.ActivationDistance) then
			open()
		end
	end)

	model:SetAttribute("Slots", ContainerConfig.Slots)
	model:SetAttribute("AcceptsItems", info.AcceptsItems)
	CollectionService:AddTag(model, "ResourceContainer")
	model.Parent = propsFolder
	return model
end

function ContainerService:Init()
	propsFolder = Instance.new("Folder")
	propsFolder.Name = "Props"
end

function ContainerService:Start()
	propsFolder.Parent = Workspace:WaitForChild("World")
end

return ContainerService
