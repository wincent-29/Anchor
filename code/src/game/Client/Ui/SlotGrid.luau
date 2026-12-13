--!strict
-- Kisi slot yang bisa digulir; dipakai SEMUA panel item (Backpack, container, barrel kapal, teman kru).
-- Slot kosong tidak memberi petunjuk apa pun tentang resource yang belum ditemukan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local Icons = require(script.Parent.Icons)

local ResourcesConfig = Config.Resources
local PanelConfig = Config.GameHud.Panel

local EMPTY_COLOR = Color3.fromRGB(62, 58, 52)
local FILLED_COLOR = Color3.fromRGB(98, 84, 64)
local BAR_THICKNESS = 6

type Slot = { Button: TextButton, Amount: TextLabel, Name: TextLabel, Resource: string?, Shown: number }

export type SlotGrid = {
	Frame: ScrollingFrame,
	render: (self: SlotGrid, slots: number, amounts: { [string]: number }, stackSizes: { [string]: number }) -> (),
	reset: (self: SlotGrid) -> (),
	setCellSize: (self: SlotGrid, size: number) -> (),
	_slots: { Slot },
	_order: { string },
	_layout: UIGridLayout,
	_onClick: (resource: string) -> (),
}

local SlotGrid = {}
SlotGrid.__index = SlotGrid

-- Lebar yang dibutuhkan kisi untuk jumlah kolom di Config.
function SlotGrid.widthFor(cellSize: number): number
	local gap = PanelConfig.Gap
	return PanelConfig.Columns * (cellSize + gap) + gap + BAR_THICKNESS
end

function SlotGrid.new(props: { [string]: any }, parent: Instance, onClick: (resource: string) -> ()): SlotGrid
	local frame = Instance.new("ScrollingFrame")
	frame.Name = "Slots"
	frame.BackgroundTransparency = 1
	frame.BorderSizePixel = 0
	frame.ScrollBarThickness = BAR_THICKNESS
	frame.ScrollingDirection = Enum.ScrollingDirection.Y
	frame.AutomaticCanvasSize = Enum.AutomaticSize.Y
	frame.CanvasSize = UDim2.new()
	for key, value in props do
		(frame :: any)[key] = value
	end
	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0, PanelConfig.Gap)
	padding.PaddingLeft = UDim.new(0, PanelConfig.Gap)
	padding.PaddingBottom = UDim.new(0, PanelConfig.Gap)
	padding.Parent = frame
	local layout = Instance.new("UIGridLayout")
	layout.CellPadding = UDim2.fromOffset(PanelConfig.Gap, PanelConfig.Gap)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = frame
	frame.Parent = parent

	return setmetatable({
		Frame = frame,
		_slots = {},
		_order = {},
		_layout = layout,
		_onClick = onClick,
	}, SlotGrid) :: any
end

function SlotGrid.setCellSize(self: SlotGrid, size: number)
	self._layout.CellSize = UDim2.fromOffset(size, size)
end

-- Lupakan urutan slot (dipanggil saat panel dibuka untuk tempat lain).
function SlotGrid.reset(self: SlotGrid)
	table.clear(self._order)
	for _, slot in self._slots do
		slot.Shown = 0
	end
end

local function createSlot(self: SlotGrid, index: number): Slot
	local slot: Slot
	local button = Greybox.button(`Slot{index}`, "", function()
		if slot.Resource then
			self._onClick(slot.Resource)
		end
	end, { LayoutOrder = index, BackgroundColor3 = EMPTY_COLOR }, self.Frame)
	local padding = button:FindFirstChildOfClass("UIPadding")
	if padding then
		padding:Destroy()
	end
	slot = {
		Button = button,
		Amount = Greybox.label("Amount", "", {
			AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, 4, 1, -2),
			Size = UDim2.new(1, -8, 0.26, 0),
			Font = Enum.Font.GothamBold,
			TextStrokeTransparency = 0.5,
			TextXAlignment = Enum.TextXAlignment.Right,
			ZIndex = 3,
		}, button),
		Name = Greybox.label("ItemName", "", {
			Position = UDim2.fromOffset(4, 2),
			Size = UDim2.new(1, -8, 0.2, 0),
			TextStrokeTransparency = 0.6,
			ZIndex = 3,
		}, button),
		Resource = nil,
		Shown = 0,
	}
	self._slots[index] = slot
	return slot
end

local function fill(slot: Slot, resource: string?, amount: number, stackSize: number)
	if slot.Resource ~= resource then
		local icon = slot.Button:FindFirstChild("Icon")
		if icon then
			icon:Destroy()
		end
		slot.Resource = resource
		if resource then
			Icons.create(resource, {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.48),
				Size = UDim2.fromScale(0.72, 0.72),
				ZIndex = 2,
			}, slot.Button)
		end
	end
	slot.Button.BackgroundColor3 = if resource then FILLED_COLOR else EMPTY_COLOR
	slot.Button.AutoButtonColor = resource ~= nil
	slot.Name.Text = if resource then (ResourcesConfig.Items :: any)[resource].DisplayName else ""
	slot.Amount.Text = if resource then `{amount}/{stackSize}` else ""
	if amount > slot.Shown then
		HudMotion.pop(slot.Button)
	end
	slot.Shown = amount
end

function SlotGrid.render(self: SlotGrid, slots: number, amounts: { [string]: number }, stackSizes: { [string]: number })
	-- Urutan = urutan item pertama kali muncul, supaya slot tidak bergeser saat item baru datang.
	for index = #self._order, 1, -1 do
		if (amounts[self._order[index]] or 0) <= 0 then
			table.remove(self._order, index)
		end
	end
	for _, resource in ResourcesConfig.Order do
		if (amounts[resource] or 0) > 0 and not table.find(self._order, resource) then
			table.insert(self._order, resource)
		end
	end

	local index = 0
	for _, resource in self._order do
		local stackSize = stackSizes[resource]
		for _, amount in Stacks.split(amounts[resource], stackSize) do
			index += 1
			fill(self._slots[index] or createSlot(self, index), resource, amount, stackSize)
		end
	end
	for empty = index + 1, math.max(slots, #self._slots) do
		local slot = self._slots[empty] or createSlot(self, empty)
		fill(slot, nil, 0, 0)
	end
	for position, slot in self._slots do
		slot.Button.Visible = position <= math.max(slots, index)
	end
end

return SlotGrid
