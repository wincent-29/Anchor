--!strict
-- Panel simulasi balancing. Hanya muncul untuk pemain yang diizinkan server (DevGate); hitungannya di SimService. Buka/tutup: F3 atau tombol "SIM".
-- Kiri = keadaan (Situation) + angka Config yang dicoba (Numbers); kanan = hasil Config sekarang vs percobaan.
-- Angka percobaan berlaku di semua tab, tidak mengubah game, dan hilang saat Play dihentikan.
-- Isi tab datang dari server ("Describe"), jadi simulasi baru tidak perlu mengubah file ini.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local DevGate = require(script.Parent.Parent.DevGate)
local StudioKit = require(script.Parent.Parent.Ui.StudioKit)

local Colors = StudioKit.Colors
local ROW_HEIGHT = 24
local GAP = 4
local HEADER_HEIGHT = 92 -- tab, catatan, dan judul kolom
local INPUT_WIDTH = 0.4 -- bagian kiri panel
local DECIMALS = 3
local COLUMNS = { -- kolom hasil: { posisi, lebar } dalam fraksi lebar
	Label = { 0, 0.36 },
	Default = { 0.36, 0.16 },
	Trial = { 0.52, 0.16 },
	Change = { 0.68, 0.12 },
	Range = { 0.8, 0.2 },
}

local TEXT = {
	Situation = "SITUATION",
	Numbers = "NUMBERS TO TRY (click to open)",
	Reset = "Reset to Default",
	ShowChanges = "Show Changes",
	HideChanges = "Hide Changes",
	NoChanges = "No numbers changed yet.",
	ChangesHint = "Copy this list to apply it to the Config files:",
	Columns = { Label = "", Default = "Now", Trial = "Trial", Change = "Change", Range = "Usual Range" },
	Calculating = "Calculating...",
	Ready = "Simulation only. The game is not affected.",
	Errors = {
		Impossible = "These numbers cannot work together (for example: all weights 0, or a divider of 0).",
		Failed = "Simulation failed. Check the Output window.",
	} :: { [string]: string },
}

type Field = { Path: string, Label: string, Default: number, Min: number, Max: number }
type Input = { Id: string, Label: string, Options: { string }?, Default: any, Min: number?, Max: number? }
type Tab = { Name: string, Note: string, Inputs: { Input }, Sections: { { Title: string, Fields: { Field } } } }

local SimPanelController = {}

local tabs: { Tab } = {}
local tabButtons: { TextButton } = {}
local current = 1
local changes: { [string]: number } = {} -- [Path] = angka percobaan
local defaults: { [string]: number } = {} -- [Path] = angka Config, untuk daftar perubahan
local situations: { { [string]: any } } = {} -- nilai Inputs per tab
local opened: { [string]: boolean } = {} -- bagian Numbers yang terbuka

local panel: Frame
local inputList: ScrollingFrame
local resultList: ScrollingFrame
local note: TextLabel
local status: TextLabel
local changesBox: TextBox
local changesButton: TextButton

-- ===== Elemen dasar =====

local function text(content: string, color: Color3): TextLabel
	local label = Instance.new("TextLabel")
	StudioKit.style(label, content, Colors.Panel)
	label.TextColor3 = color
	label.BackgroundTransparency = 1
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.TextTruncate = Enum.TextTruncate.AtEnd
	return label
end

local function scrollList(position: UDim2, size: UDim2): ScrollingFrame
	local frame = Instance.new("ScrollingFrame")
	frame.BackgroundTransparency = 1
	frame.BorderSizePixel = 0
	frame.Position = position
	frame.Size = size
	frame.CanvasSize = UDim2.new()
	frame.AutomaticCanvasSize = Enum.AutomaticSize.Y
	frame.ScrollBarThickness = 5
	local list = Instance.new("UIListLayout")
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, GAP)
	list.Parent = frame
	local padding = Instance.new("UIPadding")
	padding.PaddingRight = UDim.new(0, 12)
	padding.Parent = frame
	frame.Parent = panel
	return frame
end

local function clear(list: ScrollingFrame)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

-- Baris kosong selebar daftar.
local function row(list: ScrollingFrame, order: number): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.LayoutOrder = order
	frame.Size = UDim2.new(1, 0, 0, ROW_HEIGHT)
	frame.Parent = list
	return frame
end

local function place(object: GuiObject, parent: Instance, x: number, width: number)
	object.Position = UDim2.fromScale(x, 0)
	object.Size = UDim2.new(width, -GAP, 1, 0)
	object.Parent = parent
end

-- ===== Hasil =====

local function display(value: any): string
	if type(value) ~= "number" then
		return tostring(value)
	end
	return StudioKit.format(value, if math.abs(value) >= 100 then 0 elseif math.abs(value) >= 10 then 1 else 2)
end

local function describeChange(before: any, after: any): (string, Color3)
	if before == after then
		return "", Colors.Muted
	elseif type(before) ~= "number" or type(after) ~= "number" then
		return "changed", Colors.Header
	end
	local color = if after > before then Colors.Up else Colors.Error
	if before == 0 then
		return "new", color
	end
	local percent = math.round((after / before - 1) * 100)
	return `{if percent > 0 then "+" else ""}{percent}%`, color
end

local function showRows(rows: { any })
	local scroll = resultList.CanvasPosition
	clear(resultList)
	for order, data in rows do
		local frame = row(resultList, order)
		if data.Header then
			place(text(data.Label, Colors.Header), frame, 0, 1)
			continue
		end
		local change, color = describeChange(data.Default, data.Trial)
		local cells = {
			Label = text(data.Label, Colors.Text),
			Default = text(display(data.Default), Colors.Muted),
			Trial = text(display(data.Trial), if change == "" then Colors.Text else color),
			Change = text(change, color),
			Range = text(if data.Low then `{display(data.Low)} - {display(data.High)}` else "", Colors.Muted),
		}
		for name, cell in cells do
			place(cell, frame, COLUMNS[name][1], COLUMNS[name][2])
		end
	end
	resultList.CanvasPosition = scroll
end

local running = false
local pending = false

local function setStatus(message: string, color: Color3)
	status.Text = message
	status.TextColor3 = color
end

-- Minta hitungan ke server. Perubahan selama menunggu digabung menjadi satu hitungan berikutnya.
local function calculate()
	pending = true
	if running then
		return
	end
	running = true
	while pending do
		setStatus(TEXT.Calculating, Colors.Header)
		task.wait(Config.Sim.RerunDelay)
		pending = false
		local tab = current
		local ok, result = pcall(function()
			return Net.func("SimAction"):InvokeServer("Run", { Tab = tab, Inputs = situations[tab], Changes = changes })
		end)
		if pending or tab ~= current then
			continue
		elseif ok and type(result) == "table" and result.Ok then
			showRows(result.Rows)
			setStatus(TEXT.Ready, Colors.Muted)
		else
			local code = if ok and type(result) == "table" then result.Error else "Failed"
			clear(resultList) -- jangan tampilkan hasil lama untuk angka yang baru
			setStatus(TEXT.Errors[code] or TEXT.Errors.Failed, Colors.Error)
		end
	end
	running = false
end

local function refresh()
	task.spawn(calculate)
end

-- ===== Daftar perubahan =====

-- "AggressiveWave.Trigger.BaseChance" -> "AggressiveWaveConfig > Trigger > BaseChance"
local function configName(path: string): string
	local parts = string.split(path, ".")
	parts[1] ..= "Config"
	return table.concat(parts, " > ")
end

local function updateChanges()
	local lines: { string } = {}
	for path, value in changes do
		local before = StudioKit.format(defaults[path], DECIMALS)
		table.insert(lines, `{configName(path)}: {before} -> {StudioKit.format(value, DECIMALS)}`)
	end
	table.sort(lines)
	changesBox.Text = if #lines > 0 then `{TEXT.ChangesHint}\n\n{table.concat(lines, "\n")}` else TEXT.NoChanges
	local label = if changesBox.Visible then TEXT.HideChanges else TEXT.ShowChanges
	changesButton.Text = if #lines > 0 then `{label} ({#lines})` else label
end

local function showChanges(shown: boolean)
	changesBox.Visible = shown
	resultList.Visible = not shown
	updateChanges()
end

-- ===== Input =====

local function buildOptions(frame: Frame, input: Input)
	local options = input.Options :: { string }
	local buttons: { TextButton } = {}
	local width = 0.65 / #options
	for index, option in options do
		local button
		button = StudioKit.button(option, function()
			situations[current][input.Id] = option
			for _, other in buttons do
				StudioKit.setOn(other, other == button)
			end
			refresh()
		end)
		button.TextScaled = true
		local limit = Instance.new("UITextSizeConstraint")
		limit.MaxTextSize = 16
		limit.Parent = button
		StudioKit.setOn(button, situations[current][input.Id] == option)
		table.insert(buttons, button)
		place(button, frame, 0.35 + (index - 1) * width, width)
	end
end

local function buildInput(input: Input, order: number)
	local frame = row(inputList, order)
	if input.Options then
		place(text(input.Label, Colors.Text), frame, 0, 0.35)
		buildOptions(frame, input)
		return
	end
	place(text(input.Label, Colors.Text), frame, 0, 0.72)
	local box, read
	box, read = StudioKit.numberBox(input.Id, {
		Default = input.Default,
		Min = input.Min :: number,
		Max = input.Max :: number,
	}, function()
		if situations[current][input.Id] ~= read() then
			situations[current][input.Id] = read()
			refresh()
		end
	end)
	box.Text = tostring(situations[current][input.Id])
	place(box, frame, 0.72, 0.28)
end

local function buildField(field: Field, order: number)
	local frame = row(inputList, order)
	place(text(field.Label, Colors.Muted), frame, 0.04, 0.68)
	local box, read
	local function highlight()
		box.BackgroundColor3 = if changes[field.Path] then Colors.Changed else Colors.Input
	end
	box, read = StudioKit.numberBox(field.Path, field, function()
		local value = read()
		local changed = if value ~= field.Default then value else nil
		if changes[field.Path] ~= changed then
			changes[field.Path] = changed
			highlight()
			updateChanges()
			refresh()
		end
	end, DECIMALS)
	box.Text = StudioKit.format(changes[field.Path] or field.Default, DECIMALS)
	highlight()
	place(box, frame, 0.72, 0.28)
end

local function buildInputs()
	local scroll = inputList.CanvasPosition
	clear(inputList)
	local tab = tabs[current]
	local order = 0
	local function nextOrder(): number
		order += 1
		return order
	end

	place(text(TEXT.Situation, Colors.Header), row(inputList, nextOrder()), 0, 1)
	for _, input in tab.Inputs do
		buildInput(input, nextOrder())
	end
	place(text(TEXT.Numbers, Colors.Header), row(inputList, nextOrder()), 0, 1)
	for _, section in tab.Sections do
		-- Isi bagian baru dibuat saat dibuka, supaya panel tetap pendek.
		local changed = 0
		for _, field in section.Fields do
			changed += if changes[field.Path] then 1 else 0
		end
		local title = `{if opened[section.Title] then "-" else "+"}  {section.Title}`
		local toggle = StudioKit.button(if changed > 0 then `{title} ({changed} changed)` else title, function()
			opened[section.Title] = not opened[section.Title]
			buildInputs()
		end)
		toggle.TextXAlignment = Enum.TextXAlignment.Left
		local padding = Instance.new("UIPadding")
		padding.PaddingLeft = UDim.new(0, 8)
		padding.Parent = toggle
		place(toggle, row(inputList, nextOrder()), 0, 1)
		if opened[section.Title] then
			for _, field in section.Fields do
				buildField(field, nextOrder())
			end
		end
	end
	inputList.CanvasPosition = scroll
end

local function selectTab(index: number)
	current = index
	for other, button in tabButtons do
		StudioKit.setOn(button, other == index)
	end
	note.Text = tabs[index].Note
	inputList.CanvasPosition = Vector2.zero
	resultList.CanvasPosition = Vector2.zero
	clear(resultList)
	showChanges(false)
	buildInputs()
	refresh()
end

local function resetAll()
	table.clear(changes)
	for index, tab in tabs do
		situations[index] = {}
		for _, input in tab.Inputs do
			situations[index][input.Id] = input.Default
		end
	end
end

-- ===== Panel =====

local function buildPanel(gui: ScreenGui)
	panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(1, 0.5)
	panel.Position = UDim2.new(1, -44, 0.5, 0)
	panel.Size = UDim2.new(1, -60, 0.9, 0)
	panel.BackgroundColor3 = Colors.Panel
	panel.BackgroundTransparency = 0.05
	panel.BorderSizePixel = 0
	panel.Active = true
	panel.Visible = false
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(1050, 760)
	limit.Parent = panel
	local padding = Instance.new("UIPadding")
	for _, side in { "PaddingLeft", "PaddingRight", "PaddingTop", "PaddingBottom" } do
		(padding :: any)[side] = UDim.new(0, 8)
	end
	padding.Parent = panel
	panel.Parent = gui

	-- Baris atas: tab di kiri, Show Changes & Reset di kanan.
	local top = Instance.new("Frame")
	top.BackgroundTransparency = 1
	top.Size = UDim2.new(1, 0, 0, 28)
	top.Parent = panel
	local width = 0.6 / #tabs
	for index, tab in tabs do
		local button = StudioKit.button(tab.Name, function()
			selectTab(index)
		end)
		tabButtons[index] = button
		place(button, top, (index - 1) * width, width)
	end
	changesButton = StudioKit.button(TEXT.ShowChanges, function()
		showChanges(not changesBox.Visible)
	end)
	place(changesButton, top, 0.62, 0.2)
	place(
		StudioKit.button(TEXT.Reset, function()
			resetAll()
			buildInputs()
			updateChanges()
			refresh()
		end),
		top,
		0.82,
		0.18
	)

	note = text("", Colors.Text)
	note.Position = UDim2.fromOffset(0, 32)
	note.Size = UDim2.new(INPUT_WIDTH, -8, 0, HEADER_HEIGHT - 36)
	note.TextWrapped = true
	note.Parent = panel
	status = text(TEXT.Ready, Colors.Muted)
	status.Position = UDim2.new(INPUT_WIDTH, 8, 0, 32)
	status.Size = UDim2.new(1 - INPUT_WIDTH, -8, 0, 32)
	status.TextWrapped = true
	status.Parent = panel

	local columns = Instance.new("Frame")
	columns.BackgroundTransparency = 1
	columns.Position = UDim2.new(INPUT_WIDTH, 8, 0, HEADER_HEIGHT - ROW_HEIGHT - 2)
	columns.Size = UDim2.new(1 - INPUT_WIDTH, -20, 0, ROW_HEIGHT)
	columns.Parent = panel
	for name, column in COLUMNS do
		place(text(TEXT.Columns[name], Colors.Header), columns, column[1], column[2])
	end

	inputList = scrollList(UDim2.fromOffset(0, HEADER_HEIGHT), UDim2.new(INPUT_WIDTH, -8, 1, -HEADER_HEIGHT))
	resultList =
		scrollList(UDim2.new(INPUT_WIDTH, 8, 0, HEADER_HEIGHT), UDim2.new(1 - INPUT_WIDTH, -8, 1, -HEADER_HEIGHT))

	-- Teksnya bisa dipilih dan disalin, tetapi tidak bisa diubah.
	changesBox = Instance.new("TextBox")
	StudioKit.style(changesBox, "", Colors.Input)
	changesBox.Name = "Changes"
	changesBox.Position = resultList.Position
	changesBox.Size = resultList.Size
	changesBox.ClearTextOnFocus = false
	changesBox.TextEditable = false
	changesBox.MultiLine = true
	changesBox.TextWrapped = true
	changesBox.TextXAlignment = Enum.TextXAlignment.Left
	changesBox.TextYAlignment = Enum.TextYAlignment.Top
	changesBox.Visible = false
	changesBox.Parent = panel
end

function SimPanelController:Start()
	if not DevGate.waitForAccess() then
		return
	end
	local result = Net.func("SimAction"):InvokeServer("Describe")
	tabs = result.Tabs
	for _, tab in tabs do
		for _, section in tab.Sections do
			for _, field in section.Fields do
				defaults[field.Path] = field.Default
			end
		end
	end
	resetAll()

	local gui = Greybox.screen("SimPanel", { DisplayOrder = 101 })
	buildPanel(gui)
	StudioKit.opener(gui, panel, "SIM", 1, "ToggleSimPanel")
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	-- Hitungan pertama baru dijalankan saat panel dibuka.
	panel:GetPropertyChangedSignal("Visible"):Once(function()
		selectTab(current)
	end)
end

return SimPanelController
