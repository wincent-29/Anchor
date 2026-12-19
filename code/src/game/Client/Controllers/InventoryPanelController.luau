--!strict
-- Satu panel untuk semua urusan item. Kanan = Backpack; kiri = sumber yang sedang dibuka: container pulau, barrel
-- kapal, atau teman kru terdekat (saat Backpack dibuka di dekatnya), atau tas kru AI (menu perintahnya). Ketuk slot = pindahkan sebanyak yang muat.
-- Tanpa sumber, hanya Backpack yang tampil dan mengetuk Food = makan. GREYBOX (Design Backlog GM-11).
-- Kontrak UI final: ScreenGui "InventoryPanel" > Frame "Panel" > TextButton "CloseButton",
--   Frame "Source" & "Backpack" (TextLabel "Title", ScrollingFrame "Slots", TextButton "AllButton").
--   "Source" > Frame "GoldRow" (tombol kirim Gold; hanya tampil saat sumbernya teman kru).

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local GameInput = require(script.Parent.Parent.GameInput)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Panels = require(script.Parent.Parent.Ui.Panels)
local SlotGrid = require(script.Parent.Parent.Ui.SlotGrid)

local HudConfig = Config.GameHud
local PanelConfig = HudConfig.Panel
local ResourcesConfig = Config.Resources

local HEADER = 40
local FOOTER = 52
local MARGIN = 8
local PANEL_NAME = "Inventory"

local player = Players.LocalPlayer

type Section = { Frame: Frame, Title: TextLabel, Grid: SlotGrid.SlotGrid, AllButton: TextButton }
-- Sumber di sisi kiri. Data dibaca dari Attribute `Prefix .. <Resource>` pada `Data`.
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

local panel: Frame
local sourceSection: Section
local bagSection: Section
local goldRow: Frame
local source: Source? = nil

local function transfer(take: boolean, resource: string?)
	if source then
		InventoryClient.request("Transfer", { Target = source.Target, Take = take, Resource = resource })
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

local function render()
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

local function layout()
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	local compact = math.min(view.X, view.Y) < HudConfig.CompactShortestSide
	local cell = if compact then PanelConfig.CompactCellSize else PanelConfig.CellSize
	local width = SlotGrid.widthFor(cell)
	local sections = if source then 2 else 1
	local rows = if compact then PanelConfig.CompactRows else PanelConfig.Rows
	local gridHeight = math.floor(rows * (cell + PanelConfig.Gap))
	local footer = if source then FOOTER else 0 -- tanpa sumber tidak ada tombol di bawah
	panel.Size = UDim2.fromOffset(sections * (width + MARGIN) + MARGIN, HEADER + gridHeight + footer + MARGIN)
	for index, section in { sourceSection, bagSection } do
		section.Grid:setCellSize(cell)
		section.Grid.Frame.Size = UDim2.new(1, 0, 1, -HEADER - footer)
		local column = if source then index - 1 else 0
		section.Frame.Position = UDim2.fromOffset(MARGIN + column * (width + MARGIN), 0)
		section.Frame.Size = UDim2.new(0, width, 1, -MARGIN)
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
		sourceSection.Title.Text = target.Title
		sourceSection.AllButton.Visible = target.CanTake
		sourceSection.Grid:reset()
	end
	bagSection.AllButton.Visible = target ~= nil and target.CanStore
	local giving = target ~= nil and target.Target:IsA("Player")
	goldRow.Visible = giving
	bagSection.AllButton.Text = if giving then Text.Panel.GiveAll else Text.Panel.StoreAll
	panel.Visible = true
	layout()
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

-- ===== Membangun UI =====

local function buildSection(name: string, title: string, onSlot: (string) -> (), onAll: () -> ()): Section
	local frame = Greybox.frame(name, { BackgroundTransparency = 1 }, panel)
	local titleLabel = Greybox.label("Title", title, {
		Position = UDim2.fromOffset(4, 8),
		Size = UDim2.new(1, -56, 0, HEADER - 16),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, frame)
	local grid = SlotGrid.new({
		Position = UDim2.fromOffset(0, HEADER),
	}, frame, onSlot)
	local allButton = Greybox.button("AllButton", Text.Panel.TakeAll, onAll, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 44),
		BackgroundColor3 = Greybox.Colors.Primary,
	}, frame)
	return { Frame = frame, Title = titleLabel, Grid = grid, AllButton = allButton }
end

-- Menempati letak "AllButton" milik sumber, yang tidak tampil saat memberi ke teman.
local function buildGoldRow(parent: Frame): Frame
	local frame = Greybox.frame("GoldRow", {
		BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.new(1, 0, 0, 44),
		Visible = false,
	}, parent)
	local amounts = Config.Gold.GiveAmounts
	for index, amount in amounts do
		Greybox.button(`Give{amount}`, Text.Panel.GiveGold:format(amount), function()
			if source and source.Target:IsA("Player") then
				InventoryClient.request("GiveGold", { Target = source.Target, Amount = amount })
			end
		end, {
			Position = UDim2.fromScale((index - 1) / #amounts, 0),
			Size = UDim2.new(1 / #amounts, -4, 1, 0),
			BackgroundColor3 = Greybox.Colors.Primary,
		}, frame)
	end
	return frame
end

local function build()
	local gui = Greybox.screen("InventoryPanel", { DisplayOrder = 6 })
	panel = Greybox.frame("Panel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.46),
		Visible = false,
		Active = true,
	}, gui)

	sourceSection = buildSection("Source", "", function(resource)
		if source and source.CanTake then
			transfer(true, resource)
		end
	end, function()
		transfer(true)
	end)
	goldRow = buildGoldRow(sourceSection.Frame)
	bagSection = buildSection("Backpack", Text.Panel.Backpack, function(resource)
		if source then
			if source.CanStore then
				transfer(false, resource)
			end
		elseif resource == "Food" then
			InventoryClient.request("Eat")
		end
	end, function()
		transfer(false)
	end)
	Greybox.button("CloseButton", "X", close, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 4, 0, -6),
		Size = UDim2.fromOffset(44, 44),
		ZIndex = 5,
	}, panel)
	gui.Parent = player:WaitForChild("PlayerGui")
end

function InventoryPanelController:Start()
	build()
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(layout)
	end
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
