--!strict
-- Kisi slot yang bisa digulir; dipakai SEMUA panel item (Backpack, container, barrel kapal, teman kru).
-- Slot kosong tidak memberi petunjuk apa pun tentang resource yang belum ditemukan.
-- Kontrak UI: ScrollingFrame dengan UIGridLayout "Layout"; template ImageButton (ImageLabel "Empty", "Filled", "Icon",
--   TextLabel "Amount").

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local Hud = require(script.Parent.Hud)
local Icons = require(script.Parent.Icons)

local ResourcesConfig = Config.Resources

type Slot = { Button: any, Resource: string?, Shown: number }

export type SlotGrid = {
	Frame: ScrollingFrame,
	render: (self: SlotGrid, slots: number, amounts: { [string]: number }, stackSizes: { [string]: number }) -> (),
	reset: (self: SlotGrid) -> (),
	_template: GuiButton,
	_slots: { Slot },
	_order: { string },
	_onClick: (resource: string) -> (),
}

local SlotGrid = {}
SlotGrid.__index = SlotGrid

function SlotGrid.new(frame: ScrollingFrame, template: GuiButton, onClick: (resource: string) -> ()): SlotGrid
	return setmetatable({
		Frame = frame,
		_template = template,
		_slots = {},
		_order = {},
		_onClick = onClick,
	}, SlotGrid) :: any
end

-- Lupakan urutan slot (dipanggil saat panel dibuka untuk tempat lain).
function SlotGrid.reset(self: SlotGrid)
	table.clear(self._order)
	self.Frame.CanvasPosition = Vector2.zero
	for _, slot in self._slots do
		slot.Shown = 0
	end
end

local function createSlot(self: SlotGrid, index: number): Slot
	local button = Hud.clone(self._template, `Slot{index}`, self.Frame)
	button.LayoutOrder = index
	local slot: Slot = { Button = button, Resource = nil, Shown = 0 }
	Hud.onTap(button, function()
		if slot.Resource then
			self._onClick(slot.Resource)
		end
	end)
	self._slots[index] = slot
	return slot
end

local function fill(slot: Slot, resource: string?, amount: number, stackSize: number)
	local button = slot.Button
	slot.Resource = resource
	button.Filled.Visible = resource ~= nil
	button.Empty.Visible = resource == nil
	button.Icon.Image = Icons.image(resource)
	button.Amount.Text = if resource then `{amount}/{stackSize}` else ""
	if amount > slot.Shown then
		HudMotion.pop(button)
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
		fill(self._slots[empty] or createSlot(self, empty), nil, 0, 0)
	end
	for position, slot in self._slots do
		slot.Button.Visible = position <= math.max(slots, index)
	end
end

return SlotGrid
