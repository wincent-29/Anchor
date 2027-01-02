--!strict
-- Satu panel untuk semua urusan item. Kiri = Backpack; kanan = sumber yang sedang dibuka: container pulau, barrel
-- kapal, atau teman kru terdekat (saat Backpack dibuka di dekatnya), atau tas kru AI (menu perintahnya). Ketuk slot = pindahkan sebanyak yang muat.
-- Tanpa sumber, hanya Backpack yang tampil dan mengetuk Food = makan (varian "Single").
-- Kontrak UI: ScreenGui "InventoryPanel" > ImageButton "SlotTemplate"; Frame "Panel" > ImageButton "CloseButton", Frame
--   "Divider", Frame "Source" & "Backpack" (ImageLabel "Title", ScrollingFrame "Slots", ImageButton "AllButton").
--   "Source" > Frame "GoldRow" > "GiveTemplate" (kirim Gold; hanya saat sumbernya teman kru). "Backpack" > "Hint".

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local GameInput = require(script.Parent.Parent.GameInput)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)
local Panels = require(script.Parent.Parent.Ui.Panels)
local SlotGrid = require(script.Parent.Parent.Ui.SlotGrid)

local ResourcesConfig = Config.Resources

local GIVE_GAP = 6 -- piksel antar tombol kirim Gold
local PANEL_NAME = "Inventory"

local player = Players.LocalPlayer

type Section = { Frame: any, Grid: SlotGrid.SlotGrid }
-- Sumber di sisi kanan. Data dibaca dari Attribute `Prefix .. <Resource>` pada `Data`.
type Source = {
	Target: Instance,
	Data: Instance,
	Prefix: string,
	Title: string,
	MaxDistance: number,
	CanTake: boolean,
	CanStore: boolean,
	Stacks: { [string]: number }?, -- isi 1 slot; nil = ukuran barrel
	Connection: RBXScriptConnection?,
}

local InventoryPanelController = {}

local panel: any
local sourceSection: Section
local bagSection: Section
local source: Source? = nil
local render: () -> ()

local function transfer(take: boolean, resource: string?, amount: number?)
	if
		source
		and InventoryClient.request(
			"Transfer",
			{ Target = source.Target, Take = take, Resource = resource, Amount = amount }
		)
	then
		render()
	end
end

-- ===== Tampilan =====

local function readAmounts(data: Instance, prefix: string): { [string]: number }
	local amounts: { [string]: number } = {}
	for _, resource in ResourcesConfig.Order do
		amounts[resource] = (data:GetAttribute(prefix .. resource) or 0) :: number
	end
	return amounts
end

local function bagStacks(owner: Instance): { [string]: number }
	local sizes: { [string]: number } = {}
	for _, resource in ResourcesConfig.Order do
		sizes[resource] = (owner:GetAttribute(`BagMax_{resource}`) or 1) :: number
	end
	return sizes
end

local function barrelStacks(): { [string]: number }
	local sizes: { [string]: number } = {}
	for _, resource in ResourcesConfig.Order do
		sizes[resource] = (ResourcesConfig.Items :: any)[resource].BarrelStack
	end
	return sizes
end

render = function()
	if not panel.Visible then
		return
	end
	bagSection.Grid:render(ResourcesConfig.Bag.Slots, readAmounts(player, "Bag_"), bagStacks(player))
	if source then
		local isPlayer = source.Target:IsA("Player")
		local slots = if isPlayer then ResourcesConfig.Bag.Slots else source.Data:GetAttribute("Slots") or 0
		sourceSection.Grid:render(
			slots :: number,
			readAmounts(source.Data, source.Prefix),
			source.Stacks or (if isPlayer then bagStacks(source.Data) else barrelStacks())
		)
	end
end

-- ===== Buka & tutup =====

local function close()
	if source and source.Connection then
		source.Connection:Disconnect()
	end
	source = nil
	panel.Visible = false
	GuiService.SelectedObject = nil
	Panels.closed(PANEL_NAME)
end

local function open(target: Source?)
	close()
	Panels.opened(PANEL_NAME, close)
	source = target
	sourceSection.Frame.Visible = target ~= nil
	if target then
		target.Connection = target.Data.AttributeChanged:Connect(render)
		Hud.setText(sourceSection.Frame.Title, target.Title)
		sourceSection.Frame.AllButton.Visible = target.CanTake
		sourceSection.Grid:reset()
	end
	bagSection.Frame.AllButton.Visible = target ~= nil and target.CanStore
	local giving = target ~= nil and target.Target:IsA("Player")
	sourceSection.Frame.GoldRow.Visible = giving
	Hud.setText(bagSection.Frame.AllButton, if giving then Text.Panel.GiveAll else Text.Panel.StoreAll)
	bagSection.Frame.Hint.Visible = target == nil
	panel.Divider.Visible = target ~= nil
	local variant = if target then nil else "Single"
	Hud.variant(panel, variant)
	Hud.variant(bagSection.Frame, variant)
	panel.Visible = true
	render()
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		GuiService.SelectedObject = (if target then sourceSection else bagSection).Grid.Frame:FindFirstChild(
				"Slot1"
			) :: any
	end
end

local function positionOf(target: Instance): Vector3?
	if target:IsA("Player") then
		local root = target.Character and target.Character:FindFirstChild("HumanoidRootPart")
		return if root and root:IsA("BasePart") then root.Position else nil
	elseif not target:IsDescendantOf(Workspace) then
		return nil
	elseif target:IsA("BasePart") then
		return target.Position
	elseif target:IsA("Model") then
		return target:GetPivot().Position
	end
	return nil
end

local function distanceTo(target: Instance): number
	local own, other = positionOf(player), positionOf(target)
	return if own and other then (own - other).Magnitude else math.huge
end

local function nearestCrewmate(): Player?
	local best: Player? = nil
	local bestDistance = ResourcesConfig.Bag.GiveDistance
	for _, other in Players:GetPlayers() do
		if other ~= player then
			local distance = distanceTo(other)
			if distance <= bestDistance then
				best, bestDistance = other, distance
			end
		end
	end
	return best
end

local function toggleBackpack()
	if panel.Visible then
		close()
		return
	end
	local mate = nearestCrewmate()
	open(if mate
		then {
			Target = mate,
			Data = mate,
			Prefix = "Bag_",
			Title = Text.Panel.GiveTo:format(mate.DisplayName),
			MaxDistance = ResourcesConfig.Bag.GiveDistance,
			CanTake = false,
			CanStore = true,
			Connection = nil,
		}
		else nil)
end

-- Tas kru AI: `model` di dunia, `status` = Configuration-nya (isi tas).
function InventoryPanelController:OpenCrewBag(model: Model, status: Configuration, title: string)
	local stacks: { [string]: number } = {}
	for _, resource in ResourcesConfig.Order do
		stacks[resource] = (ResourcesConfig.Items :: any)[resource].BagStack
	end
	open({
		Target = model,
		Data = status,
		Prefix = "Item_",
		Title = title,
		MaxDistance = ResourcesConfig.Bag.GiveDistance,
		CanTake = true,
		CanStore = true,
		Stacks = stacks,
		Connection = nil,
	})
end

local function onPrompt(prompt: ProximityPrompt)
	if prompt.Name == "StoragePrompt" then
		local fort = CollectionService:HasTag(prompt.Parent :: Instance, "FortStorage")
		open({
			Target = prompt.Parent :: Instance,
			Data = ReplicatedStorage:WaitForChild(if fort then "FortStorage" else "ShipStorage"),
			Prefix = "Item_",
			Title = prompt.ObjectText,
			MaxDistance = ResourcesConfig.ShipStorageDistance,
			CanTake = true,
			CanStore = true,
			Connection = nil,
		})
	elseif prompt.Name == "SearchPrompt" then
		local model = prompt:FindFirstAncestorOfClass("Model")
		if model and CollectionService:HasTag(model, "ResourceContainer") then
			open({
				Target = model,
				Data = model,
				Prefix = "Item_",
				Title = prompt.ObjectText,
				MaxDistance = ResourcesConfig.Container.PanelDistance,
				CanTake = true,
				CanStore = model:GetAttribute("AcceptsItems") == true,
				Connection = nil,
			})
		end
	end
end

-- ===== Menyambung UI =====

local function bindSection(name: string, title: string, onSlot: (string) -> (), onAll: () -> ()): Section
	local frame = Hud.find(panel, name)
	Hud.setText(frame.Title, title)
	Hud.setText(frame.AllButton, Text.Panel.TakeAll)
	Hud.onClick(frame.AllButton, onAll)
	return { Frame = frame, Grid = SlotGrid.new(frame.Slots, panel.Parent.SlotTemplate, onSlot) }
end

-- Menempati letak "AllButton" milik sumber, yang tidak tampil saat memberi ke teman.
local function buildGoldRow(row: any)
	local amounts = Config.Gold.GiveAmounts
	for index, amount in amounts do
		local button = Hud.clone(row.GiveTemplate, `Give{amount}`, row)
		button.Position = UDim2.fromScale((index - 1) / #amounts, 0)
		button.Size = UDim2.new(1 / #amounts, -GIVE_GAP, 1, 0)
		Hud.setText(button, Text.Panel.GiveGold:format(amount))
		Hud.onClick(button, function()
			if source and source.Target:IsA("Player") then
				InventoryClient.request("GiveGold", { Target = source.Target, Amount = amount })
			end
		end)
	end
end

local function bindHud()
	panel = Hud.find(Hud.screen("InventoryPanel"), "Panel")
	sourceSection = bindSection("Source", "", function(resource)
		if source and source.CanTake then
			transfer(true, resource, 1)
		end
	end, function()
		transfer(true)
	end)
	buildGoldRow(sourceSection.Frame.GoldRow)
	bagSection = bindSection("Backpack", Text.Panel.Backpack, function(resource)
		if source then
			if source.CanStore then
				transfer(false, resource, 1)
			end
		elseif resource == "Food" then
			InventoryClient.request("Eat")
		end
	end, function()
		transfer(false)
	end)
	bagSection.Frame.Hint.Text = Text.Panel.EatHint
	Hud.onClick(panel.CloseButton, close)
end

function InventoryPanelController:Start()
	bindHud()
	player.AttributeChanged:Connect(render)
	ProximityPromptService.PromptTriggered:Connect(onPrompt)
	GameInput.onPressed("ToggleBag", toggleBackpack)

	RunService.Heartbeat:Connect(function()
		if source and distanceTo(source.Target) > source.MaxDistance then
			close()
		end
	end)
end

return InventoryPanelController
